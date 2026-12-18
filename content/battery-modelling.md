---
title: What is battery modelling?
seoTitle: "Battery modelling and simulation in Python | PyBaMM"
summary: Learn how battery models predict voltage and usable capacity. Compare equivalent circuit and electrochemical models for a lithium-ion cell with PyBaMM.
feed: true
date: 2026-12-13
lastmod: 2026-12-13
shortcutDepth: 1
subtitle: Battery modelling uses equations to describe how a battery charges, discharges and ages. A simulation solves those equations to predict how the voltage or temperature will change under a particular load.
dischargeExample: Suppose a device draws 5 A from a 5 ampere-hour (Ah) lithium-ion cell. It switches off when the voltage falls to 2.5 V. If you double the current, will the device run for exactly half as long?
---

## Discharge rate and usable capacity

At 5 A the simulated cell powers the device for **59.5 minutes**. At 10 A it lasts **28.9 minutes**, about 50 seconds short of half the original run time.

Both simulations use the [Chen2020 parameters for an LG M50 cell](https://doi.org/10.1149/1945-7111/ab9050). We start at the same state of charge, hold the temperature at 25 °C and change only the current. The model calculates the voltage across the cell terminals until it reaches the device's cut-off.

The **C-rate** expresses current relative to the cell's nominal capacity. For this 5 Ah cell, 1C means 5 A and 2C means 10 A. Multiplying the current by the run time in hours gives the **usable capacity** at that rate. At 2C the cell delivers 4.82 Ah before reaching the cut-off, about 2.7% less than at 1C.

The two particles in the simulation help explain why. During discharge, lithium ions travel from the negative electrode to the positive electrode through the electrolyte. Electrons flow through the device. Once lithium enters a particle in the positive electrode, it takes time to diffuse towards the centre.

Follow the 2C curve to the 2.5 V cut-off. Lithium now occupies **97%** of the available sites at the surface of the positive particle but only **63%** further in. The voltage depends on the concentration at the surface. At higher currents, lithium builds up there faster, and the reactions themselves require a larger voltage drop. Both effects bring the cell to the cut-off sooner.

Some of that charge is still available at a lower current. You can see the voltage recover when the current stops in the [discharge and rest experiment](/#home-title). To study permanent capacity loss over many cycles, you need a [battery degradation model](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/coupled-degradation.html).

## Choosing a lithium-ion battery model

If you need to predict the voltage when a motor starts, a simple circuit may be enough. If you want to know how changing the electrode thickness would affect that voltage, you need a model that includes the geometry of the cell.

{{< battery-model "ecm" >}}
### Equivalent circuit model (ECM)

In a [Thévenin circuit](https://docs.pybamm.org/en/stable/source/api/models/equivalent_circuit/thevenin.html), a resistor accounts for the immediate drop from the open-circuit voltage (OCV). A resistor and capacitor in parallel capture the slower recovery. Fitted to pulse tests, this model is fast enough to help a battery management system (BMS) estimate state of charge (SOC).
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

Reactions can proceed faster near the separator than deeper in the electrode. The DFN tracks how lithium varies both through the electrode and within each particle. These two coordinates give it the name **pseudo-two-dimensional (P2D) model**. The extra computation lets you see where reactions concentrate.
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

At **3C**, the DFN predicts that the salt concentration falls almost to zero in part of the positive electrode. The SPM misses this effect entirely. The SPMe predicts a negative concentration after about a minute, so its capacity estimate is unusable. The rate at which these approximations break down depends on the cell and the operating conditions.

## Battery simulation in Python

PyBaMM is open-source battery modelling software for Python. It includes equivalent circuit and electrochemical models. [Install PyBaMM with plotting support](/learn/#installation-instructions) or open the [model comparison notebook in Colab](https://colab.research.google.com/github/pybamm-team/PyBaMM/blob/main/docs/source/examples/notebooks/getting_started/tutorial-2-compare-models.ipynb).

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

## Checking predictions against measurements

How well did the SPM predict the run time? In the [LG M50 dataset from Chen and colleagues](https://zenodo.org/records/4032561), the 1C discharge of cell 02 (step 17) delivered **4.93 Ah in 59.2 minutes** before reaching 2.5 V. The SPM's prediction was within 20 seconds.

The same test shows why run time alone can be misleading. The cell's surface temperature rose from 26.8 °C to 43.6 °C, while our simulation held the cell at 25 °C. To investigate how that heating affects the voltage, couple the electrochemical model to a [thermal model](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/thermal-models.html).

The published tests cover C/10, C/2, 1C and 1.5C. The 2C and 3C results above are extrapolations. To validate a battery model for your own application, start with a test that you can reproduce.

1. Match the [parameter set](https://docs.pybamm.org/en/stable/source/api/parameters/parameter_sets.html) to the cell's electrode materials and geometry. Two cells rated at 5 Ah can have quite different voltage curves.
2. Reproduce the initial state of charge, temperature, [current profile and voltage limits](https://docs.pybamm.org/en/stable/source/examples/notebooks/getting_started/tutorial-5-run-experiments.html) of the test.
3. Plot measured and simulated voltage against time. Compare the initial voltage drop, the shape of the discharge curve and the time to cut-off separately.
4. If you adjust parameters to fit the 1C trace, keep the 1.5C trace for a separate test. Check whether the model still predicts the run time to the accuracy your device needs.

For the equations behind the simulations, see the [battery model references](https://docs.pybamm.org/en/stable/source/user_guide/fundamentals/battery_models.html). You can also [compare lead-acid battery models](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/lead-acid.html) or [run a sodium-ion cell simulation](https://docs.pybamm.org/en/stable/source/examples/notebooks/models/sodium-ion.html).
