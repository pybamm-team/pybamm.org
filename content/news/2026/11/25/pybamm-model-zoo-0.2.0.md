---
releaseTag: pybamm-model-zoo-v0.2.0
title: "PyBaMM Model Zoo 0.2.0: Dual-continuum models for porous electrodes"
date: 2026-11-25
summary: "PyBaMM Model Zoo 0.2.0 adds the dual-continuum models of Paten and colleagues and includes plotting support in a fresh installation."
shortcutDepth: 1
---

How would a simulation change if you used the measured structure of an electrode to describe lithium transport in the active material? You can now explore that question with the `dual_continuum` model.

## Using electrode microstructure
_Contributed by [isaacbasil](https://github.com/isaacbasil) in [#5911](https://github.com/pybamm-team/PyBaMM/pull/5911)_

The model keeps the electrolyte and reaction equations of the DFN. It uses a calculation on the electrode microstructure to relate the average lithium concentration in the active material to the concentration at its surface. This lets you work with shapes measured in an image.

## Plotting the examples
_Contributed by [Robert Timms](https://github.com/rtimms) in [#5926](https://github.com/pybamm-team/PyBaMM/pull/5926)_

The Model Zoo now installs the plotting dependencies used by its examples. You can run the plotting code in the model guides in a fresh environment without installing those dependencies separately.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/packages/pybamm-model-zoo/CHANGELOG.md) for the full list of changes.
