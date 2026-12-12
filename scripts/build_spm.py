# /// script
# requires-python = ">=3.11"
# dependencies = ["pybamm==26.12.0.0", "casadi==3.8.1", "scipy", "numpy"]
# ///
"""Export the homepage single particle model. Requires Clang, wasm-ld and Node."""

import argparse
import json
import subprocess
from contextlib import chdir
from pathlib import Path
from tempfile import TemporaryDirectory

import casadi as ca
import numpy as np
import pybamm
from scipy.linalg import expm

DEST = Path(__file__).resolve().parents[1] / "assets/discharge/spm.wasm"
VOLTAGE = "Voltage [V]"
OCV = "Bulk open-circuit voltage [V]"


def export():
    params = pybamm.ParameterValues("Chen2020")
    params.update({"Current function [A]": "[input]"})
    sim = pybamm.Simulation(pybamm.lithium_ion.SPM(), parameter_values=params)
    sim.build()
    model = sim.built_model.export_casadi_objects([VOLTAGE, OCV])
    x, current = model["x"], model["inputs"]
    n = x.numel()

    # For this isothermal SPM the diffusion equations are linear at positive
    # constant current. Append the current as a state with zero derivative.
    # The matrix exponential advances the whole system by exactly one second.
    rhs = ca.Function("rhs", [x, current], [model["rhs"]])
    matrix = np.zeros((n + 1, n + 1))
    matrix[:n, :n] = ca.evalf(model["jac_rhs"])
    matrix[:n, -1:] = rhs(0, 1)
    advance = expm(matrix)[:n] @ ca.vertcat(x, current)
    step = ca.Function(
        "step",
        [x, current],
        [advance, model["variables"][VOLTAGE], model["variables"][OCV]],
    )
    step.expand().generate("model.c")

    # Freestanding Wasm imports the few required math functions from JS.
    Path("math.h").write_text(
        "double sqrt(double), exp(double), log(double), asinh(double), tanh(double);\n"
        "double hypot(double,double), fmin(double,double), fmax(double,double);\n"
    )
    initial = ", ".join(map(str, ca.evalf(model["x0"]).full().ravel().tolist()))
    Path("discharge.c").write_text(f"""
#include "model.c"
static double state[{n}], current, open_circuit;

double ocv(void) {{ return open_circuit; }}

void reset(double rate) {{
    const double initial[] = {{ {initial} }};
    for (int i = 0; i < {n}; ++i) state[i] = initial[i];
    current = rate * {params["Nominal cell capacity [A.h]"]};
}}

double sample(void) {{
    double next[{n}], voltage;
    const double *args[] = {{state, &current}};
    double *results[] = {{next, &voltage, &open_circuit}};
    step(args, results, 0, 0, 0);
    for (int i = 0; i < {n}; ++i) state[i] = next[i];
    return voltage;
}}
""")
    subprocess.run(
        ["clang", "--target=wasm32", "-O3", "-I.", "-c", "discharge.c"], check=True
    )
    subprocess.run(
        [
            "wasm-ld",
            "--no-entry",
            "--export=reset",
            "--export=sample",
            "--export=ocv",
            "--allow-undefined",
            "--strip-all",
            "discharge.o",
            "-o",
            "spm.wasm",
        ],
        check=True,
    )


def validate(binary):
    """Compare the browser solver with an independent, tightly converged solve."""
    results = subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
        import { readFileSync } from 'node:fs';
        const {loadModel, discharge} = await import(process.argv[1]);
        const model = await loadModel(readFileSync(process.argv[2]));
        for (const rate of [0.5, 1, 1.5, 2, 3]) {
          console.log(JSON.stringify([rate, discharge(model, rate)]));
        }
        """,
            DEST.with_name("model.mjs").as_uri(),
            str(binary),
        ],
        text=True,
    )
    for line in results.splitlines():
        rate, samples = json.loads(line)
        sim = pybamm.Simulation(
            pybamm.lithium_ion.SPM(),
            parameter_values=pybamm.ParameterValues("Chen2020"),
            C_rate=rate,
            solver=pybamm.IDAKLUSolver(atol=1e-11, rtol=1e-10),
        )
        sol = sim.solve([0, 8000])
        times, volts, ocv = np.array(samples).T
        assert volts[-1] == 2.5 and abs(times[-1] - sol.t[-1]) < 1
        for key, values in [(VOLTAGE, volts), (OCV, ocv)]:
            np.testing.assert_allclose(
                values[:-1], sol[key](times[:-1]), atol=1e-4, rtol=0
            )
        print(f"{rate}C matched PyBaMM through {times[-2]:.0f} s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Test the existing binary without recompiling",
    )
    if parser.parse_args().check:
        validate(DEST)
    else:
        with TemporaryDirectory() as directory, chdir(directory):
            export()
            binary = Path("spm.wasm")
            validate(binary)
            DEST.write_bytes(binary.read_bytes())
