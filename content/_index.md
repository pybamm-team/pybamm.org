---
title: Physics-based battery modelling in Python
summary: "PyBaMM is an open-source Python library for simulating battery performance, degradation and thermal behaviour with DFN, SPM, SPMe and equivalent circuit models."
topics:
  - title: Electrochemistry
    plot: discharge
    notebook: compare
    description: Compare voltage and lithium concentration in three lithium-ion models. See where the single particle model and the full DFN agree.
  - title: Degradation and heat
    plot: degradation
    notebook: degradation
    description: Study how lithium plating, SEI growth and particle cracking interact. Explore [thermal models]({{% param "docs.thermal" %}}) to see how a cell heats up.
  - title: Cycling experiments
    plot: cycling
    notebook: cycling
    description: Write a discharge, rest and charge sequence in plain English. Plot the voltage and current as the cell moves through each step.
---

## Your first simulation

The interactive example uses a single particle model. The [battery modelling guide](/battery-modelling/) shows how including the electrolyte changes the predicted voltage. Run the Doyle–Fuller–Newman (DFN) model in Python to inspect lithium concentrations and electrode potentials during an hour of discharge.

[Open the first tutorial]({{% param "docs.first" %}})
