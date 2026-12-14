# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["pybamm==26.12.0.0", "casadi==3.8.1", "numpy", "scipy"]
# ///
"""Generate the homepage's isothermal SPM module using Clang and wasm-ld."""

import subprocess
import tempfile
from contextlib import chdir
from pathlib import Path

import casadi as ca
import numpy as np
import pybamm
from scipy.linalg import expm

dest = Path(__file__).resolve().parents[1] / "assets/workbench/spm.wasm"
params = pybamm.ParameterValues("Chen2020")
capacity = params["Nominal cell capacity [A.h]"]
params.update({"Current function [A]": "[input]"})
sim = pybamm.Simulation(pybamm.lithium_ion.SPM(), parameter_values=params)
sim.build()
# Keep the six radial samples aligned with the renderer and CSV columns.
for sign in ("negative", "positive"):
    nodes = sim._mesh[f"{sign} particle"].nodes
    np.testing.assert_allclose(
        nodes / nodes[-1],
        [0.26954316, 0.51909613, 0.73015201, 0.8870626, 0.97822866, 1.0],
    )
quantities = ["Voltage [V]", "Bulk open-circuit voltage [V]"] + [
    f"X-averaged {sign} particle stoichiometry" for sign in ("negative", "positive")
]
model = sim.built_model.export_casadi_objects(quantities)
x, current = model["x"], model["inputs"]
n = x.numel()
rhs = ca.Function("rhs", [x, current], [model["rhs"]])
# For this isothermal SPM the dynamics are linear with a constant-current
# source during each step. Use the exact one-second transition for each step.
matrix = np.zeros((n + 1, n + 1))
matrix[:n, :n] = ca.evalf(model["jac_rhs"])
matrix[:n, n:] = rhs(0, 1)
assert np.allclose(rhs(0, 0), 0)
assert np.allclose(rhs(1, 5).full().ravel(), matrix[:n] @ np.r_[np.ones(n), 5])
step = ca.Function(
    "step",
    [x, current],
    [
        expm(matrix)[:n] @ ca.vertcat(x, current),
        ca.vertcat(*(model["variables"][key] for key in quantities)),
    ],
).expand()
assert step.size1_out(1) == 14
initial = ", ".join(map(str, ca.evalf(model["x0"]).full().ravel().tolist()))
with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
    step.generate("spm.c", {"with_mem": False})
    Path("math.h").write_text("""
double fmin(double, double), fmax(double, double), hypot(double, double);
double asinh(double), exp(double), log(double), tanh(double), sqrt(double);
""")
    Path("demo.c").write_text(f"""
#include "spm.c"
static double states[2][{n}], outputs[14];
static int active;
void reset(void) {{
    const double initial[] = {{ {initial} }};
    active = 0;
    for(int i=0; i<{n}; i++) states[0][i] = initial[i];
}}
double sample(double rate) {{
    double amps = rate * {capacity};
    const double *inputs[] = {{ states[active], &amps }};
    active = 1 - active;
    double *results[] = {{ states[active], outputs }};
    step(inputs, results, 0, 0, 0);
    return outputs[0];
}}
double *data(void) {{ return outputs; }}
""")
    subprocess.run(
        [
            "clang",
            "--target=wasm32",
            "-O3",
            "-nostdlib",
            "-I.",
            "-c",
            "demo.c",
            "-o",
            "demo.o",
        ],
        check=True,
    )
    subprocess.run(
        [
            "wasm-ld",
            "--no-entry",
            "--allow-undefined",
            "--strip-all",
            "--export=reset",
            "--export=sample",
            "--export=data",
            "demo.o",
            "-o",
            "spm.wasm",
        ],
        check=True,
    )
    dest.write_bytes(Path("spm.wasm").read_bytes())
