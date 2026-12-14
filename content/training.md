---
title: Training
summary: "Notebooks, slides and recordings from PyBaMM workshops and conferences, for users and developers"
---

For a first introduction, start with the [getting started tutorials](/learn/). This page collects training material from past events: notebooks, slides and recordings from PyBaMM workshops and conferences, for users and developers alike.

Older material was written for the PyBaMM version current at the time, so some code may need updating. If you are unsure, see [Coming back to PyBaMM?](/upgrade/).

## PyBaMM Conference 2026

The training material from the [PyBaMM Conference 2026](/conference/) (Ann Arbor, October 2026) is in the [pybamm-con-2026 repository](https://github.com/pybamm-team/pybamm-con-2026), tested with PyBaMM 26.10.1.0.

Day 1, "PyBaMM basics and practical simulations", covers:

- getting started
- power vs energy
- simulating long experiments
- reference performance test (RPT) experiments
- custom experiments

Day 2, "The model zoo, custom models and performance", covers:

- using the model zoo
- writing a custom zoo model (a thermal DFN)
- input parameters
- the IDAKLU solver (time stepping, tolerances, output variables, parallel solves, sensitivities)

Slides are in the repository.

## PyBaMM Conference 2025

The advanced-stream notebooks from the 2025 conference are in the [pybamm-con-2025 repository](https://github.com/pybamm-team/pybamm-con-2025).

Session 1 covers long experiments, RPT experiments, custom experiments, solvers, interpolation points, solver tolerances and callbacks. Session 2 covers power vs energy, input parameters, geometric input parameters, output variables, sensitivities and data fitting.

## PyBaMM developer course

The [PyBaMM developer course](https://train.rse.ox.ac.uk/material/HPCu/libraries/pybamm-developer) is a self-paced course from the Oxford Research Software Engineering group, and was used in the 2025 conference training.

## Earlier workshops

The [workshop-notebooks repository](https://github.com/pybamm-team/workshop-notebooks) has notebooks from the March 2020 user workshop, the June 2020 Faraday Institution tech series and the September 2021 workshop.

### 2021 training workshop recordings

{{< youtube loading="lazy" id="FA7s-Zx6O2I"
    class="workshop"
    title="Getting Started"
    venue="PyBaMM Training Workshop 2021"
    author="Robert Timms" levelOffset=4 >}}

This video explains what PyBaMM is and takes you through the basics of setting
up and running simulations.

{{< youtube loading="lazy" id="szU6H7QV_cQ"
    class="workshop"
    title="Plug & Play Physics"
    venue="PyBaMM Training Workshop 2021"
    author="Robert Timms, Ferran Brosa Planella" levelOffset=4 >}}

This video shows how submodels enable "plug and play" physics PyBaMM, and
showcases submodels for lithium plating and multi-particle models (particle
size distributions).

{{< youtube loading="lazy" id="oUhOL8ebOFw"
    class="workshop"
    title="Parameterisation"
    venue="PyBaMM Training Workshop 2021"
    author="Robert Timms" levelOffset=4 >}}

This video shows different features related to parameterisation, including how
to add new parameter sets, optimise the parameter values and calculate the
sensitivity of the solutions with respect to certain parameters.

{{< youtube loading="lazy" id="2SrfbpVnXwI"
    class="tutorial"
    title="Experiments"
    venue="PyBaMM Training Workshop 2021"
    author="Valentin Sulzer" levelOffset=4 >}}

This video shows how to simulate experiments in PyBaMM and interact with
their solutions.

{{< youtube loading="lazy" id="WkkbrgP7Sss"
    class="tutorial"
    title="Advanced Examples"
    venue="PyBaMM Training Workshop 2021"
    author="Tom Tranter, Priyanshu Agarwal, Saransh Chopra" levelOffset=4 >}}

This video showcases some advanced examples using PyBaMM.

### 2020 Faraday Institution Conference

{{< youtube loading="lazy" id="1YlFr930Cv8"
    class="talk"
    title="Open-source battery modelling"
    venue="Early Career Researcher Day, Faraday Institution Conference, 2020"
    author="Robert Timms" levelOffset=4 >}}

This video gives an overview of PyBaMM, and showcases some of the research it
has enabled.
