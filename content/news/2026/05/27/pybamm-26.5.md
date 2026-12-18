---
releaseTag: v26.5.0
title: PyBaMM 26.5 tracks how each material in a composite electrode ages
date: 2026-05-27
summary: PyBaMM 26.5 adds per-phase ageing summaries for composite electrodes and an option to store only the start and end of each experiment step.
shortcutDepth: 1
---

With PyBaMM 26.5 you can follow how each material in a composite electrode ages over thousands of cycles while keeping just the endpoints of each step.

## Tracking the phases of a composite electrode
_Implemented by [Rob Timms](https://github.com/rtimms)_

How much capacity has each active material lost? The default summary variables now include capacity, loss of active material and lithium inventory for each phase. You can also track how much lithium each phase loses to plating and to the solid electrolyte interphase (SEI), including SEI growth on cracks. The totals for each electrode are still available.

## Keeping the endpoints of each step
_Implemented by [Rob Timms](https://github.com/rtimms)_

For a cycling experiment where you only need the first and last values of each step, use `pybamm.IDAKLUSolver(store_first_last=True)`. You can combine this with `output_variables` to reduce memory use further.

Leave this option off if you need the voltage curve within a step. With only the endpoints stored, PyBaMM interpolates linearly between them.

## Repeated solves
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

`Simulation.solve` now clears the previous solution before starting a new solve. If a solve fails, `sim.solution` will be `None`. Keep a reference to any earlier solution you want to compare with the next run.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
