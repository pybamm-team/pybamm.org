---
releaseTag: pybammsolvers-v0.12.0
title: "pybammsolvers 0.12.0: More detail between solver steps"
date: 2026-11-11
summary: "pybammsolvers 0.12.0 adds control over interpolation between time steps, fixes a Windows crash in parallel solves and requires Python 3.11 or later."
shortcutDepth: 1
---

You can now request extra points where a straight line between two solver steps would miss detail in the voltage curve.

## Resolving changes in voltage
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#5998](https://github.com/pybamm-team/PyBaMM/pull/5998)_

The new `upsampling_tolerance` option controls when to add points between solver steps. During a voltage-controlled experiment step, the solver uses the current trace to decide where the extra points are needed.

## Parallel runs on Windows
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#6026](https://github.com/pybamm-team/PyBaMM/pull/6026)_

Simulations using several threads could crash while calculating the initial conditions for algebraic equations. Each thread now uses its own copy of the functions for that calculation.

## Python versions
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5895](https://github.com/pybamm-team/PyBaMM/pull/5895)_

You need Python 3.11 or later to install this release. Support for Python 3.10 has ended.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
