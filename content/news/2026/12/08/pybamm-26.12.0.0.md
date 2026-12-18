---
releaseTag: pybamm-v26.12.0.0
title: PyBaMM 26.12.0.0 shows how each electrode contributes to impedance
date: 2026-12-08
summary: PyBaMM 26.12.0.0 adds three-electrode impedance simulations, a Rust solver backend and a new default method for diffusion in particles.
shortcutDepth: 1
---

PyBaMM 26.12.0.0 lets you separate the contributions of the two electrodes to a cell's impedance. You can also run simulations with a new Rust backend. If you are comparing results with earlier versions, check the new defaults for particle diffusion and heat generation below.

## Three-electrode impedance spectroscopy
_Implemented by [Pierfrancesco Ombrini](https://github.com/Ombrini)_

Where does a feature in a cell's impedance spectrum come from? Insert a reference electrode before creating an `EISSimulation` and the Nyquist plot will show the impedance of each electrode alongside the full cell response.

```python3
import numpy as np
import pybamm

model = pybamm.lithium_ion.SPM({"surface form": "differential"})
model.insert_reference_electrode()
simulation = pybamm.EISSimulation(model)
solution = simulation.solve(np.logspace(-4, 4, 50))
solution.nyquist_plot()
```

The [three-electrode example](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/examples/scripts/run_eis_three_electrode_simulation.py) shows how to check that the electrode impedances add up to the cell impedance.

## Diffusion in spherical particles
_Implemented by [Marc Berliner](https://github.com/MarcBerliner)_

PyBaMM now uses `SymmetricPolynomialGalerkin` by default to solve for diffusion in spherical particles. This method represents the radial concentration profile with a polynomial and conserves mass. It uses six states per particle by default. To reproduce the previous discretisation, use `FiniteVolume` with `Uniform1DSubMesh` and 20 points in the particle.

## Heat of mixing
_Implemented by [Alec Bills](https://github.com/aabills)_

Thermal lithium-ion models now include the heat of mixing by default, except when using multi-species multi-reaction (MSMR) open-circuit potentials. When comparing with earlier results, set `"heat of mixing"` to `"false"` to recover the previous setting. You can see its contribution in `plot_thermal_components`.

## Solving models with Rust
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

Set `model.convert_to_format = "rust"` to use compiled Rust functions with `IDAKLUSolver`. The new `pybamm.DiffsolSolver` also performs the time integration in Rust. Both can solve several sets of inputs in parallel and calculate forward sensitivities.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
