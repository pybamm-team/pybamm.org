---
title: Workshops and training
layout: training
seoTitle: PyBaMM training workshops, notebooks and recordings
summary: Work through PyBaMM conference notebooks, watch training videos or take the self-paced developer course.
archive: https://github.com/pybamm-team/workshop-notebooks
workshops:
  - year: 2026
    location: Ann Arbor, Michigan
    date: 15–16 October 2026
    conference: /conference/#2026--ann-arbor-michigan
    setup: PyBaMM 26.10.1.0 and PyBaMM model zoo 0.1.1
    repository: https://github.com/pybamm-team/pybamm-con-2026
    sessions:
      - label: Day 1 · 90 min
        title: Practical simulations
        description: Run a first simulation and compare power and energy. Build a long cycling experiment with reference performance tests and custom stopping conditions.
        path: day_1
        slides: day_1_slides.pdf
      - label: Day 2 · 90 min
        title: Custom models and performance
        description: Build a thermal DFN model for the model zoo, or speed up simulations with input parameters, solver tolerances and parallel solves in IDAKLU.
        path: day_2
        slides: day_2_slides.pdf
  - year: 2025
    location: Imperial College London
    date: 7 February 2025
    conference: /conference/#2025--london-uk
    setup: PyBaMM 25.1.1
    repository: https://github.com/pybamm-team/pybamm-con-2025
    sessions:
      - label: Session 1 · Advanced
        title: Experiments and solvers
        description: Set up long cycling experiments and reference performance tests. Compare solvers, choose interpolation points, adjust tolerances and use callbacks.
        path: advanced_stream/session_1
      - label: Session 2 · Advanced
        title: Parameters and data fitting
        description: Vary cell geometry and other input parameters, select output variables and use sensitivities to fit a model to data.
        path: advanced_stream/session_2
recordings:
  - id: FA7s-Zx6O2I
    event: 2021 workshop
    anchor: 2021-training-workshop-recordings
    title: Getting started with PyBaMM
    description: Set up and run a battery simulation from scratch.
    diagram: discharge
  - id: szU6H7QV_cQ
    event: 2021 workshop
    title: Plug and play physics
    description: Swap submodels to explore lithium plating and particle size distributions.
    diagram: particles
  - id: oUhOL8ebOFw
    event: 2021 workshop
    title: Parameterisation
    description: Add a parameter set, optimise values and check how sensitive the solution is to each parameter.
    diagram: fit
  - id: 2SrfbpVnXwI
    event: 2021 workshop
    title: Experiments
    description: Define an experiment and explore its solution one step at a time.
    diagram: cycling
  - id: WkkbrgP7Sss
    event: 2021 workshop
    title: Advanced examples
    description: See how the workshop techniques fit together in more complex PyBaMM simulations.
    diagram: mesh
  - id: 1YlFr930Cv8
    event: 2020 Faraday Institution Conference
    anchor: 2020-faraday-institution-conference
    title: Open-source battery modelling
    description: Discover how researchers use PyBaMM to study batteries.
    diagram: cell
---

## PyBaMM developer course

Learn how to contribute to PyBaMM with a self-paced course from Oxford’s Research Software Engineering group. The course ran alongside the advanced workshop in London in 2025.

[Start the developer course ↗](https://train.rse.ox.ac.uk/material/HPCu/libraries/pybamm-developer)

## Earlier workshops

Follow the September 2021 recordings with the original notebooks, or explore the March 2020 user workshop and the June 2020 Faraday Institution tech series.

[Browse the workshop notebooks ↗]({{% param "archive" %}})
