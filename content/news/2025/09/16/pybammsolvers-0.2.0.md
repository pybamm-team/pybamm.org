---
releaseTag: v0.2.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.2.0: Sensitivities for spatially varying outputs"
date: 2025-09-16
summary: "pybammsolvers 0.2.0 corrects sensitivities for selected outputs, adds a way to stop slow simulations and drops Python 3.9 support."
shortcutDepth: 1
---

If you use selected outputs to fit a model to data, check whether you included any variables that vary across the cell. Their sensitivities may have been incomplete.

## Sensitivities across the cell
_Contributed by [Pip Liggins](https://github.com/pipliggins) in [#52](https://github.com/pybamm-team/pybammsolvers/pull/52)_

When you requested a spatial variable through `output_variables`, the solver saved its sensitivity at only the first position. This could also shift the sensitivities of later outputs in the list. The solver now returns the full set of values.

## Stopping a slow simulation
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#57](https://github.com/pybamm-team/pybammsolvers/pull/57)_

During a parameter fit, a single trial can take very small time steps and hold up the search. You can now ask IDAKLU to stop a simulation that is making too little progress.

## Python versions
_Contributed by [Eric G. Kratz](https://github.com/kratman) in [#47](https://github.com/pybamm-team/pybammsolvers/pull/47)_

This release drops support for Python 3.9. If you still use it, upgrade Python before installing pybammsolvers 0.2.0.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
