# Mariam Khlife — ACD-E26 Portfolio

[Open my portfolio website][portfolio-site]

[portfolio-site]: https://advancedcomputationaldesign-sdu.github.io/acd-e26-portfolio-m456k/

## Overview

This portfolio documents four computational design studies developed for Advanced Computational Design at the University of Southern Denmark. The studies move from 2D patterns in Python to a complete structural canopy in Rhino 8 Grasshopper. Each project is based on simple mathematical rules, a controlled comparison and a check of the result against an expected value. Rules from earlier assignments are reused and extended, so the four projects build on each other.

## Assignments

### [A1: Parametric RGB Composition and 3D Surfaces](A1/)

A1, "Two Stones, One Pond", combines two circular ripple sources into an RGB interference pattern with NumPy. A Gaussian fade makes the ripples weaker away from each source. The same composition is shown as a colored 3D surface, and a study of `fade_width` shows how one parameter changes both views.

### [A2: Exploring Fractals through Recursive Geometric Patterns](A2/)

A2 grows a symmetric binary tree with recursion and Shapely. Two spatial influences shape the growth: an attraction towards light and a wall that stops branches. Four seeded runs compare the baseline, each influence alone and both together.

### [A3: Adaptive Surface Panelization](A3/)

A3 panelizes a heightmap-driven NURBS surface in Grasshopper with Python 3. A strip-scoring rule adds one U or V grid line where the panels fit the surface poorly. Starting grids of 1 × 1 and 3 × 2 are compared over up to 16 refinement passes.

### [A4: Parametric Structural Canopy](A4/)

A4 combines the earlier work into a parametric canopy. The A3 heightmap shapes the roof, the adaptive panelization tessellates it, and the A2 recursion grows four 3D supports. A `Branch` class decides whether each terminal branch attaches to a panel corner within a set tolerance.
