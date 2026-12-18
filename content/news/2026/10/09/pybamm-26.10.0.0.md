---
releaseTag: pybamm-v26.10.0.0
title: PyBaMM 26.10.0.0 reports solver statistics for each set of inputs
date: 2026-10-09
summary: PyBaMM 26.10.0.0 reports solver statistics for each set of inputs and supports direction-dependent transport on unstructured meshes.
shortcutDepth: 1
---

PyBaMM 26.10.0.0 makes it easier to investigate why some simulations in a parameter sweep take longer than others. If you pin your solver dependencies, update `pybammsolvers` to 0.11.0 or later alongside PyBaMM.

## Inspecting solver statistics
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

After a solve with IDAKLU, `solution.solver_statistics` tells you how many steps and nonlinear iterations the solver took and how often its error tests failed. For a cycling experiment, the totals include cycles you chose to omit with `save_at_cycles`.

## Sharing work between threads
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

In a sweep over discharge currents, a high-current simulation may reach the cut-off voltage well before a low-current one. IDAKLU now gives each free thread the next set of inputs as soon as it finishes a solve. If several solves fail, the error message identifies each affected set.

## Direction-dependent transport
_Implemented by [Alec Bills](https://github.com/aabills)_

`FiniteVolumeUnstructured` now accepts a different conductivity along each axis. This is useful for modelling heat conduction in a layered cell, where heat can travel more readily along the layers than across them. The method uses the conductivity normal to each face, so take care to align the mesh faces with the principal directions of conductivity.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
