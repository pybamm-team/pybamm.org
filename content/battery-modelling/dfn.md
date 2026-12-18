---
title: What is the Doyle–Fuller–Newman (DFN) model?
seoTitle: Doyle–Fuller–Newman (DFN or P2D) battery model in Python | PyBaMM
summary: See how the DFN model predicts voltage and lithium concentrations across a battery. Run it in PyBaMM and compare its results and solve time with the SPM and SPMe.
date: 2026-12-17
next:
  url: /battery-modelling/parameter-sets/
  title: Choose a parameter set
  description: Adapt your DFN simulation to a cell with different materials or dimensions.
about:
  - Doyle–Fuller–Newman model (DFN)
  - Pseudo-two-dimensional battery model (P2D)
citations:
  - https://doi.org/10.1149/1.2221597
  - https://doi.org/10.1088/2516-1083/ac7d31
---

The **Doyle–Fuller–Newman (DFN) model** predicts a battery's voltage by tracking how lithium moves and reacts at different depths in each electrode. It can tell you where the electrolyte runs short of salt, even when the cell still holds plenty of lithium.

{{< guide-actions jump="#run-the-dfn-in-python" label="Run the DFN in Python" notebook="compare" tutorial="Compare models" >}}

## What does the DFN track?

Imagine discharging a cell with a thick positive electrode. Lithium ions enter the electrode from the separator. Some react with particles close to the separator, while others travel further through the pores before reacting. The current you measure at the terminals comes from all those reactions together.

The DFN uses **porous electrode theory** to describe this process. It averages over many pores and particles in each small region of the electrode and solves for three linked quantities.

- **Concentrations** show how much lithium each particle holds and how much salt remains in the surrounding electrolyte.
- **Electric potentials** in the solid and electrolyte determine the local driving force for the reaction. The difference in potential between the two current collectors gives the terminal voltage.
- **Reaction current** tells you how rapidly lithium enters or leaves the particles. PyBaMM's standard DFN uses Butler–Volmer kinetics to relate this current to the local concentrations and potentials.

## Why is it called pseudo-two-dimensional?

One coordinate runs through the cell, from the negative current collector across the separator to the positive current collector. At each electrode position a second coordinate runs from the centre of a representative spherical particle to its surface.

These coordinates describe two different length scales. This is why the DFN is also called the **pseudo-two-dimensional (P2D) model**. In the [single particle model (SPM)](/battery-modelling/#single-particle-model-spm), one particle represents an entire electrode. In the DFN, a particle near the separator can fill faster than one near the current collector.

## When is the extra computation useful?

Use the DFN if your question depends on where the reaction happens. For example, making an electrode thicker adds active material, but it also lengthens the path through the electrolyte. At a high discharge current, the cell can reach its cut-off voltage before it uses that extra material.

In the [battery modelling guide](/battery-modelling/#comparing-electrochemical-battery-models), the DFN and SPM predict nearly the same run time at 1C. At 3C, the DFN predicts **2.30 Ah** before the 2.5 V cut-off, against **4.52 Ah** for the SPM. The DFN predicts local electrolyte depletion in the positive electrode. The SPM assumes the electrolyte stays uniform.

{{< svg-figure name="model-comparison-3c" >}}Simulated 15 A discharge of an LG M50 at 25 °C. The [Chen2020 parameters](/battery-modelling/parameter-sets/) describe a graphite–SiOx negative electrode and an NMC811 positive electrode. The SPMe curve stops just before the predicted salt concentration goes negative.{{< /svg-figure >}}

Treat the 3C result as an extrapolation. The [published discharge tests](https://zenodo.org/records/4032561) only go up to 1.5C. Near depletion the DFN's calculated salt concentration dips slightly below zero. This small numerical error shrinks with tighter solver tolerances.

## Run the DFN in Python

[Install PyBaMM](/learn/#installation-instructions) and try a 2C discharge. At this rate you can see the salt concentration fall while it remains positive throughout the cell.

```python
import pybamm

sim = pybamm.Simulation(
    pybamm.lithium_ion.DFN(),
    parameter_values=pybamm.ParameterValues("Chen2020"),
    C_rate=2,
    solver=pybamm.IDAKLUSolver(),
)
sol = sim.solve([0, 2160])
charge = sol["Discharge capacity [A.h]"].entries[-1]
salt = sol["Positive electrolyte concentration [mol.m-3]"].entries
print(f"Charge delivered: {charge:.2f} Ah")
print(f"Lowest salt concentration: {salt.min():.0f} mol/m³")
```

The cell delivers **4.73 Ah**. The lowest salt concentration in the positive electrode is **58 mol/m³**, down from an initial 1,000 mol/m³. With plotting support installed, run `sim.plot(["Electrolyte concentration [mol.m-3]"])` and move the time slider to see where the drop occurs.

## How long does a DFN simulation take?

On an Apple M4 Pro, a 1C discharge took about **7 ms** with the DFN, **2 ms** with the SPMe and **0.7 ms** with the SPM. We measured the median wall time for 11 calls to `Simulation.solve` after one untimed solve, using PyBaMM 26.12.0.0, IDAKLU, the default mesh and Chen2020 parameters.

The first call also builds and discretises the model. If you plan to run many simulations, [time the different stages]({{% param "docs.timing" %}}) on your own hardware. The script below repeats the timing test after drawing the charts.

{{< chart-source >}}

## What are the limits of the standard DFN?

A standard isothermal DFN holds temperature fixed and treats each layer as uniform across its face. It cannot tell you whether one tab gets hotter than another. Its spherical particles also average over the shapes and sizes in a real electrode.

Choose extensions to match the experiment. A [thermal model]({{% param "docs.thermal" %}}) lets temperature change during discharge. For repeated cycling, you can [couple ageing mechanisms]({{% param "docs.degradation" %}}) such as solid electrolyte interphase (SEI) growth, lithium plating and particle cracking. Each extension needs appropriate [cell parameters](/battery-modelling/parameter-sets/) and [validation against measurements](/battery-modelling/#how-do-you-validate-a-battery-model).

## Equations and references

- [Doyle, Fuller and Newman (1993)](https://doi.org/10.1149/1.2221597) developed the model for a lithium polymer cell. Marc Doyle and John Newman's [Dualfoil code](https://github.com/scott858/dualfoil/blob/master/dualfoil.f) implements the approach for cells with two insertion electrodes.
- [Brosa Planella and colleagues (2022)](https://doi.org/10.1088/2516-1083/ac7d31) explain how simplifying the DFN leads to the SPMe and SPM.
- See the [DFN equations and boundary conditions]({{% param "docs.dfn" %}}) or [compare PyBaMM and COMSOL discharge curves]({{% param "docs.comsol" %}}).
