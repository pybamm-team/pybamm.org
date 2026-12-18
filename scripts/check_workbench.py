# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["pybamm==26.12.0.0", "numpy"]
# ///
"""Compare the shipped browser kernel and its generated Python experiments."""

import ast
import json
import re
import subprocess
from pathlib import Path

import numpy as np
import pybamm

BROWSER = """
import { readFileSync } from "node:fs";
import { createModel, profiles, experiment, csv } from "./model.mjs";

const solve = await createModel(readFileSync("spm.wasm"));
const cases = { ...profiles,
  custom: Array.from({length:20},(_,i)=>i%11/4),
  maximum: Array(20).fill(2.5),
  restOnly: Array(20).fill(0),
};
for (const [name, rates] of Object.entries(cases)) {
  const readings = solve(rates);
  console.log(JSON.stringify({name, code:experiment(rates), output:csv(readings)}));
}
"""


def check(name, code, output):
    # Check snippet syntax and extract the literal list of steps without executing it.
    steps = next(
        ast.literal_eval(node.args[0])
        for node in ast.walk(ast.parse(code))
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "pybamm.Experiment"
    )
    simulation = pybamm.Simulation(
        pybamm.lithium_ion.SPM(),
        parameter_values=pybamm.ParameterValues("Chen2020"),
        experiment=pybamm.Experiment(steps),
    )
    solution = simulation.solve()
    lines = output.splitlines()
    assert len(lines) == 1202
    sample = np.loadtxt(lines[1:], delimiter=",")
    assert sample.shape == (1201, 16)
    np.testing.assert_array_equal(sample[:, 0], np.arange(1201))
    assert np.isfinite(sample).all()
    # The browser reports the new current at switches. PyBaMM reports the
    # previous step at the exact boundary, so sample just to its right.
    times = sample[:, 0].copy()
    times[1:-1] += 1e-8
    np.testing.assert_allclose(
        sample[:, 1] * 5, solution["Current [A]"](times), atol=1e-6
    )
    for column, variable in enumerate(
        ["Voltage [V]", "Bulk open-circuit voltage [V]"], 2
    ):
        np.testing.assert_allclose(
            sample[:, column], solution[variable](times), atol=5e-4, rtol=0
        )
    for start, electrode in [(4, "negative"), (10, "positive")]:
        variable = f"X-averaged {electrode} particle stoichiometry"
        np.testing.assert_allclose(
            sample[:, start : start + 6].T, solution[variable](times), atol=3e-4, rtol=0
        )
    print(f"{name} passed")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    data = subprocess.check_output(
        ["node", "--input-type=module", "-e", BROWSER],
        cwd=root / "assets/workbench",
        text=True,
    )
    cases = [json.loads(line) for line in data.splitlines()]
    # The homepage shows this snippet when the browser model cannot load.
    partial = (root / "layouts/partials/workbench.html").read_text()
    fallback = re.search(r"\$example := `(.*?)`", partial, re.DOTALL)[1]
    rest = next(case["code"] for case in cases if case["name"] == "rest")
    assert fallback == rest, "Update $example in layouts/partials/workbench.html"
    print("fallback matches the rest preset")
    for case in cases:
        check(**case)
