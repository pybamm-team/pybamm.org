---
title: Learn PyBaMM
layout: learn
summary: Run your first battery simulation in Python, compare the SPM, SPMe and DFN, and choose a parameter set for your cell.
intro: Simulate an hour of discharge in a lithium-ion cell and plot the voltage. To run it without installing PyBaMM, open the first tutorial and select the Google Colab button.
example: |
  import pybamm

  model = pybamm.lithium_ion.DFN()
  sim = pybamm.Simulation(model)
  sim.solve([0, 3600])
  sim.plot()
guides:
  - question: Which model should I use?
    url: /battery-modelling/
    description: Change the discharge rate and compare the SPM, SPMe and DFN.
  - question: How does the DFN work?
    url: /battery-modelling/dfn/
    description: Track lithium across the cell and inside electrode particles.
  - question: Which parameters fit my cell?
    url: /battery-modelling/parameter-sets/
    description: Match electrode materials and geometry to a published parameter set.
---

## Installation instructions

Install PyBaMM with plotting and citation support in your Python environment.

```bash
pip install "pybamm[plot,cite]"
```

For other installation options, including Conda and uv, see the [installation guide]({{% param "docs.install" %}}).

Copy the [first simulation](#your-first-simulation) into a Python script or notebook and run it. On first import, PyBaMM may ask about [optional telemetry](/telemetry/).

Move the time slider in the plot. As the voltage falls, watch lithium leave the negative electrode and enter the positive one. To see how the model affects the result, [compare three models]({{% param "docs.compare" %}}).

## Get help

The [PyBaMM documentation]({{% param "docs.home" %}}) includes the user guide and API reference. Ask a question on [GitHub Discussions](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a), [report a bug](https://github.com/pybamm-team/PyBaMM/issues) or [contact the community](/community/).
