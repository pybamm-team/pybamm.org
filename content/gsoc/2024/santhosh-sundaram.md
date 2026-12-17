---
title: "Santhosh Sundaram — Google Summer of Code 2024 Final Report"
subtitle: "pybamm-cookie: A CLI for generating PyBaMM based projects"
summary: "This is the final report for Santhosh Sundaram's Google Summer of Code 2024 project with PyBaMM, NumFOCUS. I worked on pybamm-cookie, a CLI tool that uses copier, a jinja templating tool to generate PyBaMM based projects."
date: 2024-08-26
shortcutDepth:
# The GSoC website links to this report. If the URL changes, add a 301
# redirect from the old URL in netlify.toml.
---

[![Google Summer of Code](https://img.shields.io/badge/Google_Summer_of_Code-2024-fbbd05?colorA=565656&logo=data:image/svg+xml;base64,PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0idXRmLTgiPz4KPCEtLSBHZW5lcmF0b3I6IEFkb2JlIElsbHVzdHJhdG9yIDE5LjIuMSwgU1ZHIEV4cG9ydCBQbHVnLUluIC4gU1ZHIFZlcnNpb246IDYuMDAgQnVpbGQgMCkgIC0tPgo8c3ZnIHZlcnNpb249IjEuMSIgaWQ9IkxheWVyXzExIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHhtbG5zOnhsaW5rPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5L3hsaW5rIiB4PSIwcHgiIHk9IjBweCIKCSB2aWV3Qm94PSIwIDAgMTkyIDE5MiIgc3R5bGU9ImVuYWJsZS1iYWNrZ3JvdW5kOm5ldyAwIDAgMTkyIDE5MjsiIHhtbDpzcGFjZT0icHJlc2VydmUiPgo8c3R5bGUgdHlwZT0idGV4dC9jc3MiPgoJLnN0MHtmaWxsOiNGQkJDMDU7fQo8L3N0eWxlPgo8Zz4KCTxwYXRoIGNsYXNzPSJzdDAiIGQ9Ik0xNTguMSwzMy43aC0zNi40TDk2LDhMNzAuMywzMy43SDMzLjl2MzYuNEw4LjIsOTUuOWwyNS43LDI1LjdWMTU4aDM2LjRMOTYsMTgzLjdsMjUuNy0yNS43aDM2LjR2LTM2LjQKCQlsMjUuNy0yNS43bC0yNS43LTI1LjdWMzMuN3ogTTE1OC43LDk1LjljMCwzNC42LTI4LjEsNjIuNy02Mi43LDYyLjdzLTYyLjctMjguMS02Mi43LTYyLjdTNjEuNCwzMy4yLDk2LDMzLjIKCQlTMTU4LjcsNjEuMywxNTguNyw5NS45eiIvPgoJPHBhdGggY2xhc3M9InN0MCIgZD0iTTk2LDQxLjJjLTMwLjIsMC01NC43LDI0LjUtNTQuNyw1NC43YzAsMzAuMiwyNC41LDU0LjcsNTQuNyw1NC43YzMwLjIsMCw1NC43LTI0LjUsNTQuNy01NC43CgkJQzE1MC43LDY1LjcsMTI2LjIsNDEuMiw5Niw0MS4yeiBNNzkuOSw3NS42djlMNjUuNCw5NS45bDE0LjUsMTEuM3Y5bC0xLTAuN0w1Ny40LDk4LjdMNTYsOTcuNnYtMy40bDEuNC0xLjFsMjEuNS0xNi43TDc5LjksNzUuNgoJCUw3OS45LDc1LjZ6IE0xMDUuNyw3MC40TDkzLjgsMTIzbC0wLjEsMC40aC03LjRsMC40LTJsMTEuOS01Mi41bDAuMS0wLjRoNy40TDEwNS43LDcwLjR6IE0xMzYsOTcuNmwtMS40LDEuMUwxMTMsMTE1LjRsLTEsMC43di05CgkJbDE0LjUtMTEuM2wtMTQuNS0xMS4zdi05djBsMSwwLjdMMTM0LjUsOTNsMS40LDEuMVY5Ny42eiIvPgo8L2c+Cjwvc3ZnPgo=)](https://g.co/gsoc)
[![NumFOCUS](https://img.shields.io/badge/organisation-NumFOCUS-orange.svg?style=flat&colorA=007D8A&colorB=E1523D&logo=data:image/png;base64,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)](https://numfocus.org)
[![PyBaMM](https://img.shields.io/badge/sub%E2%80%93organisation-PyBaMM-blue?logo=data:image/svg+xml;base64,PHN2ZyBpZD0iTGF5ZXJfMSIgZGF0YS1uYW1lPSJMYXllciAxIiB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHhtbG5zOnhsaW5rPSJodHRwOi8vd3d3LnczLm9yZy8xOTk5L3hsaW5rIiB2aWV3Qm94PSIwIDAgMTc0IDIwMCI+PGRlZnM+PHN0eWxlPi5jbHMtMXtmaWxsOnVybCgjbGluZWFyLWdyYWRpZW50KTt9LmNscy0ye2ZpbGw6dXJsKCNsaW5lYXItZ3JhZGllbnQtMik7fS5jbHMtM3tmaWxsOiMyNDRmNzI7fS5jbHMtNHtmaWxsOnVybCgjbGluZWFyLWdyYWRpZW50LTMpO30uY2xzLTV7ZmlsbDp1cmwoI2xpbmVhci1ncmFkaWVudC00KTt9LmNscy02e2ZpbGw6dXJsKCNsaW5lYXItZ3JhZGllbnQtNSk7fS5jbHMtN3tmaWxsOnVybCgjbGluZWFyLWdyYWRpZW50LTYpO308L3N0eWxlPjxsaW5lYXJHcmFkaWVudCBpZD0ibGluZWFyLWdyYWRpZW50IiB4MT0iNDguMDMiIHkxPSI0Ny41IiB4Mj0iMTc3LjkzIiB5Mj0iMTIyLjUiIGdyYWRpZW50VW5pdHM9InVzZXJTcGFjZU9uVXNlIj48c3RvcCBvZmZzZXQ9IjAiIHN0b3AtY29sb3I9IiNmZmQ0M2IiLz48c3RvcCBvZmZzZXQ9IjEiIHN0b3AtY29sb3I9IiNmZmU4NzMiLz48L2xpbmVhckdyYWRpZW50PjxsaW5lYXJHcmFkaWVudCBpZD0ibGluZWFyLWdyYWRpZW50LTIiIHgxPSIxMy4zOSIgeTE9IjY3LjUiIHgyPSIxNDMuMjkiIHkyPSIxNDIuNSIgeGxpbms6aHJlZj0iI2xpbmVhci1ncmFkaWVudCIvPjxsaW5lYXJHcmFkaWVudCBpZD0ibGluZWFyLWdyYWRpZW50LTMiIHgxPSIwLjQiIHkxPSIxMjUiIHgyPSI4NyIgeTI9IjEyNSIgZ3JhZGllbnRVbml0cz0idXNlclNwYWNlT25Vc2UiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzMwNjk5OCIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzRiOGJiZSIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJsaW5lYXItZ3JhZGllbnQtNCIgeDE9IjE2OS4yNyIgeTE9IjU3LjUiIHgyPSI3NC4wMSIgeTI9IjIuNSIgZ3JhZGllbnRVbml0cz0idXNlclNwYWNlT25Vc2UiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzZmYTJjYiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzRiOGJiZSIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJsaW5lYXItZ3JhZGllbnQtNSIgeDE9IjEzNC42MyIgeTE9Ijc3LjUiIHgyPSIzOS4zNyIgeTI9IjIyLjUiIHhsaW5rOmhyZWY9IiNsaW5lYXItZ3JhZGllbnQtNCIvPjxsaW5lYXJHcmFkaWVudCBpZD0ibGluZWFyLWdyYWRpZW50LTYiIHgxPSI5OS45OSIgeTE9Ijk3LjUiIHgyPSI0LjczIiB5Mj0iNDIuNSIgeGxpbms6aHJlZj0iI2xpbmVhci1ncmFkaWVudC00Ii8+PC9kZWZzPjxwb2x5Z29uIGNsYXNzPSJjbHMtMSIgcG9pbnRzPSIxNTYuMjggMTYwIDY5LjY4IDExMCA2OS42OCAxMCAxNTYuMjggNjAgMTU2LjI4IDE2MCIvPjxwb2x5Z29uIGNsYXNzPSJjbHMtMiIgcG9pbnRzPSIxMjEuNjQgMTgwIDM1LjA0IDEzMCAzNS4wNCAzMCAxMjEuNjQgODAgMTIxLjY0IDE4MCIvPjxwb2x5Z29uIGNsYXNzPSJjbHMtMyIgcG9pbnRzPSIxNTYuMjggMTYwIDE1Ni4yOCA2MCAxNzMuNiA1MCAxNzMuNiAxNTAgMTU2LjI4IDE2MCIvPjxwb2x5Z29uIGNsYXNzPSJjbHMtMyIgcG9pbnRzPSIxMjEuNjQgMTgwIDEyMS42NCA4MCAxMzguOTYgNzAgMTM4Ljk2IDE3MCAxMjEuNjQgMTgwIi8+PHBvbHlnb24gY2xhc3M9ImNscy0zIiBwb2ludHM9Ijg3IDIwMCA4NyAxMDAgMTA0LjMyIDkwIDEwNC4zMiAxOTAgODcgMjAwIi8+PHBvbHlnb24gY2xhc3M9ImNscy00IiBwb2ludHM9Ijg3IDIwMCAwLjQgMTUwIDAuNCA1MCA4NyAxMDAgODcgMjAwIi8+PHBvbHlnb24gY2xhc3M9ImNscy01IiBwb2ludHM9IjY5LjY4IDEwIDE1Ni4yOCA2MCAxNzMuNiA1MCA4NyAwIDY5LjY4IDEwIi8+PHBvbHlnb24gY2xhc3M9ImNscy02IiBwb2ludHM9IjM1LjA0IDMwIDEyMS42NCA4MCAxMzguOTYgNzAgNTIuMzYgMjAgMzUuMDQgMzAiLz48cG9seWdvbiBjbGFzcz0iY2xzLTciIHBvaW50cz0iMC40IDUwIDg3IDEwMCAxMDQuMzIgOTAgMTcuNzIgNDAgMC40IDUwIi8+PC9zdmc+Cg==)](https://pybamm.org)
[![pybamm-cookie](https://img.shields.io/badge/%F0%9F%8D%AA%20pybamm--cookie-cf4c4c?style=flat&link=https%3A%2F%2Fgithub.com%2Fpybamm-team%2Fpybamm-cookie)](https://github.com/pybamm-team/pybamm-cookie)
[![PyPI](https://img.shields.io/badge/PyPI-white?style=flat&logo=pypi&link=https%3A%2F%2Fpypi.org%2Fproject%2Fpybamm-cookie%2F)](https://pypi.org/project/pybamm-cookie/)
[![Copier](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/copier-org/copier/master/img/badge/badge-grayscale-inverted-border-red.json)](https://github.com/copier-org/copier)

[![Blogs](https://img.shields.io/badge/blogs-blue?style=flat&link=https%3A%2F%2Fsantacodes.github.io
)](https://santacodes.github.io/series/gsoc)
[![Project page on the Google Summer of Code website](https://img.shields.io/badge/%20view%20project%20-darkmagenta)](https://summerofcode.withgoogle.com/programs/2024/projects/eU9Jznmr)
[![Proposal on Google Docs](https://img.shields.io/badge/%20view%20proposal%20-palevioletred)](https://docs.google.com/document/d/1qmttKDASbbWB2PCIE5WcKFqVdtByQq1Iq_kbRW3o4io/edit?usp=sharing)

<br>

[![View my GitHub profile](https://img.shields.io/badge/GitHub-100000?style=flat&logo=github&logoColor=white)](https://github.com/santacodes)
[![View my LinkedIn profile](https://img.shields.io/badge/LinkedIn-0077B5?style=linkedin&logo=linkedin&logoColor=white)](https://linkedin.com/in/santacodes)


This page serves as a permalink to the final report that provides details of Santhosh Sundaram’s project in the Google Summer of Code 2024 program.


## 📖 TL;DR
A brief of the tasks I completed throughout the GSoC 2024 program are listed below.

- A CLI package for generating PyBaMM-based projects using copier templating engine published at [PyPI](https://pypi.org/project/pybamm-cookie/).
- Improved `entry points API` to accommodate third-party `models` as well as `parameter sets`.
- Automated testing workflows and testing infrastructure for the CLI and end users using `pytest`.
- Implemented support for various build-backends such as `setuptools` and `hatch`, versionings like `hatch-vcs` and `setuptools-scm`, packaging, and for repository hosting services like GitHub and Gitlab.
- Support for documentation using `sphinx` for the generated project for end users.

## 🔋 About PyBaMM
PyBaMM (Python Battery Mathematical Modeling) is an open-source Python module for the simulation of battery models. PyBaMM aims to provide a flexible, user-friendly, and high-performance platform for researchers, engineers, and developers working in the field of battery modeling and electrochemical simulations. It provides inbuilt battery models and parameter sets to visualise, simulate and analyse the overall interpretability of a battery model. It is fiscally sponsored by NumFOCUS and The Faraday Institution in the U.K

## 📄 Project abstract and motivation 🚀
The project aims to build and publish `pybamm-cookie` as a `jinja` template for new PyBaMM-based projects. A `copier` template is designed to simplify the setup process of the development environment for researchers and scientists interested in utilizing PyBaMM for battery modeling who may lack familiarity with managing Python environments or repositories. The project intends to enhance the accessibility and usability of PyBaMM for newbies and experienced users alike. Providing a standardized template with best practices and automation tools would lower the barrier to entry for adopting PyBaMM in battery modeling projects. This would in turn make battery modeling more accessible, efficient, and collaborative for the research community. The project also intends to implement Model entry points, allowing community contributors to create and share models of their repositories using the copier template without directly adding them upstream. This would not only let community contributors retain ownership and choose license terms but also grant flexibility to the PyBaMM team in supporting models, Including all of GitHub’s functionality and infrastructure contained within the template.

### 🍀 Benefits to the community
This project aims to lower the barrier to adopting `PyBaMM` in battery model projects indirectly increasing the userbase of the community by automating the development environments quickly and efficiently making battery modeling more accessible, efficient, and collaborative. Additionally, the support for Model entry points allows community contributors to create and share models from their repositories without directly adding them upstream, enabling them to retain ownership, choose license terms, and leverage GitHub's functionality. This flexibility not only empowers contributors but also allows the PyBaMM team to focus on supporting models that best align with their goals, ultimately fostering a more dynamic and inclusive research community.

## 🧑‍💻 Work done
### 🍪 `pybamm-cookie`: A CLI for generating PyBaMM-based projects using copier
Due to the lack of extensive programming knowledge, especially in the area of the Python development ecosystem, researchers using PyBaMM find it difficult to set up a Python package and add their entry points to the project. That’s where my project comes in, you could set up a PyBaMM-based Python package using a single CLI command that accommodates the features of PyBaMM and you could add your third-party parameter sets and models in that package and test it! Without having to go through the overwhelming hassles of setting up a Python package for your third-party parameter sets and models. A user can define parameter sets and models that can be used for different battery chemistries and configurations and simulations. These can then be added to the generated project using `pybamm-cookie` CLI and can be manually added by mapping it in `pyproject.toml` under the [project.entry-points.pybamm_parameter_sets] group. This would then load the parameter set through the `parameter_sets` or `models` instance within the generated Python package which could be then packaged, published and accessed by a third-party user.

### 🔗 Unification of parameter sets and model entry points
Parameter sets and model entry points in both these APIs had the same behaviour, while one was getting the entry points from the parameter_sets group under pyproject.toml, the other one was getting them from the models group. While it was possible to have two different APIs in the form of different files for them, I chose to unify them by initialising the entry point API with the group name in its constructor method, which gets loaded only once after the main import of the package. This reduced the complexity of code and avoided duplication of code. This would create a doubleton instance, one for parameter sets and the other for model entry points which get initialised through their group name while pybamm gets imported. This feature is planned to upstream to PyBaMM once they are done and tested in the pybamm-cookie template. While the PyBaMM project would in the future try to accommodate solvers as an entry point as well, it would be beneficial in the code base to have one single source of API to manage all the entry points.

### 🔩 Testing infrastructure and documentation support for generated projects
Using `github-actions` and `nox` I automated the tests and separated out the sessions for testing the generated project using the CLI to ensure proper generation of the project against multiple inputs, and a session for testing the units inside the project like the entry point APIs and the user-defined tests. The API tests load the defined models and parameter sets through the entry points and ensure that they return the same object as the ones loaded without the entry points. The documentation is user-faced and basic `sphinx` configuration is set up in the project inside the template. A user could use either Numpy or Google styles for documenting using doctstrings which gets rendered to HTML using sphinx. A separate `nox` session for buildling the website is also present and could be locally initialised by executing `nox -s docs`. The documentation builds are also tested in CI for the generated project to ensure better coverage.


### 👷 Pull requests
- (https://github.com/pybamm-team/PyBaMM/pull/3891) Added a schedule on needs-reply remove workflow.
- (https://github.com/pybamm-team/PyBaMM/pull/3901) Migrated from `miniconda` to official `python bullseye` docker image.
- (https://github.com/pybamm-team/PyBaMM/pull/3914) Linux distribution-specific installation procedures in documentation.
- (https://github.com/pybamm-team/PyBaMM/pull/3947) Docker user permission fixes.
- (https://github.com/pybamm-team/PyBaMM/pull/3981) Cleaned up the removal of `odes` dependency in the workflow.
- (https://github.com/pybamm-team/PyBaMM/pull/3992) Reduced the number of docker images to one.
- (https://github.com/pybamm-team/PyBaMM/pull/4064) Using `JSON` instead of `CSV` to import COMSOL results.
- (https://github.com/pybamm-team/PyBaMM/pull/4098) Added `pooch` registries for data files to reduce the size of `.whl`.
- (https://github.com/pybamm-team/PyBaMM/pull/4098) Fixed failing tests in CI for Python 3.12.
- (https://github.com/pybamm-team/pybamm-cookie/pull/9) Added tests for project generation in `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/10) Added code of conduct.
- (https://github.com/pybamm-team/PyBaMM/pull/4171) Updated code of conduct to contributor covenant v2.1.
- (https://github.com/pybamm-team/pybamm-cookie/pull/12) Added testing workflows in CI for `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/13) Fixed style issues existing in `pybamm-cookie` code base.
- (https://github.com/pybamm-team/pybamm-cookie/pull/13) Fixed broken contact links in documentation.
- (https://github.com/pybamm-team/PyBaMM/pull/4185) Fixed broken link renders in example notebooks.
- (https://github.com/pybamm-team/pybamm-cookie/pull/15) Added `parameter_sets` entry points to `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/17) Better documentation in `CONTRIBUTING.md` and `README.md`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/19) Codecoverage workflow in `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/19) Added `model` entry points to `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/25) Doctests in CI for `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/27) Migrated entry points to the template.
- (https://github.com/pybamm-team/pybamm-cookie/pull/28) Added `dependabot` to `pybamm-cookie`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/29) New testing infrastructure to improve coverage inside the generated projects.
- (https://github.com/pybamm-team/pybamm-cookie/pull/30) Added `Reservoir Model` from upstream `PyBaMM` to test with model entry points.
- (https://github.com/pybamm-team/pybamm-cookie/pull/32) Added `git` initialisation hooks.
- (https://github.com/pybamm-team/pybamm-cookie/pull/34) Migrated to `copier` from `cookiecutter`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/36) Added `pybamm-cookie CLI`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/37) Support for more build-backends such as `hatch` and `setuptools`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/38) Fixed `git` initialisation bugs.
- (https://github.com/pybamm-team/pybamm-cookie/pull/38) Fixed documentation inside the template.
- (https://github.com/pybamm-team/PyBaMM/pull/4323) Fixed `JAX` solver compatibility tests.
- (https://github.com/pybamm-team/pybamm-cookie/pull/44) Added versioning support for `gitarchives`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/45) Added attributes and credits for this project.
- (https://github.com/pybamm-team/pybamm-cookie/pull/46) Renamed everything to `pybamm-cookie` from `pybamm-cookiecutter`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/47) Extended documentation in `README.md`.
- (https://github.com/pybamm-team/pybamm-cookie/pull/48) Added a release workflow for `PyPI`.

### 🛠️ Issues
- (https://github.com/pybamm-team/pybamm-cookie/issues/26) Tracker for PyPI release for `pybamm-cookie`.
- (https://github.com/pybamm-team/PyBaMM/issues/3898) distro-specific source installation procedures.
- (https://github.com/pybamm-team/PyBaMM/issues/4181) broken link references in example notebooks.
- (https://github.com/astral-sh/uv/issues/6082) can't find matching wheels through `--find-links` flag in `uv`.

## ✍️ Blogs
I wrote a series of blogs on my journey throughout the coding period. They can be accessed on my personal blog site https://santacodes.github.io/series/gsoc/

## 🔮 Future work
- **Adding model entry points API upstream to PyBaMM** - Replicating the model and parameter sets entry points API in upstream PyBaMM to accommodate PyBaMM's predefined models and parameter sets using entry points.
- **Separating IDAKLU solver from PyBaMM pure Python package** - Packaging IDAKLU solver as a separate dependency with its own versioning, and releases to make PyBaMM a pure Python package. This would speed up workflows, build-times, and better packaging to make IDAKLU optional, and would potentially reduce wheel sizes.
- **Add `uv` backend for nox sessions in CI for faster package resolution times** - Supporting `uv` by `astral-sh` backend in nox would decrease the CI times as package resolutions would be faster.
- **Add documentation on pybamm-cookie to pybamm.org** - Document about entry points and `pybamm-cookie` usage in the PyBaMM documentation site.

## Acknowledgments
I would like to extend my deepest gratitude to the Google Summer of Code program, NumFOCUS, and the entire PyBaMM team for providing me with an incredible and enriching experience this summer. This journey marked my first significant contribution to the development and maintenance of open-source scientific software on such a large scale, and the lessons I’ve learned have been invaluable.

I am truly honored to have been mentored by, [Saransh Chopra](https://saransh-cpp.github.io), [Ferran Brosa Planella](https://www.brosaplanella.xyz/), [Agriya Khetarpal](https://github.com/agriyakhetarpal) and [Arjun Verma](https://github.com/arjxn-py). Their guidance and unwavering support, both in technical aspects and in fostering a positive, collaborative environment, have been immensely uplifting.

I would also like to sincerely thank [Valentin Sulzer](https://sites.google.com/view/valentinsulzer) for their invaluable reviews and guidance throughout various stages of my contributions to PyBaMM and pybamm-cookie. The collective efforts of the entire PyBaMM team, their insights, and their collaborative spirit have been the driving forces behind the successes achieved during this project.

## 🎬 Footnotes
I am grateful to have completed the Google Summer of Code 2024 program and I hope to contribute to PyBaMM and its thriving codebase and community further in the future and help ameliorate the development and success of the PyBaMM ecosystem.

I am eager to incorporate the technical skills I've gained into my academic, personal, and professional projects in the future.

## 🔭 References
- The GitHub repository for `pybamm-cookie`: https://github.com/pybamm-team/pybamm-cookie
- The PyPI page for `pybamm-cookie`: https://pypi.org/project/pybamm-cookie/
- The official PyBaMM website: https://pybamm.org
- The GitHub repository for PyBaMM: https://github.com/pybamm-team/PyBaMM
- The PyBaMM documentation: https://docs.pybamm.org
