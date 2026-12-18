---
releaseTag: pybammsolvers-v0.11.0
title: "pybammsolvers 0.11.0: Parallel parameter sweeps with uneven run times"
date: 2026-10-09
summary: "pybammsolvers 0.11.0 shares work across threads as they become free and reports solver statistics for each set of inputs."
shortcutDepth: 1
---

Some simulations in a parameter sweep finish much earlier than others. IDAKLU can now put those free threads to work on the remaining simulations.

## Running the next simulation
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5782](https://github.com/pybamm-team/PyBaMM/pull/5782)_

Each thread takes the next available set of inputs when it finishes a solve. If several simulations fail, the error message identifies each affected set so you can investigate them individually.

## Comparing solver statistics
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5782](https://github.com/pybamm-team/PyBaMM/pull/5782)_

You can compare the number of steps, nonlinear iterations and failed error tests for each set of inputs. In [PyBaMM 26.10.0.0](/news/2026/10/09/pybamm-26.10.0.0/), these counts are available through `solution.solver_statistics`.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
