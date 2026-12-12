---
title: PyBaMM ecosystem
summary: Explore battery modelling tools for PyBaMM, including liionpack, pybamm-eis, PyBOP and ionworks.pybamm.
shortcutDepth: 1
---

PyBaMM has a growing ecosystem of packages and tools built on or alongside it. Here are some of the projects maintained by the PyBaMM team, along with related projects from the wider community.

## Maintained by the PyBaMM team

{{< grid columns="1 2 2 3" >}}

[[item]]
type = 'card'
title = 'pybammsolvers'
body = '''
Python interface for the IDAKLU solver, the compiled SUNDIALS-based solvers PyBaMM uses. It is installed automatically with `pip install pybamm`.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="PyPI"
    link="https://pypi.org/project/pybammsolvers/"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/pybamm-team/PyBaMM/tree/main/packages/pybammsolvers"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'pybamm-model-zoo'
body = '''
Community- and partner-contributed battery models for PyBaMM.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="PyPI"
    link="https://pypi.org/project/pybamm-model-zoo/"
>}}
{{< button
    style="light"
    label="Policy"
    link="/model-zoo-policy/"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'liionpack'
body = '''
A battery pack simulation tool that uses the PyBaMM framework.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Docs"
    link="https://liionpack.readthedocs.io/en/latest/"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/pybamm-team/liionpack"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'pybamm-eis'
body = '''
Electrochemical impedance spectroscopy (EIS) simulations with PyBaMM models.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Docs"
    link="https://pybamm-eis.readthedocs.io/"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/pybamm-team/pybamm-eis"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'pybamm-cookie'
body = '''
A copier template for starting battery modelling projects that use PyBaMM.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Source"
    link="https://github.com/pybamm-team/pybamm-cookie"
>}}
</div>
'''

{{< /grid >}}

## Related projects

{{< grid columns="1 2 2 3" >}}

[[item]]
type = 'card'
title = 'PyBOP'
body = '''
Estimate parameters from experimental data and optimise battery designs using PyBaMM models.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Docs"
    link="https://pybop-docs.readthedocs.io"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/pybop-team/PyBOP"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'BPX'
body = '''
Use the Battery Parameter eXchange format to share cell parameters between modelling tools.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Docs"
    link="https://docs.pybamm.org/en/stable/source/examples/notebooks/parameterization/bpx.html"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/FaradayInstitution/BPX"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'ionworks.pybamm'
body = '''
Run simulations and parameter sweeps locally or on Ionworks compute through the PyBaMM simulation interface.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Docs"
    link="https://packages.docs.ionworks.com/ionworks/pybamm/index.html"
>}}
{{< button
    style="light"
    label="Source"
    link="https://github.com/ionworks/ionworks"
>}}
</div>
'''

{{< /grid >}}

## Ionworks open-source tools

The [MIT-licensed `ionworks` package](https://pypi.org/project/ionworks/) includes [ionworks.pybamm](https://packages.docs.ionworks.com/ionworks/pybamm/index.html). By default, it sends the model, parameters and experiment to Ionworks, which requires an API key and a project. Set `ionworks.pybamm.configure(local=True)` to run locally without an account.

The same package includes three modules for working with experiments and simulations.

- [ionworks.data](https://packages.docs.ionworks.com/ionworks/data/index.html) reads battery cycler files, converts units and standardises current signs so you can compare measurements with a simulation.
- [ionworks.pipeline](https://packages.docs.ionworks.com/ionworks/pipeline/index.html) provides schemas for configuring parameter estimation and simulation. Running the separate [Ionworks Pipeline engine](https://packages.docs.ionworks.com/ionworkspipeline/index.html) requires a licence.
- [ionworks.api](https://packages.docs.ionworks.com/ionworks/api/index.html) lets Python scripts access cell tests and simulation results on the Ionworks platform.

For a worked PyBaMM example, [compare a power cell with an energy cell](https://github.com/ionworks/power-energy-cell) or explore the [Ionworks example notebooks](https://github.com/ionworks/blog-notebooks).

To suggest a project for this page, please [open an issue](https://github.com/pybamm-team/pybamm.org/issues/new).
