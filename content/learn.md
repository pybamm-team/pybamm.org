---
title: Get started with PyBaMM
summary: Install PyBaMM, run a lithium-ion discharge in Python and explore battery models with interactive notebooks.
---

## Install PyBaMM

For a first simulation on Windows, macOS or Linux, install PyBaMM with plotting support in a virtual environment.

```bash
pip install "pybamm[plot]"
```

For a project managed with `uv`, use `uv add "pybamm[plot]"`. With conda, use `conda install -c conda-forge pybamm`. For a minimal installation without plotting, use `pip install pybamm` or `conda install -c conda-forge pybamm-base`.

The [installation guide](https://docs.pybamm.org/en/latest/source/user_guide/installation/index.html) covers virtual environments, optional dependencies and building from source.

## Run a model

This example simulates a lithium-ion cell for up to an hour with the Doyle–Fuller–Newman model. Use the slider in the plot to explore the solution over time. The [battery modelling guide](/battery-modelling/) explains when to choose this model.

```python
import pybamm

model = pybamm.lithium_ion.DFN()
sim = pybamm.Simulation(model)
sim.solve([0, 3600])
sim.plot()
```

{{< figure
  src="/images/home/quickstart.png"
  alt="DFN simulation halfway through discharge, showing lithium concentrations, current, potentials and cell voltage"
  width=900
>}}

## Cell discharge

In the [interactive example](/#demo-title), change the discharge rate to see how long a lithium-ion cell can deliver current before it reaches 2.5 V. The Chen2020 cell has a nominal capacity of 5 Ah. At 1C the current is 5 A, and at 2C it doubles to 10 A.

The blue line shows the terminal voltage under load. The dashed line shows the open-circuit voltage calculated from the average lithium concentration in each electrode. The gap reflects the effects of diffusion and reaction kinetics in the single particle model (SPM). The SPM assumes a uniform electrolyte concentration, so it misses electrolyte losses that can matter at higher currents.

Select **Compare rates** to keep your first discharge in blue and show a second terminal voltage as a dashed line. Choose another rate to change the dashed line. Each curve stops at its own cut-off time. Clear the checkbox to return to the original discharge.

Move the pointer over the plot, tap it or use the arrow keys to inspect voltages. Choose **Code** for the corresponding Python example or **CSV** to download the data. Your browser runs an isothermal PyBaMM 26.12.0.0 model at 25 °C, compiled to WebAssembly. The Python example uses the default solver and may differ slightly in the last digits.

## Example notebooks

Open a tutorial in Google Colab to run it in the cloud, or [download the notebooks](https://github.com/pybamm-team/PyBaMM/tree/main/docs/source/examples/notebooks/getting_started) to run them locally.

- [Tutorial 1: How to run a model](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-1-how-to-run-a-model.ipynb)
- [Tutorial 2: Compare models](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-2-compare-models.ipynb)
- [Tutorial 3: Basic plotting](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-3-basic-plotting.ipynb)
- [Tutorial 4: Setting parameter values](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-4-setting-parameter-values.ipynb)
- [Tutorial 5: Run experiments](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-5-run-experiments.ipynb)
- [Tutorial 6: Managing simulation outputs](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-6-managing-simulation-outputs.ipynb)
- [Tutorial 7: Model options](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-7-model-options.ipynb)
- [Tutorial 8: Solver options](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-8-solver-options.ipynb)
- [Tutorial 9: Changing the mesh](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-9-changing-the-mesh.ipynb)

For more resources, please refer to the [Examples section](https://docs.pybamm.org/en/latest/source/examples/index.html) in the PyBaMM documentation, and to the notebooks and recordings from past workshops and conferences on the [Training](/training/) page.

{{< admonition hint >}}
Used PyBaMM before? [Coming back to PyBaMM?](/upgrade/) explains what has changed and how to update older code.
{{< /admonition >}}

## Get help

Questions about using PyBaMM go to [GitHub Discussions (Q&A)](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a). If you have found a bug, please report it on the [issue tracker](https://github.com/pybamm-team/PyBaMM/issues). For other ways to get in touch, see the [Community](/community/) page.
