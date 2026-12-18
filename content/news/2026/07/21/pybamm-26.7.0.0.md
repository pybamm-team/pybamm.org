---
releaseTag: pybamm-v26.7.0.0
title: "PyBaMM 26.7.0.0: Cell voltage as a state variable by default"
date: 2026-07-21
summary: PyBaMM 26.7.0.0 adds support for older BPX files and Linux on Arm, changes the default treatment of voltage and requires NumPy 2.
shortcutDepth: 1
---

PyBaMM 26.7.0.0 is the first release since PyBaMM and `pybammsolvers` moved into the same repository. We still publish the two packages independently. Look for tags starting with `pybamm-v` to find PyBaMM releases on GitHub.

## Voltage as a state variable
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

In this release, PyBaMM solves for voltage as an algebraic variable by default. This makes reading the voltage trace faster because the solver has already calculated and stored it. It also means the single particle model now contains an algebraic equation.

**Update.** [PyBaMM 26.7.1.0](/news/2026/07/22/pybamm-26.7.1.0/) restored the previous default after we found problems with pulsed currents.

## Solver and installation changes
_Implemented by [Marc Berliner](https://github.com/MarcBerliner) and [Brady Planden](https://github.com/BradyPlanden)_

PyBaMM and `pybammsolvers` now require NumPy 2.0 or later. Prebuilt solver wheels are available for Linux on Arm64.

We have deprecated `CasadiSolver`, `ScipySolver` and `CasadiAlgebraicSolver`. We recommend `IDAKLUSolver` for time-dependent models and `NonlinearSolver` for algebraic systems.

## Importing older parameter sets
_Implemented by [Rob Timms](https://github.com/rtimms)_

You can again import BPX 0.x files. The BPX library attempts to convert them to the 1.x format and issues a warning. PyBaMM also accepts files without a `State` section, using the reference temperature for the initial and ambient temperatures in that case.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
