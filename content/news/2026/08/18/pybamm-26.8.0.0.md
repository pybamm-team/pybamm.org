---
releaseTag: pybamm-v26.8.0.0
title: PyBaMM 26.8.0.0 supports unstructured meshes in 2D and 3D
date: 2026-08-18
summary: PyBaMM 26.8.0.0 adds unstructured meshes for two- and three-dimensional domains and improves IDAKLU diagnostics for parallel solves.
shortcutDepth: 1
---

PyBaMM 26.8.0.0 introduces unstructured meshes. These let you describe geometries that are difficult to represent on a regular grid, with finer cells where you need more detail.

## Building a mesh
_Implemented by [Alec Bills](https://github.com/aabills)_

The new `UnstructuredSubMesh` class supports two- and three-dimensional domains, including interfaces between neighbouring domains. If you already have a mesh, `UserSuppliedUnstructuredMesh` can read triangles and quadrilaterals in two dimensions and tetrahedra in three dimensions.

## Working with vector fields
_Implemented by [Alec Bills](https://github.com/aabills)_

`VectorField` can now have any number of components. For a three-dimensional current density, for example, you can use `Component` to extract the current density in one direction or `Norm` to calculate its magnitude.

## Diagnosing a failed solve
_Implemented by [Brady Planden](https://github.com/BradyPlanden)_

When you solve for several sets of inputs in parallel, IDAKLU now keeps the debug output and solver statistics for each set together. If a solve fails, you still get the trace leading up to the error.

Thank you to all the [contributors](/teams/) who made this release possible. See the [CHANGELOG](https://github.com/pybamm-team/PyBaMM/blob/{{% param "releaseTag" %}}/CHANGELOG.md) for the full list of changes.
