---
releaseTag: v0.7.0
releaseRepository: pybamm-team/pybammsolvers
title: "pybammsolvers 0.7.0: Faster access to simulation outputs"
date: 2026-03-30
summary: "pybammsolvers 0.7.0 reduces the work needed to extract individual variables from a solution with Hermite interpolation."
shortcutDepth: 1
---

Once a simulation has finished, how much of the solution do you need to read to plot a single output?

## Extracting a voltage trace
_Contributed by [Marc Berliner](https://github.com/MarcBerliner) in [#94](https://github.com/pybamm-team/pybammsolvers/pull/94)_

For each output, pybammsolvers now interpolates only the model states that contribute to it. The difference is most noticeable when you request a variable such as voltage at many times from a large model such as the DFN.

Thank you to all the [contributors](/teams/) who made this release possible. See the [release notes](https://github.com/pybamm-team/pybammsolvers/releases/tag/{{% param "releaseTag" %}}) for the full list of changes.
