---
title: Training
summary: "Notebooks, slides and recordings from PyBaMM workshops and conferences, for users and developers"
---

For a first introduction, start with the [getting started tutorials](/learn/). This page collects training material from past events: notebooks, slides and recordings from PyBaMM workshops and conferences, for users and developers alike.

Older material was written for the PyBaMM version current at the time, so some code may need updating. If you are unsure, see [Coming back to PyBaMM?](/upgrade/).

## PyBaMM Conference 2026

Both days of the [Ann Arbor conference](/conference/#2026--ann-arbor-michigan) on 15–16 October 2026 began with a 90-minute workshop. The [2026 repository](https://github.com/pybamm-team/pybamm-con-2026) includes setup instructions for PyBaMM 26.10.1.0 and the PyBaMM model zoo 0.1.1.

- [Day 1 — practical simulations](https://github.com/pybamm-team/pybamm-con-2026/tree/main/training/day_1). Run a first simulation, compare power and energy, then build long cycling experiments with reference performance tests and custom stopping conditions. [Day 1 slides (PDF)](https://github.com/pybamm-team/pybamm-con-2026/blob/main/training/day_1/day_1_slides.pdf)
- [Day 2 — custom models and performance](https://github.com/pybamm-team/pybamm-con-2026/tree/main/training/day_2). Build a thermal Doyle–Fuller–Newman model for the model zoo or explore input parameters and the IDAKLU solver. The performance track covers time stepping, tolerances, output variables, parallel solves and sensitivities. [Day 2 slides (PDF)](https://github.com/pybamm-team/pybamm-con-2026/blob/main/training/day_2/day_2_slides.pdf)

## PyBaMM Conference 2025

The [London conference](/conference/#2025--london-uk) concluded with a training day at Imperial College London on 7 February 2025. The [developer course](#pybamm-developer-course) ran alongside an advanced workshop. The [2025 repository](https://github.com/pybamm-team/pybamm-con-2025) includes setup instructions for the advanced notebooks using PyBaMM 25.1.1.

- [Session 1 — experiments and solvers](https://github.com/pybamm-team/pybamm-con-2025/tree/main/training/advanced_stream/session_1). Set up long cycling experiments, reference performance tests and custom experiments. Compare solvers, choose interpolation points, adjust tolerances and use callbacks.
- [Session 2 — parameters and data fitting](https://github.com/pybamm-team/pybamm-con-2025/tree/main/training/advanced_stream/session_2). Compare power and energy, vary input parameters including cell geometry, select output variables and use sensitivities to fit a model to data.

## PyBaMM developer course

The [PyBaMM developer course](https://train.rse.ox.ac.uk/material/HPCu/libraries/pybamm-developer) is a self-paced course from the Oxford Research Software Engineering group, and was used in the 2025 conference training.

## Earlier workshops

The [workshop-notebooks repository](https://github.com/pybamm-team/workshop-notebooks) has notebooks from the March 2020 user workshop, the June 2020 Faraday Institution tech series and the September 2021 workshop.

### 2021 training workshop recordings

{{< youtube loading="lazy" id="FA7s-Zx6O2I"
    class="workshop"
    title="Getting Started" >}}

This video explains what PyBaMM is and takes you through the basics of setting
up and running simulations.

{{< youtube loading="lazy" id="szU6H7QV_cQ"
    class="workshop"
    title="Plug & Play Physics" >}}

This video shows how submodels enable "plug and play" physics PyBaMM, and
showcases submodels for lithium plating and multi-particle models (particle
size distributions).

{{< youtube loading="lazy" id="oUhOL8ebOFw"
    class="workshop"
    title="Parameterisation" >}}

This video shows different features related to parameterisation, including how
to add new parameter sets, optimise the parameter values and calculate the
sensitivity of the solutions with respect to certain parameters.

{{< youtube loading="lazy" id="2SrfbpVnXwI"
    class="tutorial"
    title="Experiments" >}}

This video shows how to simulate experiments in PyBaMM and interact with
their solutions.

{{< youtube loading="lazy" id="WkkbrgP7Sss"
    class="tutorial"
    title="Advanced Examples" >}}

This video showcases some advanced examples using PyBaMM.

### 2020 Faraday Institution Conference

{{< youtube loading="lazy" id="1YlFr930Cv8"
    class="talk"
    title="Open-source battery modelling" >}}

This video gives an overview of PyBaMM, and showcases some of the research it
has enabled.
