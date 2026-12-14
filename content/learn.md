---
title: Get started with PyBaMM
summary: Install PyBaMM, run a lithium-ion discharge in Python and explore battery models with interactive notebooks.
---

Run your first battery simulation in Python, or open the [example notebooks](#example-notebooks) in Google Colab without installing anything.

## Installation instructions

For the simulation below, install PyBaMM with its plotting dependencies on Windows, macOS or Linux.

```bash
pip install "pybamm[plot]"
```

If you use `uv`, run `uv add "pybamm[plot]"`. For the base package with Conda, run `conda install -c conda-forge pybamm-base`; new releases can reach conda-forge later than PyPI. See the [installation guide]({{% param "docs.install" %}}) for platform details and building from source.

## Your first simulation

On first import, PyBaMM may ask about [optional telemetry](/telemetry/). You can decline and continue.

Run this Python example for a one-hour discharge using the Doyle–Fuller–Newman (DFN) model. The [battery modelling guide](/battery-modelling/) explains when to choose this model.

```python
import pybamm

model = pybamm.lithium_ion.DFN()
sim = pybamm.Simulation(model)
sim.solve([0, 3600])
sim.plot()
```

{{< figure src="/images/home/quickstart.png" alt="A DFN simulation showing particle concentrations, electrolyte concentrations, potentials, current and voltage halfway through a discharge" width=900 >}}

Using these results in a paper? See [how to cite PyBaMM and the models you used](/publications/).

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

## PyBaMM documentation

The [stable documentation]({{% param "docs.home" %}}) includes the user guide and API reference. These examples show how to adapt your first simulation.

<div data-pagefind-weight="6">

- [Parameter sets](https://docs.pybamm.org/en/stable/source/api/parameters/parameter_sets.html) — choose the properties of your cell.
- [Cycling experiments](https://docs.pybamm.org/en/stable/source/examples/notebooks/getting_started/tutorial-5-run-experiments.html) — combine charge, discharge and rest steps into repeatable experiments.
- [Thermal models](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/thermal-models.html) — calculate how cell temperature changes.
- [Solver options](https://docs.pybamm.org/en/stable/source/examples/notebooks/getting_started/tutorial-8-solver-options.html) — select a solver and set tolerances.
- [Data fitting](https://docs.pybamm.org/en/stable/source/examples/notebooks/parameterization/sensitivities_and_data_fitting.html) — estimate parameters from measurements.

</div>

## Example notebooks

Open a tutorial in Google Colab or browse the [full notebook collection]({{% param "docs.examples" %}}).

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

Returning to PyBaMM? The [upgrade guide](/upgrade/) explains how to update older code.

## Get help

Questions about using PyBaMM go to [GitHub Discussions (Q&A)](https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a). If you have found a bug, please report it on the [issue tracker](https://github.com/pybamm-team/PyBaMM/issues). For other ways to get in touch, see the [Community](/community/) page.
