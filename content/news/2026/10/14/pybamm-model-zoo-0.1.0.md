---
releaseTag: pybamm-model-zoo-v0.1.0
title: "PyBaMM Model Zoo 0.1.0: Community battery models for PyBaMM"
date: 2026-10-14
summary: "PyBaMM Model Zoo 0.1.0 introduces a collection of contributed models, including a multilayer pouch cell with a separate temperature field in each zone."
shortcutDepth: 1
---

The first release of the PyBaMM Model Zoo gives you a way to try models contributed by the community. You can also use an existing model as a starting point for sharing your own.

## Exploring the collection
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5727](https://github.com/pybamm-team/PyBaMM/pull/5727)_

Each model comes with examples, tests and a citation. The linearised single particle model, `linearised_spm`, shows how to organise those files when you contribute a model.

## Temperature in a pouch cell stack
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5815](https://github.com/pybamm-team/PyBaMM/pull/5815)_

The `multilayer_3d_thermal` model divides a stack into zones through its thickness. Each zone has its own three-dimensional temperature field and electrochemical model, so you can compare temperatures at different depths in the stack.

## Installing the models
_Contributed by [Brady Planden](https://github.com/BradyPlanden) in [#5881](https://github.com/pybamm-team/PyBaMM/pull/5881)_

Install the collection separately with `pip install pybamm-model-zoo`. To include all optional dependencies, including the meshing tools for the pouch cell model, use `pip install "pybamm-model-zoo[zoo-all]"`.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/packages/pybamm-model-zoo/CHANGELOG.md) for the full list of changes.
