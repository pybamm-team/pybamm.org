---
releaseTag: v26.6.2.0
title: PyBaMM 26.6.2.0 reads the initial state of charge from BPX files
date: 2026-06-16
summary: PyBaMM 26.6.2.0 reads the initial state of charge from BPX files and lets contact resistance vary with cell temperature.
shortcutDepth: 1
---

PyBaMM 26.6.2.0 adds two ways to bring simulations closer to the conditions of a particular test. You can initialise the cell from a Battery Parameter eXchange (BPX) file and model how its series resistance changes as the cell warms up.

## Initial state of charge from BPX
_Implemented by [Rob Timms](https://github.com/rtimms)_

If the `State` section of a BPX file specifies an initial state of charge, `ParameterValues.create_from_bpx` now uses it to initialise the cell. The same applies to `create_from_bpx_obj`. Both check that the value lies between 0 and 1 and support cells with blended electrodes.

If you have been setting the initial state manually after importing a BPX file, check whether the file already specifies the value you want.

## Temperature-dependent resistance
_Implemented by [Rob Timms](https://github.com/rtimms)_

You can now supply `"Contact resistance [Ohm]"` as a function of the volume-averaged cell temperature. Despite its name, this parameter represents a lumped series resistance. You can still use a constant value with any of the thermal models.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
