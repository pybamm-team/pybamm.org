---
releaseTag: v26.6.1.0
title: "PyBaMM 26.6.1.0: Solving for voltage in every operating mode"
date: 2026-06-11
summary: PyBaMM 26.6.1.0 extends the voltage state option to all operating modes and fixes sensitivity calculations in unified experiments.
shortcutDepth: 1
---

PyBaMM 26.6.1.0 lets you solve for cell voltage as part of the model in all operating modes. This is particularly useful when the applied current depends on the voltage.

## Power and resistance control
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

At a prescribed power `P`, the current is `P / V`, but the cell voltage `V` itself depends on the current. The `"explicit power"` and `"explicit resistance"` modes now enable `"voltage as a state"` automatically to resolve this circular dependency.

The single particle model (SPM) and the single particle model with electrolyte (SPMe) now automatically select the algebraic surface form when you specify a particle size distribution.

## Sensitivities in experiments
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

When you calculate sensitivities with the unified experiment model, PyBaMM now keeps the internal inputs it uses to switch between steps out of the parameter Jacobian. This release also fixes a problem with setting the ambient temperature to a `pybamm.Scalar` in these experiments.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
