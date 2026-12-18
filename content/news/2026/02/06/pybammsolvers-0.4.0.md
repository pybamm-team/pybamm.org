---
releaseTag: v0.4.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.4.0: Solver statistics across an entire simulation"
date: 2026-02-06
summary: "pybammsolvers 0.4.0 reports cumulative solver statistics across restarts and adds Python 3.14 support."
shortcutDepth: 1
---

If your simulation restarts the integrator partway through a run, the statistics printed at the end now cover the whole run.

## Counting work across restarts
_Contributed by [Andreas Zach](https://github.com/zandivx) in [#84](https://github.com/pybamm-team/pybammsolvers/pull/84)_

Previously, restarting the integrator reset its counters. A long simulation could appear to have taken only a few steps if its final segment was short. IDAKLU now adds up the counts from every segment.

## Python 3.14 support
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#79](https://github.com/pybamm-team/pybammsolvers/pull/79)_

You can now use pybammsolvers with Python 3.14. This release also updates CasADi to 3.7.2.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
