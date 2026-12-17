---
title: What is battery modelling?
seoTitle: "Battery modelling and simulation in Python | PyBaMM"
summary: Compare the SPM, SPMe, DFN and equivalent circuit models. Simulate a lithium-ion discharge in Python and check the predicted run time against measurements.
feed: true
next:
  url: /battery-modelling/dfn/
  title: Explore the DFN model
  description: Find where the electrolyte runs short of salt during a high-current discharge.
outputs: [HTML]
date: 2026-12-13
lastmod: 2026-12-17
about:
  - Single particle model (SPM)
  - Single particle model with electrolyte (SPMe)
  - Doyle–Fuller–Newman model (DFN)
  - Equivalent circuit model (ECM)
citations:
  - https://doi.org/10.1149/1945-7111/ab9050
  - https://doi.org/10.1149/2.0341915jes
isBasedOn: https://zenodo.org/records/4032561
faq:
  - question: Is the SPM accurate enough for run-time estimates?
    answer: >-
      For the LG M50 at 1C, the SPM predicted 59.5 minutes to the 2.5 V cut-off.
      The [measured run time](#how-do-you-validate-a-battery-model) was 59.2 minutes.
      Check the error again if you change the current or cut-off voltage.
  - question: When does the SPMe stop working?
    answer: >-
      In the [Chen2020 comparison](#comparing-electrochemical-battery-models), the SPMe tracked the DFN
      closely at 2C but predicted a negative salt concentration within a minute at 3C.
      The limit depends on the cell and operating conditions.
  - question: How does an equivalent circuit differ from an electrochemical model?
    answer: >-
      An [equivalent circuit](#equivalent-circuit-model-ecm) uses fitted resistances and capacitances
      to reproduce the voltage response. An electrochemical model describes the reactions and transport
      that produce that response, so you can study changes such as a thicker electrode.
  - question: Can I use PyBaMM for sodium-ion or lead-acid cells?
    answer: >-
      Yes. Try the [sodium-ion DFN]({{% param "docs.sodium_ion" %}})
      or [compare lead-acid models]({{% param "docs.lead_acid" %}}).
      Each chemistry needs its own model and [parameter set](/battery-modelling/parameter-sets/).
shortcutDepth: 1
subtitle: Battery modelling uses equations to describe how a battery charges, discharges and ages. A simulation solves those equations to predict how the voltage or temperature will change under a particular load.
dischargeExample: Suppose a device draws 5 A from a 5 ampere-hour (Ah) lithium-ion cell. It switches off when the voltage falls to 2.5 V. If you double the current, will the device run for exactly half as long?
---

## Discharge rate and usable capacity

At 5 A the simulated cell powers the device for **59.5 minutes**. At 10 A it lasts **28.9 minutes**, about 50 seconds short of half the original run time.

Both simulations use the [Chen2020 parameter set](/battery-modelling/parameter-sets/) for an [LG M50 cell](https://doi.org/10.1149/1945-7111/ab9050). We start at the same state of charge, hold the temperature at 25 °C and change only the current. The model calculates the voltage across the cell terminals until it reaches the device's cut-off.

The **C-rate** expresses current relative to the cell's nominal capacity. For this 5 Ah cell, 1C means 5 A and 2C means 10 A. Multiplying the current by the run time in hours gives the **usable capacity** at that rate. At 2C the cell delivers 4.82 Ah before reaching the cut-off, about 2.7% less than at 1C.

The two particles in the simulation help explain why. During discharge, lithium ions travel from the negative electrode to the positive electrode through the electrolyte. Electrons flow through the device. Once lithium enters a particle in the positive electrode, it takes time to diffuse towards the centre.

Follow the 2C curve to the 2.5 V cut-off. Lithium now occupies **97%** of the available sites at the surface of the positive particle but only **63%** further in. The voltage depends on the concentration at the surface. At higher currents, lithium builds up there faster, and the reactions themselves require a larger voltage drop. Both effects bring the cell to the cut-off sooner.

Some of that charge is still available at a lower current. You can see the voltage recover when the current stops in the [discharge and rest experiment](/#home-title). To study permanent capacity loss over many cycles, you need a [battery degradation model]({{% param "docs.degradation" %}}).

## <span id="choosing-a-lithium-ion-battery-model"></span>Which battery model should I use? {#which-battery-model-should-i-use}

Start with the single particle model (SPM) for run time at modest currents, or a fitted circuit for short voltage pulses. Use the SPMe when electrolyte transport affects voltage and the DFN when you need to know where reactions occur.

| What do you need to predict? | Model | What it captures | Main limitation |
| :--- | :--- | :--- | :--- |
| Voltage when a motor starts | [ECM](#equivalent-circuit-model-ecm) | Voltage drop and recovery | Needs pulse data for the operating range |
| Run time under a steady load | [SPM](#single-particle-model-spm) | Diffusion inside particles | Misses electrolyte gradients |
| Voltage loss as current rises | [SPMe](#single-particle-model-with-electrolyte-spme) | Salt transport across the cell | Can fail near electrolyte depletion |
| Effect of changing electrode thickness | [DFN](/battery-modelling/dfn/) | Local reaction rates through each electrode | Takes longer to solve than the SPMe |

{{< battery-model "ecm" >}}
### Equivalent circuit model (ECM)

In a [Thévenin circuit]({{% param "docs.thevenin" %}}), a resistor accounts for the immediate drop from the open-circuit voltage (OCV). A resistor and capacitor in parallel capture the slower recovery. Fitted to pulse tests, this model is fast enough to help a battery management system (BMS) estimate state of charge (SOC).
{{< /battery-model >}}

**Electrochemical battery models** describe reactions and transport inside a cell. These physics-based models use parameters such as electrode thickness and particle radius. In the diagrams below, the shaded separator lies between the negative electrode (blue) and the positive electrode (orange).

{{< battery-model "spm" >}}
### Single particle model (SPM)

The SPM represents each electrode with one spherical particle, as in the opening simulation. It tracks how lithium concentration varies with distance from the centre. Use it for quick simulations at modest currents, when the electrolyte concentration stays nearly uniform.
{{< /battery-model >}}

{{< battery-model "spme" >}}
### Single particle model with electrolyte (SPMe)

At higher currents, ions can leave one region of the electrolyte faster than transport can replenish them. The SPMe keeps the two particles and adds a [model of electrolyte transport](https://arxiv.org/abs/1905.12553). The dotted line shows how the salt concentration varies across the cell during discharge.
{{< /battery-model >}}

{{< battery-model "dfn" >}}
### Doyle–Fuller–Newman model (DFN)

Reactions can proceed faster near the separator than deeper in the electrode. The [DFN](/battery-modelling/dfn/) tracks how lithium varies both through the electrode and within each particle. These two coordinates give it the name **pseudo-two-dimensional (P2D) model**. The extra computation lets you see where reactions concentrate.
{{< /battery-model >}}

A **data-driven battery model** learns relationships directly from measurements. For example, a model trained on charging curves and capacity tests can estimate state of health (SOH) from a new charging curve. Check how well the training data cover the cells and temperatures you plan to study.

## Comparing electrochemical battery models

How much does electrolyte transport affect the predicted voltage? Select a discharge rate to compare the SPM, SPMe and DFN under the same conditions. All three simulations use the same cell parameters, starting state of charge and temperature.

{{< svg-figure name="model-comparison" options="1C,2C,3C" selected="2C" label="Discharge rate" >}}Simulated discharge curves for the same lithium-ion cell. Where the SPMe and DFN agree, the blue line overlaps the grey one. At 3C we stop drawing the SPMe curve just before the predicted salt concentration goes negative.{{< /svg-figure >}}

At **1C**, all three models predict nearly the same usable capacity, even though the SPM predicts a voltage about 60 mV higher than the DFN for much of the discharge. If you only need the run time, the SPM may be enough.

At **2C**, the voltage gap grows to about 150 mV. Accounting for transport through the electrolyte brings the SPMe much closer to the DFN. The table gives the charge delivered up to the 2.5 V cut-off.

| C-rate | SPM | SPMe | DFN |
| :--- | ---: | ---: | ---: |
| 1C | 4.96 Ah | 4.94 Ah | 4.94 Ah |
| 2C | 4.82 Ah | 4.76 Ah | 4.73 Ah |
| 3C | 4.52 Ah | — | 2.30 Ah |

At **3C**, the DFN predicts that the salt concentration falls almost to zero in part of the positive electrode. The SPM misses this effect entirely. The SPMe predicts a negative concentration within a minute, so its capacity estimate is unusable. The rate at which these approximations break down depends on the cell and the operating conditions.

## Battery simulation in Python

PyBaMM is open-source battery modelling software for Python. It includes equivalent circuit and electrochemical models. [Install PyBaMM with plotting support](/learn/#installation-instructions) or open the [model comparison notebook]({{% param "docs.compare" %}}).

This example plots the voltage against time for each model at 2C. To see why the curves differ, replace `"Voltage [V]"` with `"Electrolyte concentration [mol.m-3]"` and move the time slider in the plot.

```python
import pybamm

params = pybamm.ParameterValues("Chen2020")
models = {
    "SPM": pybamm.lithium_ion.SPM(),
    "SPMe": pybamm.lithium_ion.SPMe(),
    "DFN": pybamm.lithium_ion.DFN(),
}

sims = []
for model in models.values():
    sim = pybamm.Simulation(
        model,
        parameter_values=params,
        C_rate=2,
    )
    sim.solve([0, 3600])
    sims.append(sim)

pybamm.dynamic_plot(
    sims,
    ["Voltage [V]"],
    labels=list(models),
)
```

To reproduce the opening experiment, keep the SPM and vary the current. PyBaMM stops each simulation when the cell reaches 2.5 V.

```python
import pybamm

params = pybamm.ParameterValues("Chen2020")
for rate in (1, 2):
    sim = pybamm.Simulation(
        pybamm.lithium_ion.SPM(),
        parameter_values=params,
        C_rate=rate,
    )
    sol = sim.solve([0, 4000])
    minutes = sol.t[-1] / 60
    charge = sol["Discharge capacity [A.h]"].entries[-1]
    print(f"{rate}C   {minutes:.1f} min   {charge:.2f} Ah")
```

{{< chart-source >}}

## <span id="checking-predictions-against-measurements"></span>How do you validate a battery model? {#how-do-you-validate-a-battery-model}

Reproduce a measured test that you kept separate from parameter fitting, then compare the prediction with the measurement for the quantity you care about.

In the [LG M50 dataset from Chen and colleagues](https://zenodo.org/records/4032561), the 1C discharge of cell 02 (step 17) delivered **4.93 Ah in 59.2 minutes** before reaching 2.5 V. The SPM's prediction was within 20 seconds.

The same test shows why run time alone can be misleading. The cell's surface temperature rose from 26.8 °C to 43.6 °C, while our simulation held the cell at 25 °C. To investigate how that heating affects the voltage, couple the electrochemical model to a [thermal model]({{% param "docs.thermal" %}}).

The published tests cover C/10, C/2, 1C and 1.5C. The 2C and 3C results above are extrapolations. For your own cell, follow these steps.

1. Match the [parameter set]({{% param "docs.parameter_sets" %}}) to the cell's electrode materials and geometry. Two cells rated at 5 Ah can have quite different voltage curves.
2. Reproduce the initial state of charge, temperature, [current profile and voltage limits]({{% param "docs.cycling" %}}) of the test.
3. Plot measured and simulated voltage against time. Compare the initial voltage drop, the shape of the discharge curve and the time to cut-off separately.
4. If you adjust parameters to fit the 1C trace, keep the 1.5C trace for a separate test. Check whether the model still predicts the run time to the accuracy your device needs.

You can also check the implementation by [comparing PyBaMM and COMSOL discharge curves]({{% param "docs.comsol" %}}). Agreement between two solvers still leaves the question of how well the model describes a real cell.

## Quick answers

{{< faq >}}
