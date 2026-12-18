---
releaseTag: pybamm-v26.7.1.0
title: PyBaMM 26.7.1.0 restores voltage accuracy during current pulses
date: 2026-07-22
summary: PyBaMM 26.7.1.0 restores the previous voltage default for pulsed current simulations and adds tools for saving individual parameter values.
shortcutDepth: 1
---

PyBaMM 26.7.1.0 restores the default treatment of voltage used before [26.7.0.0](/news/2026/07/21/pybamm-26.7.0.0/). If you run simulations with current pulses, this change is particularly relevant.

## Voltage during a current pulse
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

A sudden change in current can produce a jump in voltage. With voltage included in the solver's error test, IDAKLU could fail at these jumps with the default tolerances. We also found that the voltage trace could be less accurate.

The `"voltage as a state"` option now defaults to `"false"` again. You can still enable it explicitly, and PyBaMM continues to enable it automatically for the `"explicit power"` and `"explicit resistance"` operating modes.

## Saving individual parameters
_Implemented by [Rob Timms](https://github.com/rtimms)_

Use `pybamm.serialize_parameter_value` and `pybamm.deserialize_parameter_value` to save and restore a single parameter value. If you have a dictionary of parameters, you can now pass it directly to `convert_parameter_values_to_json`.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
