---
title: Get started with PyBaMM
summary: How to get started with PyBaMM
---

{{< admonition hint >}}
For the official PyBaMM documentation, please visit https://docs.pybamm.org/en/latest/
{{< /admonition >}}

## Installation instructions

PyBaMM is available on the `pip` and `conda` package managers for Windows, macOS, and Linux; and the
library (with its required dependencies) can be installed with

```bash
pip install pybamm
```

or

```bash
conda install -c conda-forge pybamm-base
```

If you use `uv` to manage your project, you can add PyBaMM with

```bash
uv add pybamm
```

More detailed instructions for installing PyBaMM on different platforms and for installing from source can be found in the [installation instructions](https://docs.pybamm.org/en/latest/source/user_guide/installation/index.html) in the documentation.

## Your first simulation

To use the interactive plot, install the plotting dependencies with
`pip install "pybamm[plot]"`. Run this Python example for a one-hour discharge
with the Doyle–Fuller–Newman (DFN) model.

```python
import pybamm

model = pybamm.lithium_ion.DFN()
sim = pybamm.Simulation(model)
sim.solve([0, 3600])
sim.plot()
```

{{< figure src="/images/home/quickstart.png" alt="A DFN simulation showing particle concentrations, electrolyte concentrations, potentials, current and voltage halfway through a discharge" width=900 >}}

## Cell discharge

The [homepage experiment](/#home-title) uses the single particle model (SPM)
with Chen2020 parameters. It represents each electrode by one spherical
particle. During discharge, lithium leaves the negative particle and enters
the positive one. During rest, diffusion reduces the differences between the
inner and surface concentrations.

Press **Play** just before the ten-minute mark to see the voltage recover
when the current stops. Scrub the voltage curve to compare times, or draw
a new load profile. The **4× radial contrast** control magnifies differences
in dot area for visibility. The percentages always report the simulated
fraction of occupied lithium sites.

For the same experiment in Python, select **Model & Python**. The SPM omits
electrolyte gradients. To explore their influence on voltage, compare the
SPM with the single particle model with electrolyte (SPMe) in Tutorial 2.

## Example notebooks

If you would like to get started with PyBaMM, you may go through the [Getting Started notebooks](https://docs.pybamm.org/en/stable/source/examples/index.html) which introduce its basic features. You can launch the notebooks on Google Colab to run them on the cloud without having to install PyBaMM on your computer.

- [Tutorial 1: How to run a model](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-1-how-to-run-a-model.ipynb)
- [Tutorial 2: Compare models](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-2-compare-models.ipynb)
- [Tutorial 3: Basic plotting](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-3-basic-plotting.ipynb)
- [Tutorial 4: Setting parameter values](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-4-setting-parameter-values.ipynb)
- [Tutorial 5: Run experiments](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-5-run-experiments.ipynb)
- [Tutorial 6: Managing simulation outputs](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-6-managing-simulation-outputs.ipynb)
- [Tutorial 7: Model options](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-7-model-options.ipynb)
- [Tutorial 8: Solver options](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-8-solver-options.ipynb)
- [Tutorial 9: Changing the mesh](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-9-changing-the-mesh.ipynb)

The [Training](/training/) page includes recordings and notebooks from workshops and conferences.

{{< admonition hint >}}
Used PyBaMM before? [Coming back to PyBaMM?](/upgrade/) explains what has changed and how to update older code.
{{< /admonition >}}

## Get help

Questions about using PyBaMM go to [GitHub Discussions (Q&A)](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a). If you have found a bug, please report it on the [issue tracker](https://github.com/pybamm-team/PyBaMM/issues). For other ways to get in touch, see the [Community](/community/) page.
