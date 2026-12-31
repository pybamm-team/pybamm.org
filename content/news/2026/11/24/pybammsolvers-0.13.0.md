---
releaseTag: pybammsolvers-v0.13.0
title: "pybammsolvers 0.13.0: Stopping a simulation when a rate changes"
date: 2026-11-24
summary: "pybammsolvers 0.13.0 adds events based on time derivatives and gives you control over the accuracy of forward sensitivities."
shortcutDepth: 1
---

You can now stop a simulation when the rate of change of a quantity reaches a threshold. For example, you can use the slope of the voltage trace as a stopping condition.

## Events based on time derivatives
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#6056](https://github.com/pybamm-team/PyBaMM/pull/6056)_

IDAKLU can evaluate an event that depends on a time derivative. This lets you specify a limit on how quickly the voltage changes even when there is no single voltage at which you want to stop.

## Sensitivity tolerances and stored data
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5947](https://github.com/pybamm-team/PyBaMM/pull/5947)_

Turn on `sensitivity_error_control` to include forward sensitivities in the local error test. This can increase solve time. If you read the time derivatives of sensitivities directly from `ypS`, enable `hermite_sensitivities` to keep them. That array is now empty by default.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
