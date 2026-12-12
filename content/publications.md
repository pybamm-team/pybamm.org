---
title: Publications
summary: Citing PyBaMM and relevant PyBaMM papers
---
If you use PyBaMM in your work, please cite our JORS paper:

Sulzer, V., Marquis, S. G., Timms, R., Robinson, M., & Chapman, S. J. (2021).  “Python Battery Mathematical Modelling (PyBaMM)”. Journal of Open Research Software,9 (1), 14. [ [DOI](https://doi.org/10.5334/jors.309) | [preprint](https://ecsarxiv.org/67ckj/) ]

---

We would be grateful if you could also cite the relevant papers. These will change depending on what models and solvers you use. To find out which
papers you should cite, install the citation extra with `pip install "pybamm[cite]"` and add the line `pybamm.print_citations()` to the end of your script. This will print BibTex information to the terminal; passing
a filename to `print_citations` will print the BibTex information to the specified file instead. A list of all citations can also be found in the [citations file](https://github.com/pybamm-team/PyBaMM/blob/main/packages/pybamm/src/pybamm/CITATIONS.bib).

## Contributions

The following papers have contributed directly to the development of PyBaMM.


{{< grid columns="1 2 2 3" >}}

[[item]]
type = 'card'
title = 'Marquis,  S.  G., Sulzer, V.,  Timms,  R.,  Please,  C.  P.,  &  Chapman,  S.  J.  (2019).'
body = '''
“An  asymptotic derivation of a single particle model with electrolyte”. Journal of The Electrochemical Society, 166(15), A3693-A3706.

'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Preprint"
    link="https://arxiv.org/abs/1905.12553"
>}}
{{< button
    style="light"
    label="DOI"
    link="https://doi.org/10.1149/2.0341915jes"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Chen, C. H., Planella, F. B., O’Regan, K., Gastol, D. E., Widanage, W. D., & Kendrick, E. (2020).'
body = '''

Development of Experimental Techniques for Parameterization of Multi-scale Lithium-ion Battery Models. Journal of the Electrochemical Society.

'''
footer = '''
<div class="custom-flex-btns">

{{< button
    style="light"
    label="DOI"
    link="https://doi.org/10.1149/1945-7111/ab9050"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Tranter, T. G., Timms, R., Heenan, T., Marquis, S., Sulzer, V., Jnawali, A., Kok, M. D., Please, C. P., Chapman, S. J., Shearing, P. R. and Brett, D. (2020).'
body = '''


“Probing heterogeneity in Li-ion batteries with coupled multiscale models of electrochemistry and thermal transport using tomographic domains”. Journal of the Electrochemical Society, 167(11), 110538.

'''
footer = '''
<div class="custom-flex-btns">

{{< button
    style="light"
    label="DOI"
    link="https://doi.org/10.1149/1945-7111/aba44b"
>}}
</div>
'''

[[item]]
type = 'card'
title = 'Timms, R., Marquis, S. G., Sulzer, V., Please, C. P., & Chapman, S. J. (2020).'
body = '''
“Asymptotic Reduction of a Lithium-ion Pouch Cell Model”. Submitted to SIAM Journal on Applied Mathematics

'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Preprint"
    link="https://arxiv.org/abs/2005.05127"
>}}

{{< button
    style="light"
    label="Code"
    link="https://github.com/rtimms/asymptotic-pouch-cell"
>}}

</div>
'''

[[item]]
type = 'card'
title = 'Marquis, S. G., Timms, R., Sulzer, V., Please, C. P., & Chapman, S. J. (2020).'
body = '''

 “A Suite of Reduced-Order Models of a Single-Layer Lithium-ion Pouch Cell”. Submitted to Journal of the Electrochemical Society.

'''
footer = '''
<div class="custom-flex-btns">
{{< button
    style="dark"
    label="Preprint"
    link="https://arxiv.org/abs/2008.03691"
>}}

{{< button
    style="light"
    label="DOI"
    link="https://doi.org/10.1149/1945-7111/abbce4"
>}}
</div>
'''

{{< /grid >}}


## Citations

A list of papers that use or reference PyBaMM can be found on [Google Scholar](https://scholar.google.com/scholar?scisbd=2&hl=en&as_sdt=2005&sciodt=0,5&cites=3486438601842147343&scipsc=).
