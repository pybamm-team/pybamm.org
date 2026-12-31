---
releaseTag: v0.1.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.1.0: Memory management in IDAKLU"
date: 2025-01-27
summary: "pybammsolvers 0.1.0 fixes how the serial and parallel IDAKLU solvers release memory."
shortcutDepth: 1
---

The compiled solvers used by PyBaMM now ship in a separate Python package, [pybammsolvers](/ecosystem/). PyBaMM installs it for you.

## Releasing solver memory
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#25](https://github.com/pybamm-team/pybammsolvers/pull/25)_

Version 0.1.0 fixes a memory management issue when an IDAKLU solver is destroyed. The fix covers both the serial solver and the OpenMP solver used for parallel runs.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
