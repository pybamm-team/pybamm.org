// Output order matches the CasADi export in scripts/build_workbench.py.
export const radii = [
  0.269543155952345, 0.519096129206812, 0.730152005574049, 0.887062599768095,
  0.978228658146057, 1,
];
export const profiles = {
  rest: Array.from({ length: 20 }, (_, i) => (i < 10 ? 2 : 0)),
  pulse: Array.from({ length: 20 }, (_, i) => (i % 4 < 2 ? 2.5 : 0)),
  ramp: Array.from({ length: 20 }, (_, i) => (1 + Math.floor(i / 4)) / 2),
};

export async function createModel(bytes) {
  const { exp, sqrt, hypot, log, tanh, asinh, min: fmin, max: fmax } = Math;
  const { instance } = await WebAssembly.instantiate(bytes, {
    env: { exp, sqrt, hypot, log, tanh, asinh, fmin, fmax },
  });
  const engine = instance.exports;
  const row = new Float64Array(
    engine.memory.buffer,
    engine.data(),
    2 + 2 * radii.length,
  );
  return (rates) => {
    engine.reset();
    return Array.from({ length: rates.length * 60 + 1 }, (_, t) => {
      // At a boundary report the new load. The last sample stays on the final step.
      const rate = rates[Math.min(Math.floor(t / 60), rates.length - 1)];
      engine.sample(rate);
      return {
        rate,
        voltage: row[0],
        ocv: row[1],
        negative: row.slice(2, 8),
        positive: row.slice(8),
      };
    });
  };
}

export function experiment(rates) {
  const steps = [];
  for (const rate of rates) {
    if (steps.at(-1)?.rate === rate) steps.at(-1).duration++;
    else steps.push({ rate, duration: 1 });
  }
  const lines = steps.map(({ rate, duration }) => {
    const action = rate ? `Discharge at ${rate}C` : "Rest";
    return `    "${action} for ${duration} minute${duration === 1 ? "" : "s"}",`;
  });
  return `import pybamm

model = pybamm.lithium_ion.SPM()
params = pybamm.ParameterValues("Chen2020")
experiment = pybamm.Experiment([
${lines.join("\n")}
])
sim = pybamm.Simulation(
    model, parameter_values=params, experiment=experiment
)
sim.solve()
sim.plot(["Voltage [V]", "Current [A]"])`;
}

export function csv(readings) {
  const columns = [
    "Time [s]",
    "C-rate",
    "Voltage [V]",
    "Bulk OCV [V]",
    ...["Negative", "Positive"].flatMap((name) =>
      radii.map((r) => `${name} fraction r/R=${r.toFixed(5)}`),
    ),
  ];
  return (
    [
      columns,
      ...readings.map(({ rate, voltage, ocv, negative, positive }, t) => [
        t,
        rate,
        voltage,
        ocv,
        ...negative,
        ...positive,
      ]),
    ].join("\n") + "\n"
  );
}
