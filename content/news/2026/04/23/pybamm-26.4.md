---
releaseTag: v26.4.0
title: "PyBaMM 26.4: Electrochemical impedance spectroscopy"
date: 2026-04-23
summary: PyBaMM 26.4 introduces electrochemical impedance spectroscopy, a shared model for experiment steps and ahead-of-time compilation for IDAKLU.
shortcutDepth: 1
---

PyBaMM 26.4 introduces electrochemical impedance spectroscopy (EIS). You can now use the same battery model to study a discharge in the time domain and the cell's response to a range of frequencies.

## Simulating an impedance spectrum
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

`pybamm.EISSimulation` takes a model and solves for its impedance at the frequencies you supply. This example plots the Nyquist diagram for a single particle model.

```python3
import numpy as np
import pybamm

model = pybamm.lithium_ion.SPM({"surface form": "differential"})
simulation = pybamm.EISSimulation(model)
simulation.solve(np.logspace(-4, 4, 30))
simulation.nyquist_plot()
```

**Update.** [PyBaMM 26.4.2](https://github.com/pybamm-team/PyBaMM/releases/tag/v26.4.2) corrected an error that scaled the impedance by the nominal cell capacity. Use the corrected version or a later release when comparing spectra with measurements.

## Sharing a model across experiment steps
_Implemented by [Martin Robinson](https://github.com/martinjrobins)_

Pass `experiment_model_mode="unified"` to `pybamm.Simulation` to reuse a single model and solver across compatible steps. This reduces the number of models that PyBaMM needs to build for a protocol with several different operating conditions.

## Compiling CasADi functions
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

You can now try ahead-of-time compilation with `pybamm.IDAKLUSolver(options={"compile": True})`. Compilation takes place during setup, so the cost can be spread over repeated solves of the same model.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
