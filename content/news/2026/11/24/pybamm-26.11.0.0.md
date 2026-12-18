---
releaseTag: pybamm-v26.11.0.0
title: PyBaMM 26.11.0.0 adds Bode plots for comparing impedance spectra
date: 2026-11-24
summary: PyBaMM 26.11.0.0 adds Bode plots, experiment steps that control any model parameter and a parameter set for the Molicel P45B.
shortcutDepth: 1
---

PyBaMM 26.11.0.0 gives you more control over experiments and new ways to compare impedance spectra. This release also introduces a Rust expression compiler and raises the minimum Python version to 3.11.

## Comparing impedance spectra
_Implemented by [Rob Timms](https://github.com/rtimms)_

`EISSimulation.plot()` now shows both Nyquist and Bode plots. The Bode plots show how the magnitude and phase of the impedance change with frequency. To compare spectra at several states of charge, use `pybamm.eis_plot` to overlay the results with a label for each simulation.

## Controlling a parameter during an experiment
_Implemented by [Ferran Brosa Planella](https://github.com/brosaplanella)_

A `pybamm.step.ControlStep` can hold a model parameter at a specified value or adjust it until a chosen expression is zero. For example, you can change the ambient temperature between rest periods. In a battery model, the cell rests during a control step unless the step controls the current.

## Parameters for the Molicel P45B
_Implemented by [Katie Lukow](https://github.com/katielukow-AE)_

The `MolicelP45B_AboutEnergy2026` parameter set describes a cell with a graphite–silicon oxide negative electrode and an NCA positive electrode. Install `pybamm[bpx]` to load the set from its BPX file. Use a DFN model with two negative electrode phases, hysteresis in the silicon phase and contact resistance.

## Installation changes
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

The PyBaMM wheels include the new expression compiler written in Rust. Building PyBaMM from source now requires Cargo 1.89 or later. If you still use Python 3.10, you can continue to use the 26.10 series.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
