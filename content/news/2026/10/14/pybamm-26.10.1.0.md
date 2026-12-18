---
releaseTag: pybamm-v26.10.1.0
title: "PyBaMM 26.10.1.0: Checks for misspelt parameter names"
date: 2026-10-14
summary: PyBaMM 26.10.1.0 adds Python 3.15 support, an optional check for misspelt parameters and corrections to two diffusivity functions.
shortcutDepth: 1
---

PyBaMM 26.10.1.0 adds support for Python 3.15 in both PyBaMM and `pybammsolvers`. It also gives you a way to catch typos when working with an existing parameter set.

## Checking parameter names
_Implemented by [SaltwaterEnergy Solutions](https://github.com/saltwater-energy-solutions)_

Pass `strict=True` when you only want to change parameters that are already in a set. If any name is missing, PyBaMM raises a `KeyError`, suggests similar names and leaves the entire set unchanged.

```python3
import pybamm

parameters = pybamm.ParameterValues("Chen2020")
parameters.update({"Current function [A]": 2.5}, strict=True)
```

The default is still `strict=False`, so you can continue to add new parameters with `update`.

## Corrections to diffusivity
_Implemented by [Shaurya Shukla](https://github.com/shaurya20335)_

If you use `Ai2020` or `Chayambuka2022`, you may see changes in your results. We corrected a unit conversion that made the electrolyte diffusivity in `Ai2020` too large by a factor of 10,000. In `Chayambuka2022`, the positive electrode diffusivity now uses the concentration in the solid particles.

## Installing finite element dependencies
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

For two- and three-dimensional finite element meshes, `pip install "pybamm[fem]"` installs both scikit-fem and meshio.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
