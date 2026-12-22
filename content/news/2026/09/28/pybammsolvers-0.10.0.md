---
releaseTag: pybammsolvers-v0.10.0
title: "pybammsolvers 0.10.0: Sensitivities for parameters on different scales"
date: 2026-09-28
summary: "pybammsolvers 0.10.0 scales each parameter separately in sensitivity calculations and updates CasADi to 3.8.1."
shortcutDepth: 1
---

A diffusion coefficient can be many orders of magnitude smaller than the other parameters in a fit. That difference used to make some sensitivity calculations difficult to solve.

## Small diffusion coefficients
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5783](https://github.com/pybamm-team/PyBaMM/pull/5783)_

IDAKLU now accounts for the magnitude of each parameter when checking sensitivities. This matters, for example, when calculating how a DFN solution changes with the positive particle diffusivity in the Chen2020 parameter set.

## CasADi compatibility
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5761](https://github.com/pybamm-team/PyBaMM/pull/5761)_

This release uses CasADi 3.8.1. If your environment specifies a CasADi version separately, check that it matches this requirement.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
