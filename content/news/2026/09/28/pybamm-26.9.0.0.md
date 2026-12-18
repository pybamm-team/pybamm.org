---
releaseTag: pybamm-v26.9.0.0
title: PyBaMM 26.9.0.0 brings the DFN model to unstructured meshes
date: 2026-09-28
summary: PyBaMM 26.9.0.0 brings the DFN model to unstructured meshes and introduces the model zoo and the Bonkile2024 parameter set.
shortcutDepth: 1
---

PyBaMM 26.9.0.0 builds on the [unstructured meshes introduced in August](/news/2026/08/18/pybamm-26.8.0.0/). You can now solve a Doyle–Fuller–Newman (DFN) model on these meshes and visualise the results.

## A DFN model in two and three dimensions
_Implemented by [Alec Bills](https://github.com/aabills)_

In `BasicDFNUnstructured`, set `"dimensionality"` to `1` for an x–z cross-section of the cell or `2` for the full x–y–z geometry. The model uses the new `FiniteVolumeUnstructured` spatial method.

`QuickPlot` can display scalar and vector fields on a two-dimensional mesh. For an interactive view with VTK, use `pybamm.dynamic_plot(solution, backend="vtk")`.

## The PyBaMM model zoo
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

The [model zoo](https://github.com/pybamm-team/PyBaMM/tree/{{% param "releaseTag" %}}/packages/pybamm-model-zoo) gives community members and partners a place to share models. Each model comes with its own examples, tests and citation. The linearised single particle model is an example you can follow when contributing a model of your own.

## A graphite–silicon parameter set
_Implemented by [Dharshannan Sugunan](https://github.com/Dharshannan)_

The `Bonkile2024` parameter set pairs a graphite–silicon negative electrode with an NMC positive electrode. It includes parameters for particle mechanics, stress-driven loss of active material, SEI growth and partially reversible lithium plating.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
