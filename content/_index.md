---
title: Physics-based battery modelling in Python
lastmod: 2026-12-12
summary: "PyBaMM is an open-source Python package for physics-based battery simulation. Try a lithium-ion cell discharge in your browser, explore models and run your first experiment."
intro: "PyBaMM is an open-source Python library for simulating battery performance, degradation and thermal behaviour."
topics:
  - title: Electrochemistry
    image: electrodes
    notebook: getting_started/tutorial-2-compare-models
    text: Compare voltage and lithium concentration in three lithium-ion models. See where the single particle model and the full DFN agree.
  - title: Degradation and heat
    image: particles
    notebook: models/coupled-degradation
    text: "Study how lithium plating, SEI growth and particle cracking interact. Explore [thermal models](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/thermal-models.html) to see how a cell heats up."
  - title: Cycling experiments
    image: cycles
    notebook: getting_started/tutorial-5-run-experiments
    text: Write a discharge, rest and charge sequence in plain English. Plot the voltage and current as the cell moves through each step.
resources:
  - title: Returning to PyBaMM?
    text: "Check [what’s changed](/upgrade/), explore [parameter sets](https://docs.pybamm.org/en/stable/source/api/parameters/parameter_sets.html) or revisit the [training notebooks](/training/)."
  - title: Join the community
    text: "[Ask a question](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a), [contribute a model](/contribute/) or explore the [PyBaMM ecosystem](/ecosystem/)."
  - title: Citing PyBaMM
    text: "If you use PyBaMM in your research, [cite our paper](/publications/). See [publications using PyBaMM](https://scholar.google.com/scholar?scisbd=2&hl=en&as_sdt=2005&sciodt=0,5&cites=3486438601842147343&scipsc=)."
---

```bash
pip install "pybamm[plot]"
```

```python
import pybamm

model = pybamm.lithium_ion.DFN()
sim = pybamm.Simulation(model)
sim.solve([0, 3600])
sim.plot()
```
