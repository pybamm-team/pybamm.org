---
releaseTag: v26.3.0
title: PyBaMM 26.3 lets you vary initial conditions in a parameter sweep
date: 2026-03-23
summary: PyBaMM 26.3 supports Python 3.14, lets you vary initial conditions across a parameter sweep and reduces the memory needed to store solutions.
shortcutDepth: 1
---

PyBaMM 26.3 makes it easier to run the same experiment from several starting conditions. You can now export discretised models to DiffSL and run PyBaMM on Python 3.14. If you use JAX on macOS, you will need a Mac with Apple silicon from this release onwards.

## Varying the initial conditions
_Implemented by [Pip Liggins](https://github.com/pipliggins)_

When passing a list of input dictionaries to `solve`, you can now include parameters that appear in the initial conditions. For example, if you define the initial cell temperature as an input parameter, you can compare discharges starting at different temperatures in one call.

## Reusing electrode state-of-health calculations
_Implemented by [Alec Bills](https://github.com/aabills)_

When fitting parameters, many successive simulations may start from the same electrode stoichiometries. With `cache_esoh=True`, a `Simulation` can reuse the electrode state-of-health calculation whenever the parameters it depends on stay the same.

## Storing fewer points with IDAKLU
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

The new `hermite_reduction_factor` option lets `IDAKLUSolver` remove redundant points from the Hermite interpolant used to evaluate a solution between time steps. This reduces the memory needed to store long simulations.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
