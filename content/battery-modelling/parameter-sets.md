---
title: Battery parameter sets
seoTitle: Choosing battery parameter sets in PyBaMM | Chen2020, LFP and other cells
summary: Choose a PyBaMM parameter set by cell chemistry, geometry and experiment. Compare two LG M50 simulations and load a published set in Python.
date: 2026-12-17
next:
  url: /battery-modelling/#how-do-you-validate-a-battery-model
  title: Validate your model
  description: Compare the predicted voltage and run time with an independent discharge test.
about:
  - Battery parameter sets
  - LG M50
  - Chen2020
citations:
  - https://doi.org/10.1149/1945-7111/ab9050
  - https://doi.org/10.1016/j.electacta.2022.140700
---

A battery parameter set supplies the properties a model needs to describe a cell, from electrode thickness to the rate at which lithium diffuses through particles. Start with a set for the same electrode materials and geometry as your cell, then check which properties the authors measured, fitted or borrowed.

{{< guide-actions jump="#load-a-parameter-set-in-python" label="Load parameters in Python" notebook="parameters" tutorial="Set parameter values" >}}

To reproduce the [battery modelling guide](/battery-modelling/), use **Chen2020**. It describes the LG M50, a cylindrical 21700 cell with a nickel manganese cobalt oxide (NMC811) positive electrode and a graphite–silicon oxide (SiOx) negative electrode. For a lithium iron phosphate (LFP) cell, start with **Prada2013**.

## How do I choose a parameter set?

1. **Match the electrodes.** The materials determine the shape of the open-circuit voltage curve. Two 5 Ah cells can give different voltages at the same state of charge.
2. **Check the geometry.** A thicker electrode or a larger particle changes how far ions have to travel. Changing the nominal capacity alone leaves those distances unchanged.
3. **Match the experiment.** A set that reproduces a slow discharge may lack the thermal properties you need to predict heating. Some sets include example ageing parameters. Check their sources before using them to predict lifetime.
4. **Check the model options.** The [DFN](/battery-modelling/dfn/), SPM and SPMe can share many of the same parameters. A composite electrode needs separate properties for each phase. An equivalent circuit needs fitted circuit elements.

## Which sets describe the LG M50?

| Parameter set | When to use it |
| :--- | :--- |
| [`Chen2020`](https://doi.org/10.1149/1945-7111/ab9050) | Compare electrochemical models with the same cell properties. The model treats the negative electrode as one effective material. |
| [`ORegan2022`](https://doi.org/10.1016/j.electacta.2022.140700) | Study the effect of temperature using thermal properties and temperature-dependent transport data. |
| [`OKane2022`](https://doi.org/10.1039/D2CP00417H) | Explore how lithium plating, particle cracking and growth of the solid electrolyte interphase interact. |
| [`Chen2020_composite`](https://doi.org/10.1016/j.jpowsour.2022.231142) | Track the contributions of graphite and silicon separately in a [two-phase negative electrode]({{% param "docs.composite_particle" %}}) based on Chen2020. |

## How much difference can the parameters make?

Run the same DFN at 5 A and 25 °C until the terminal voltage reaches 2.5 V. With Chen2020 the cell delivers **4.94 Ah**. With ORegan2022 it delivers **4.57 Ah**.

{{< svg-figure name="lg-m50-parameters" >}}Two simulations of the LG M50. The solid line uses Chen2020 and the dashed line uses ORegan2022. Each starts from the initial lithium concentrations supplied by that set.{{< /svg-figure >}}

Both sets specify a nominal capacity of 5 Ah. They differ in their starting concentrations as well as their material properties. To isolate the effect of one property, change just that property in a single set and repeat the simulation.

## Load a parameter set in Python

[Install PyBaMM](/learn/#installation-instructions), then run this example to reproduce the two capacities.

```python
import pybamm

for name in ("Chen2020", "ORegan2022"):
    params = pybamm.ParameterValues(name)
    sim = pybamm.Simulation(
        pybamm.lithium_ion.DFN(),
        parameter_values=params,
        C_rate=1,
        solver=pybamm.IDAKLUSolver(),
    )
    sol = sim.solve([0, 4320])
    charge = sol["Discharge capacity [A.h]"].entries[-1]
    print(f"{name}: {charge:.2f} Ah")
```

{{< chart-source >}}

## Other bundled parameter sets

Use these examples to narrow your choice by chemistry, then check the [parameter set reference in the stable docs]({{% param "docs.parameter_sets" %}}) for sources and assumptions.

| Parameter set | Cell or materials | What to check |
| :--- | :--- | :--- |
| [`Prada2013`](https://doi.org/10.1149/2.053304jes) | Graphite and LFP | The graphite open-circuit potential comes from Chen2020. |
| [`Ecker2015`](https://doi.org/10.1149/2.0551509jes) | Kokam SLPB 75106100 pouch, graphite and nickel cobalt oxide | The thermal properties come from another Kokam cell. |
| [`Marquis2019`](https://doi.org/10.1149/2.0341915jes) | Kokam SLPB78205130H, graphite and lithium cobalt oxide (LCO) | A starting point for comparing the SPMe and DFN. |
| [`Ai2020`](https://doi.org/10.1149/2.0122001JES) | Enertech pouch, graphite and LCO | Includes properties for modelling electrode stress. |
| [`Mohtat2020`](https://doi.org/10.1149/1945-7111/aba5d1) | Graphite and NMC532 pouch | Based on a study of cell expansion and voltage. |
| [`NCA_Kim2011`](https://doi.org/10.1149/1.3597614) | Graphite and nickel cobalt aluminium oxide (NCA) pouch | Layer properties reproduce an effective cell heat capacity. |
| [`Ramadass2004`](https://doi.org/10.1149/1.1634273) | Graphite and LCO | Combines data from several cells and studies. |
| [`Chayambuka2022`]({{% param "docs.sodium_ion" %}}) | Sodium-ion cell with a hard carbon negative electrode | Use a sodium-ion model. |
| [`Sulzer2019`]({{% param "docs.lead_acid" %}}) | BBOXX lead-acid cell | Use a lead-acid model. |

### Specialised models and examples

- For [half-cell simulations]({{% param "docs.half_cell" %}}), see `Ecker2015_graphite_halfcell`, `OKane2022_graphite_SiOx_halfcell` and `Xu2019`. Check which electrode acts as the working electrode.
- [`Bonkile2024`](https://doi.org/10.1016/j.jpowsour.2024.234256) combines data for composite electrode ageing studies. `MSMR_Example` illustrates a multi-species multi-reaction model and `ECM_Example` illustrates a Thévenin circuit. Treat these as examples when choosing a real cell.
- The Molicel P45B set `MolicelP45B_AboutEnergy2026` needs `pybamm[bpx]`. Installing additional packages can also register sets, such as `Paten2026_DFN` from the [model zoo](/ecosystem/#maintained-by-the-pybamm-team).

To see what your installed version of PyBaMM includes, list the sets and inspect the source of one you plan to use.

```python
import pybamm

print(sorted(pybamm.parameter_sets))
print(pybamm.parameter_sets.get_docstring("Prada2013"))
```

## What if I have my own cell?

Start with measured dimensions and the materials in your electrodes. If you already have a [Battery Parameter eXchange (BPX) file]({{% param "docs.bpx" %}}), you can load it directly into PyBaMM.

Use [PyBOP](/ecosystem/#related-projects) or the licensed [Ionworks Pipeline](https://packages.docs.ionworks.com/ionworkspipeline/index.html) to fit uncertain parameters to experimental data. Keep a separate discharge trace to [test the resulting model](/battery-modelling/#how-do-you-validate-a-battery-model).
