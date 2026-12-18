---
releaseTag: v25.12.0
title: PyBaMM 25.12 calculates new outputs without rerunning a simulation
date: 2026-01-21
summary: PyBaMM 25.12 adds custom outputs after a solve, spatially varying electrode properties and support for Python 3.13.
shortcutDepth: 1
---

PyBaMM 25.12 is here! You can now calculate new quantities from a completed simulation and describe how the composition of an electrode varies across a cell. This release also adds support for Python 3.13.

## Calculating new outputs after a solve
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

If you have already run a simulation and decide you want to plot another quantity, you can use `solution.observe` to evaluate a PyBaMM expression. For example, you can calculate the power delivered by the cell from the current and voltage without solving the model again.

```python3
import pybamm

model = pybamm.lithium_ion.SPM()
solution = pybamm.Simulation(model).solve([0, 3600])
power = solution.observe(model.variables["Current [A]"] * model.variables["Voltage [V]"])
```

## Spatial variation in electrode properties
_Implemented by [Simon O'Kane](https://github.com/DrSOKane)_

Porosity and active material volume fractions can now vary in all three spatial directions. In `BasicDFN2D`, for example, you can specify a porosity that varies both through the thickness of the electrode and along its height.

## Updating parameter values
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

`ParameterValues.update` now accepts new keys by default. Check the spelling of parameter names when updating an existing set, as a typo can create a new entry and leave the original value unchanged. The `check_already_exists` argument is deprecated.

**Update.** [PyBaMM 26.10.1.0](/news/2026/10/14/pybamm-26.10.1.0/#checking-parameter-names) added `strict=True` for checking parameter names.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
