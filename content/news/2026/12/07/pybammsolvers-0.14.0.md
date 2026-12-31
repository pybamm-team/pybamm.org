---
releaseTag: pybammsolvers-v0.14.0
title: "pybammsolvers 0.14.0: IDAKLU support for models compiled with Rust"
date: 2026-12-07
summary: "pybammsolvers 0.14.0 adds a Rust backend for IDAKLU and corrects sensitivities at the start of a simulation and after breakpoints."
shortcutDepth: 1
---

With [PyBaMM 26.12.0.0](/news/2026/12/08/pybamm-26.12.0.0/), you can now use IDAKLU to solve a model whose equations are compiled with Rust.

## Using the Rust backend
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5961](https://github.com/pybamm-team/PyBaMM/pull/5961) and [#5962](https://github.com/pybamm-team/PyBaMM/pull/5962)_

Set `model.convert_to_format = "rust"` before solving with `IDAKLUSolver`. You can run several sets of inputs in parallel, request selected output variables and calculate forward sensitivities.

## Sensitivities at the start of a step
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5949](https://github.com/pybamm-team/PyBaMM/pull/5949)_

In a DFN simulation, the initial sensitivity of voltage to current could incorrectly appear to be zero. IDAKLU now calculates consistent initial sensitivities for equations in standard differential-algebraic form, both at the start and after each breakpoint.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
