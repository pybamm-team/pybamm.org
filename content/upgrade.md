---
title: Coming back to PyBaMM?
summary: "What has changed in PyBaMM since you last used it, how to update older code, and how to reproduce results from older versions."
shortcutDepth: 2
---

PyBaMM is actively developed and, like most scientific software, it makes breaking changes from time to time. This page summarises the big changes and points you to the full details. First, check which version you are using:

```bash
python -c "import pybamm; print(pybamm.__version__)"
```

## Version numbers

PyBaMM's version numbering has changed several times over the years:

| Versions | Released | Scheme |
| --- | --- | --- |
| 0.1 – 0.4 | October 2019 – March 2021 | semantic-style `0.x` |
| 21.8 – 24.5 | September 2021 – July 2024 | calendar versioning `YY.MM` |
| 24.9.0 – 26.5.0 | September 2024 – May 2026 | `YY.MM.P` (patch number added) |
| 26.6.0.0 onwards | June 2026 – | `YY.MM.N.P`: year, month, feature release in that month, patch |

Since July 2026 (26.7.0.0) Git tags are prefixed `pybamm-v`. The [release policy](/release-policy/) explains versioning, deprecations and breaking changes.

## Packages

PyBaMM now lives in a monorepo with three packages, released separately on PyPI:

- `pybamm` — the main package.
- `pybammsolvers` — the compiled IDAKLU solver. It was split out in 25.1 and is installed automatically with `pip install pybamm`.
- `pybamm-model-zoo` — community- and partner-contributed models. It is optional: install it with `pip install pybamm-model-zoo`.

Since 26.3, `pybamm` no longer declares CasADi directly. Installing `pybamm` still brings in CasADi through `pybammsolvers`. See the [Ecosystem](/ecosystem/) page for more.

## Changes that alter results

{{< admonition important >}}
Some recent changes alter simulation results without any change to your code. If you are comparing against older published results, check the two items below.
{{< /admonition >}}

**Heat of mixing in 26.12.** Thermal lithium-ion models now include heat of mixing by default, except when using MSMR open-circuit potentials. The default for lead-acid models is unchanged. To reproduce earlier lithium-ion results, set the option explicitly.

```python
model = pybamm.lithium_ion.DFN({"thermal": "lumped", "heat of mixing": "false"})
```

**Particle discretisation in 26.12.** PyBaMM now uses a symmetric polynomial Galerkin method with 6 states per particle. The following example restores the previous scheme with 20 finite volumes.

```python
model = pybamm.lithium_ion.DFN()
var_pts = {**model.default_var_pts, "r_n": 20, "r_p": 20}
submesh_types = {
    **model.default_submesh_types,
    "negative particle": pybamm.Uniform1DSubMesh,
    "positive particle": pybamm.Uniform1DSubMesh,
}
spatial_methods = {
    **model.default_spatial_methods,
    "negative particle": pybamm.FiniteVolume(),
    "positive particle": pybamm.FiniteVolume(),
}
sim = pybamm.Simulation(
    model,
    var_pts=var_pts,
    submesh_types=submesh_types,
    spatial_methods=spatial_methods,
)
```

In general, check the "Breaking changes" section of each release in the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/main/CHANGELOG.md) between your old version and the new one.

## Common updates to older code

| Old | New | Since |
| --- | --- | --- |
| `Simulation.set_parameters()` | `Simulation.build()` | 26.12 |
| `Simulation.set_up_and_parameterise_experiment()` | `Simulation.build_for_experiment()` | 26.12 |
| `Simulation.set_initial_soc()`, `ParameterValues.set_initial_stoichiometries()` | `set_initial_state()` | 26.12 |
| `pybamm.step.CrateTermination` | `pybamm.step.CRateTermination` | 26.12 |
| `"... electrode diffusivity ..."` parameter names | `"... particle diffusivity ..."` | 26.12 |
| `ParameterValues.update(..., check_already_exists=False)` | `ParameterValues.update(...)` | 26.12 |
| `ParameterValues.create_from_bpx(..., target_soc=x)` | `create_from_bpx(...)` then `set_initial_state(x)` | 26.12 |
| Errors converting a state without `y` raised `ValueError` | they raise `pybamm.ModelError` | 26.12 |

For a complete, version-by-version list, see the "Breaking changes" sections of the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/main/CHANGELOG.md).

## Reproducing results from an older version

To reproduce results from a paper or project, pin the version of PyBaMM that was used. With `uv`, you can create a throwaway environment with the right Python in a single command:

```bash
uv run --python 3.11 --with "pybamm==23.9" python my_old_script.py
```

With `pip`, the equivalent is `pip install "pybamm==23.9"` in a fresh virtual environment.

Older versions of PyBaMM also need a compatible Python version:

| PyBaMM versions | Python |
| --- | --- |
| 0.4 – 21.8.post2 | 3.6 – 3.9 |
| 21.9 – 22.9 | 3.7 – 3.9 |
| 22.10 – 23.3 | 3.8 – 3.9 |
| 23.4 – 23.9 | 3.8 – 3.11 |
| 24.1 | 3.8 – 3.12 |
| 24.5 – 25.6 | 3.9 – 3.12 |
| 25.8 – 25.10 | 3.10 – 3.12 |
| 25.12 | 3.10 – 3.13 |
| 26.3 – 26.10.0.0 | 3.10 – 3.14 |
| 26.10.1.0 – 26.10.1.1 | 3.10 – 3.15 |
| 26.11 onwards | 3.11 – 3.15 |

Documentation for older versions is available from the version menu on [docs.pybamm.org]({{% param "docs.home" %}}) (for example [23.5](https://docs.pybamm.org/en/v23.5_a/)), and [GitHub releases](https://github.com/pybamm-team/PyBaMM/releases) list every version.

## Getting help

If you get stuck upgrading, ask on [GitHub Discussions (Q&A)](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a), mentioning the version you are upgrading from. [Ask PyBaMM](https://ionworks.com/experts/expert/pybamm) can also answer questions using the current documentation.
