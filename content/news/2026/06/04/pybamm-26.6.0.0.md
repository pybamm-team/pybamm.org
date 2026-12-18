---
releaseTag: v26.6.0.0
title: "PyBaMM 26.6.0.0: Electrode conductivity as a function of stoichiometry"
date: 2026-06-04
summary: PyBaMM 26.6.0.0 introduces four-part version numbers, stoichiometry-dependent electrode conductivity and faster processing of long experiments.
shortcutDepth: 1
---

PyBaMM 26.6.0.0 is the first release under our [new versioning scheme](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/RELEASE.md). The first two numbers still give the year and month. The third counts feature releases within the month, starting at zero, and the fourth counts patches to that feature release.

## Electrode conductivity
_Implemented by [Alec Bills](https://github.com/aabills)_

In lithium-ion and sodium-ion models, the electronic conductivity of each electrode can now depend on stoichiometry as well as temperature. If you supply a conductivity function, give it both arguments in the order `(stoichiometry, temperature)`, even if it only uses temperature. Constant conductivities need no changes.

## Long cycling experiments
_Implemented by [Brady Planden](https://github.com/BradyPlanden) and [Marc Berliner](https://github.com/MarcBerliner)_

PyBaMM now combines the solutions for individual cycles in one pass. Previously, each new cycle could cause PyBaMM to copy the entire history of the experiment. The unified experiment model also uses less memory when a protocol contains many steps.

## Saving and loading models
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

PyBaMM now checks that it can reconstruct the objects you save. For example, if a mesh contains a submesh that PyBaMM cannot reload, you will get a `pybamm.SerialisationError` when saving the model. You can still load files written by earlier versions.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
