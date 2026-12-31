---
releaseTag: v0.3.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.3.0: NumPy 2 support"
date: 2025-09-18
summary: "pybammsolvers 0.3.0 removes the upper limit on the NumPy version required by the solver package."
shortcutDepth: 1
---

You can now install pybammsolvers in an environment that uses NumPy 2.

## Keeping your NumPy version
_Contributed by [Eric G. Kratz](https://github.com/kratman) in [#49](https://github.com/pybamm-team/pybammsolvers/pull/49)_

Earlier releases required NumPy below 2.0. The solver package no longer imposes that restriction, so you can keep NumPy 2 if the other packages in your environment also support it.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
