---
title: A guide to battery modelling
summary: Choose a lithium-ion battery model, compare two discharge rates in PyBaMM and learn how to check voltage predictions against cell measurements.
lastmod: 2026-12-12
---

Battery modelling uses mathematical equations to predict how a cell responds to a load. For example, given a starting state of charge, a temperature and a current, how long can the cell supply power before its voltage drops below a device's operating limit?

## How does discharge rate affect usable capacity?

Run this Python example to discharge the same lithium-ion cell at **1C** and **2C**. Both simulations start from the same state at 25 °C and stop when the terminal voltage reaches 2.5 V.

```python
import pybamm

params = pybamm.ParameterValues("Chen2020")
rates = [1, 2]
sims = []
for rate in rates:
    sim = pybamm.Simulation(
        pybamm.lithium_ion.SPM(),
        parameter_values=params, C_rate=rate)
    sim.solve([0, 8000])
    sims.append(sim)
pybamm.dynamic_plot(sims, ["Voltage [V]"],
    labels=[f"{r}C" for r in rates])
```

The cell has a nominal capacity of 5 ampere-hours (Ah), so 1C draws 5 A. At constant current, the charge delivered in Ah is the current in amperes multiplied by the time in hours.

| Discharge rate | Current | Time to 2.5 V | Charge delivered |
| --- | --- | --- | --- |
| 1C | 5 A | 59.5 min | 4.96 Ah |
| 2C | 10 A | 28.9 min | 4.82 Ah |

Doubling the current more than halves the run time. At higher current, larger voltage losses from reaction kinetics and diffusion cause the cell to reach the cut-off earlier. That leaves some charge unused. This difference alone does not indicate permanent capacity loss.

These are predictions from PyBaMM's single particle model with the Chen2020 parameters. The model assumes a uniform electrolyte concentration, which can make its voltage predictions too optimistic at high currents. To watch lithium move between the electrode particles under a load you draw, try the [homepage experiment](/#home-title).

## Which battery model should I use?

Choose the simplest model that represents the process you want to study.

| What do you want to predict? | A model to start with |
| --- | --- |
| Voltage during a current pulse | An **equivalent circuit model** uses resistors and capacitors fitted to measured cell responses. |
| Lithium diffusion inside electrode particles | The **single particle model (SPM)** represents each electrode with one spherical particle. It is useful for quick comparisons at moderate currents. |
| How electrolyte transport affects voltage | The **SPM with electrolyte (SPMe)** adds variations in electrolyte concentration across the cell. |
| Where reactions occur within each electrode | The **Doyle–Fuller–Newman (DFN) model** resolves local reaction rates and transport through the porous electrodes. It takes more work to parameterise and solve. |

In the [model comparison notebook](https://docs.pybamm.org/en/stable/source/examples/notebooks/getting_started/tutorial-2-compare-models.html), run the SPM, SPMe and DFN in Python under the same load. Compare their terminal voltages, then look at electrolyte concentration to see what each model resolves.

For other chemistries, try the [sodium-ion DFN notebook](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/sodium-ion.html) or [compare three lead-acid models](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/lead-acid.html).

## How can I check a model against measurements?

1. Choose a [parameter set](https://docs.pybamm.org/en/stable/source/api/parameters/parameter_sets.html) for the cell you tested. Capacity alone cannot tell you whether its electrode materials and geometry match.
2. Reproduce the starting state of charge, temperature, [current profile and voltage limits](https://docs.pybamm.org/en/stable/source/examples/notebooks/getting_started/tutorial-5-run-experiments.html) of your test.
3. Plot measured and simulated voltage on the same time axis. Check the initial voltage drop, the shape of the curve and the time to cut-off separately.
4. Repeat with a discharge rate or temperature you held back when fitting the parameters. This tests whether the model predicts a different experiment.

[Run your first simulation in Python](/learn/) or [browse more worked examples](https://docs.pybamm.org/en/stable/source/examples/index.html).
