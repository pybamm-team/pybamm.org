---
releaseTag: pybammsolvers-v0.9.0
title: "pybammsolvers 0.9.0: Prebuilt solver wheels for Linux on Arm"
date: 2026-07-21
summary: "pybammsolvers 0.9.0 adds Linux Arm64 wheels and requires NumPy 2 or later."
shortcutDepth: 1
---

You can now install the compiled solver package on supported Arm64 Linux systems without building it from source.

## Installing on Arm64
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5653](https://github.com/pybamm-team/PyBaMM/pull/5653)_

The new wheels target Linux on `aarch64` with glibc 2.34 or later. They also resolve a compatibility problem that prevented the solver from loading with the Arm64 CasADi wheel.

## Upgrading NumPy
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5647](https://github.com/pybamm-team/PyBaMM/pull/5647)_

This release requires NumPy 2.0 or later. If your environment pins NumPy to the 1.x series, update that constraint before upgrading pybammsolvers.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/PyBaMM/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
