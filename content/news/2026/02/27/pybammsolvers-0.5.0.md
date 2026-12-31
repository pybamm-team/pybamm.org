---
releaseTag: v0.5.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.5.0: Following a simulation as it runs"
date: 2026-02-27
summary: "pybammsolvers 0.5.0 adds an optional log of IDAKLU steps and restarts."
shortcutDepth: 1
---

When a long simulation slows down, you can now see how far IDAKLU has advanced while the solve is still running.

## Tracking progress
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#92](https://github.com/pybamm-team/pybammsolvers/pull/92)_

The optional logger records the step number and simulation time as the integrator advances. It also marks breakpoints and the calculation of consistent initial conditions, so you can see where the solver restarted.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
