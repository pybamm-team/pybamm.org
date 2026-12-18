---
releaseTag: v0.8.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.8.0: Parallel simulations on Windows"
date: 2026-04-27
summary: "pybammsolvers 0.8.0 fixes a crash in parallel simulations and adds a nonlinear solver for algebraic equations."
shortcutDepth: 1
---

If you have seen an `invalid vector subscript` error when running several simulations at once on Windows, this release fixes a cause of that crash.

## Running several simulations at once
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#101](https://github.com/pybamm-team/pybammsolvers/pull/101)_

Parallel simulations could interfere with one another when they evaluated the same CasADi function. Each solver now has its own copy of the functions it needs.

## Solving algebraic equations
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#99](https://github.com/pybamm-team/pybammsolvers/pull/99)_

The new nonlinear solver can solve the algebraic part of a model within IDAKLU. The [companion change in PyBaMM](https://github.com/pybamm-team/PyBaMM/pull/5459) describes how it checks that the solution meets the requested tolerance.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
