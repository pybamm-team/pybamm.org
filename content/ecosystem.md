---
title: PyBaMM ecosystem
summary: Packages and tools built on or alongside PyBaMM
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
Python Battery Optimisation and Parameterisation; parameter estimation and design optimisation for PyBaMM models.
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
The Battery Parameter eXchange format, which PyBaMM can read via `pybamm.ParameterValues.create_from_bpx`.
'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Source"
    link="https://github.com/FaradayInstitution/BPX"
>}}
</div>
'''

{{< /grid >}}

To suggest a project for this page, please [open an issue](https://github.com/pybamm-team/pybamm.org/issues/new).
