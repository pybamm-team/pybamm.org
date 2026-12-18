---
releaseTag: v0.6.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.6.0: Smaller stored solutions with Hermite interpolation"
date: 2026-03-03
summary: "pybammsolvers 0.6.0 lets you reduce the number of points stored in a solution while retaining a continuous curve between them."
shortcutDepth: 1
---

If you need to keep many simulations in memory, you can now trade a small amount of interpolation accuracy for a smaller stored solution.

## Choosing how many points to keep
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#90](https://github.com/pybamm-team/pybammsolvers/pull/90)_

IDAKLU can remove points where the remaining values and slopes describe the curve closely enough. The [PyBaMM example](https://github.com/pybamm-team/PyBaMM/pull/5390) compares the power during a charge before and after reducing the number of stored points.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
