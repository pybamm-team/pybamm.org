---
title: Physics-based battery modelling in Python
summary: "PyBaMM is an open-source Python package for fast, flexible physics-based battery simulation: DFN, SPM and SPMe models, degradation, thermal effects, cycling experiments, parameter sets and solvers."
---

## Get started in a minute

Install PyBaMM with `pip`, run your first model, and you are away:

```bash
pip install pybamm
```

```python
import pybamm

model = pybamm.lithium_ion.DFN()  # Doyle-Fuller-Newman model
sim = pybamm.Simulation(model)
sim.solve([0, 3600])  # one hour at the default 1C discharge
sim.plot()
```

{{< figure
  src="/images/home/quickstart.png"
  alt="PyBaMM's interactive plot of a DFN simulation, showing particle and electrolyte concentrations, potentials, current and voltage half-way through a one-hour discharge"
  width=900
  caption="The plot from the code above, half-way through the discharge"
>}}

That is all you need for a first simulation. For a longer introduction, see [Get started](/learn/) and the [example notebooks](https://docs.pybamm.org/en/stable/source/examples/index.html).

## What you can model

{{< grid columns="1 2 2 3" >}}

[[item]]
type = 'card'
title = 'Battery models'
body = '''
Doyle-Fuller-Newman (DFN), single particle (SPM), SPM with electrolyte (SPMe), many-particle (MPM) and multi-species multi-reaction (MSMR) models for lithium-ion; lead-acid and sodium-ion models; and a Thevenin equivalent circuit model.
'''

[[item]]
type = 'card'
title = 'Degradation'
body = '''
SEI growth, lithium plating, particle mechanics (cracking) and loss of active material, switched on through model options and combinable with each other.
'''

[[item]]
type = 'card'
title = 'Thermal effects'
body = '''
Lumped, 1D and pouch-cell thermal models, coupled to the electrochemistry.
'''

[[item]]
type = 'card'
title = 'Experiments and drive cycles'
body = '''
Describe cycling protocols in plain English, e.g. `"Discharge at 1C until 3.0 V"`, `"Rest for 1 hour"`, `"Charge at C/2 until 4.2 V"`, `"Hold at 4.2 V until C/50"`, or drive the cell with measured current or power data.
'''

[[item]]
type = 'card'
title = 'Parameter sets'
body = '''
Around 20 published parameter sets, e.g. Chen2020, Marquis2019, OKane2022, Ecker2015, Prada2013 (LFP) and Chayambuka2022 (sodium-ion), plus import from the Battery Parameter eXchange (BPX) format.
'''

[[item]]
type = 'card'
title = 'Fast solvers'
body = '''
The IDAKLU solver (built on SUNDIALS) with sensitivities for parameter estimation, and the CasADi solver; models are symbolic, so you can inspect and modify their equations.
'''

{{< /grid >}}

## Trusted by researchers and industry

PyBaMM is used in academia and industry, and is cited in many papers ([papers citing PyBaMM on Google Scholar](https://scholar.google.com/scholar?scisbd=2&hl=en&as_sdt=2005&sciodt=0,5&cites=3486438601842147343&scipsc=)). It is a NumFOCUS sponsored project, developed with the partners listed on the [About](/about/) page.

{{< center bottom="20px" >}}
{{< buttons/github-star >}}{{< buttons/github-fork >}}
{{< /center >}}

If you use PyBaMM in your work, please [cite it](/publications/).

## Where next

{{< grid columns="1 2 2 3" >}}

[[item]]
type = 'card'
title = 'New to PyBaMM'
body = '''
Install PyBaMM and run your first simulation with the getting started guides.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Get started"
    link="/learn/"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Documentation'
body = '''
The full user guide, API reference and worked examples for every version.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Read the docs"
    link="https://docs.pybamm.org/"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Coming back to PyBaMM?'
body = '''
Find out what has changed since you last used it, and how to update older code.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="What's changed"
    link="/upgrade/"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Training material'
body = '''
Notebooks and recordings from our workshops and conferences, for users and developers.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Training"
    link="/training/"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Ask a question'
body = '''
Get help from the community and the developers on GitHub Discussions.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="GitHub Discussions"
    link="https://github.com/pybamm-team/PyBaMM/discussions/categories/q-a"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Get involved'
body = '''
Contribute code, models, documentation or bug reports, and help shape the project.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Contribute"
    link="/contribute/"
>}}
</div>
'''

{{< /grid >}}
