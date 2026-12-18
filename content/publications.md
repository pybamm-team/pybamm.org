---
title: How to cite PyBaMM
summary: Copy the PyBaMM paper citation and export BibTeX references for your models, parameters and solvers.
---

If you use PyBaMM in your work, please cite the software paper and report which version you used.

Sulzer, V., Marquis, S. G., Timms, R., Robinson, M. and Chapman, S. J. (2021). [Python Battery Mathematical Modelling (PyBaMM)](https://doi.org/10.5334/jors.309). *Journal of Open Research Software*, 9(1), 14. [Preprint](https://ecsarxiv.org/67ckj/)

```bibtex
@article{Sulzer2021,
  title = {{Python Battery Mathematical Modelling (PyBaMM)}},
  author = {Sulzer, Valentin and Marquis, Scott G. and Timms, Robert and
            Robinson, Martin and Chapman, S. Jon},
  journal = {Journal of Open Research Software},
  year = {2021},
  volume = {9},
  number = {1},
  pages = {14},
  doi = {10.5334/jors.309}
}
```

## Cite the models and methods you used

PyBaMM tracks references as your script runs. Install the citation extra in the same environment as PyBaMM.

```bash
pip install "pybamm[cite]"
```

After running your simulation, call `pybamm.print_citations()` for a readable list. To save BibTeX entries for your paper, use

```python
pybamm.print_citations("references.bib", output_format="bibtex")
```

This writes to `references.bib` in your working directory, replacing any existing file with that name. You can also browse the [full bibliography](https://github.com/pybamm-team/PyBaMM/blob/main/packages/pybamm/src/pybamm/CITATIONS.bib).

## Contributions

These papers describe models, parameters and methods used in PyBaMM. To see how the models differ, [compare their discharge curves](/battery-modelling/#comparing-electrochemical-battery-models) or [run your first simulation](/learn/#your-first-simulation).

{{< publications >}}

## Citations

[Find papers citing PyBaMM on Google Scholar](https://scholar.google.com/scholar?scisbd=2&hl=en&as_sdt=2005&sciodt=0,5&cites=3486438601842147343&scipsc=).
