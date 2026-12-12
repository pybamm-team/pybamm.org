// PyBaMM SPM, Chen2020, 5 Ah. Each sample advances the model by one second.
export async function loadModel(bytes) {
  const { min: fmin, max: fmax, hypot, asinh, exp, log, tanh, sqrt } = Math;
  const { instance } = await WebAssembly.instantiate(bytes, {
    env: { fmin, fmax, hypot, asinh, exp, log, tanh, sqrt },
  });
  return instance.exports;
}

export function discharge(model, rate) {
  model.reset(rate);
  const samples = [];
  const cutoff = 2.5;
  for (let second = 0; second <= 8000; second++) {
    const voltage = model.sample();
    const ocv = model.ocv();
    if (!Number.isFinite(voltage) || !Number.isFinite(ocv)) break;
    if (voltage <= cutoff) {
      // Interpolate the point where the terminal voltage crosses the cut-off.
      const [, previous, previousOcv] = samples.at(-1);
      const fraction = (previous - cutoff) / (previous - voltage);
      samples.push([second - 1 + fraction, cutoff, previousOcv + fraction * (ocv - previousOcv)]);
      return samples;
    }
    samples.push([second, voltage, ocv]);
  }
  throw new Error("Discharge did not reach the voltage cut-off");
}
