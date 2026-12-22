# Assignment 4: Parametric Structural Canopy Documentation

![Complete canopy](images/canopy_complete.png)

*Complete canopy: heightmap roof, 60 quad panels and four recursive supports (seed 26).*

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Design Variations](#design-variations)
- [Challenges and Solutions](#challenges-and-solutions)
  - [Development Record](#development-record)
- [References and AI Acknowledgments](#references-and-ai-acknowledgments)
  - [AI Declaration](#ai-declaration)

---

## Pseudo-Code

The Grasshopper definition uses three Python 3 Script components. Generate Surface sends the roof to both other components. Generate Panels sends its shared panel corners (`attachment_targets`) to Generate Supports, so the supports end exactly at panel vertices. The panels are therefore generated first, and the supports respond to the panel layout.

```mermaid
flowchart LR
    S[Generate Surface] -->|surface| P[Generate Panels]
    S -->|surface| B[Generate Supports]
    P -->|attachment_targets| B
```

#### Generate Surface

- **File:** [surface_generation.py](surface_generation.py) (adapted from A03)
- **Description:** Builds a NumPy heightmap and turns it into one NURBS roof surface.
- **Inputs:** `width`, `depth`, `uv_spacing`, `height_scale`, `base_height`
- **Outputs:** `surface`, `lifted_points`, `out` (height check)
- **Assumptions:** Model units are used for all lengths. The roof edges lie at `base_height`, so the space below is usable.

```text
nu = max(4, ceil(width / uv_spacing) + 1)
nv = max(4, ceil(depth / uv_spacing) + 1)
U, V = normalised grids from 0 to 1 with nu × nv samples
H = height_scale · sin(π·U) · sin(π·V)
grid point = (width · U, depth · V, base_height + H)
roof = surface through the grid points (degree 3 × 3)
print H, expected Z and XYZ for the centre sample
```

#### Generate Supports

- **File:** [branching_supports.py](branching_supports.py) (adapted from A02)
- **Description:** Grows one recursive 3D tree from each root. Every last branch connects to the nearest free panel corner, and branches without contact are removed.
- **Inputs:** `surface`, `roots`, `length`, `angle`, `max_depth`, `seed`, `attachment_targets`
- **Outputs:** `support_curves`, `contact_points`, `support_pipes`, `out` (trace)
- **Assumptions:** Each panel corner can carry at most one branch. The same seed is reset for every tree, so the trees grow with the same random turns.
- **Class used here:** `Branch` (start, heading, length, depth; methods `tip`, `children`, `attach`)

```text
free_targets = XYZ of all panel corners
for each root:
    rng = Random(seed)
    trunk = Branch(root, heading (0, 0, 1), length, depth 0)
    records, attached = generate_fractal(trunk)

generate_fractal(branch):
    if branch.depth == max_depth:                    # stop rule
        line = branch.attach(free_targets, reach, tolerance)
        if line is None: return nothing              # miss
        return line and branch
    for child in branch.children():                  # two children, ±angle + jitter
        collect generate_fractal(child)
    if no child made contact: return nothing         # pruning
    add the line from branch.start to branch.tip()
    return records and attached branches

Branch.attach(targets, reach, tolerance):
    target = nearest free corner to branch.start
    if distance > reach: return None
    line = line from branch.start to target
    gap = distance(end of line, target)
    if gap > tolerance: return None
    store target, remove it from targets, return line

pipe radius = radii[depth]                           # thicker at the base
```

#### Generate Panels

- **File:** [adaptive_panelization.py](adaptive_panelization.py) (adapted from A03)
- **Description:** Divides the roof into quad panels and refines the strip with the worst fit until every panel lies within the tolerance.
- **Inputs:** `surface`, `u_count`, `v_count`, `pass_limit`, `fit_tolerance`
- **Outputs:** `panel_surfaces`, `panel_errors`, `attachment_targets`, `out` (summary)
- **Assumptions:** The panel fit is measured as the distance from each panel centroid to the roof.

```text
grid = u_count × v_count equal divisions of the UV domain
layout = build_layout(surface, grid)
repeat up to pass_limit times:
    if every panel gap <= fit_tolerance: stop
    score each U and V strip = Σ area · max(0, gap − fit_tolerance)
    insert one division in the middle of the highest scoring strip
    layout = build_layout(surface, new grid)
attachment_targets = points at every grid corner
```

---

## Technical Explanation

1. **Heightmap Generation**
   - The height field is computed with NumPy as `H = height_scale · sin(πU) · sin(πV)`. The value is zero along the edges and largest in the middle, which gives a soft dome. `height_scale` controls the rise, and `width` and `depth` control the footprint.

2. **Point Grid Creation**
   - `np.meshgrid` places 31 × 21 samples across the 30 × 20 footprint, given by `uv_spacing` = 1.0. The normalised values U and V are multiplied by `width` and `depth` to obtain the X and Y coordinates.

3. **Point Grid Manipulation**
   - Each height value is added to `base_height`, so Z = 4.0 + H. For the centre sample (U = 0.5, V = 0.5) the expected value is Z = 4.0 + 2.0 · sin(π/2) · sin(π/2) = **6.0**. The lifted point is printed as **[15, 10, 6]**, so the observed Z is **6.0** and matches the expectation.

4. **Surface Construction**
   - The lifted points are ordered column by column and passed to `rs.AddSrfPtGrid` with degree 3 in both directions. The result is one smooth NURBS reference surface.

5. **Tessellation**
   - The roof starts as 8 × 6 quads. Each panel is made with `rs.AddSrfPt` from four points evaluated on the roof. The fit is measured from the panel centroid to the closest roof point. After 2 refinement passes the layout has **60 quads**, **0 over tolerance**, and a largest gap of **0.0848** against a tolerance of 0.1. The 77 grid corners are sent on as `attachment_targets`.

6. **Support Structure Generation**
   - The supports begin at four roots at Z = 0, placed under the four quarters of the roof. Each trunk grows vertically. Every child turns ±45° with a small seeded jitter of ±4°. The turn is made around the Y axis on even depths and around the X axis on odd depths, so the tree spreads in 3D. Each child is 0.7 times as long as its parent, as in A02. At `max_depth` the branch tries to attach to the nearest free corner within a reach of 4.0. Branches that do not reach a corner are pruned. With the settings below, **26 of 32** possible tips make contact. The pipes become thinner with depth (radius 0.25 at the trunk to 0.08 at depth 3).

**Traced instance (OOP).** The class `Branch` is used in Generate Supports. The first attached instance prints as:

```text
Traced instance: Branch(depth=3, start=[9.68, 4.43, 4.31], target=[11.23, 3.3, 4.92], gap=0.0)
Gap 0.000000 <= tolerance 0.01 -> contact
Target distance to roof: 0.000000
```

- **State:** The instance remembers its start point, heading, length and depth 3. After the decision it also remembers its target and its gap.
- **Decision:** `attach()` found the nearest free corner [11.23, 3.3, 4.92] within the reach. The gap between the end of the line and the corner is 0.000000, which is below the tolerance of 0.01, so the method returned the line and marked the corner as taken.
- **Where it is seen:** The branch is the upper right branch of the front left tree in the close-up below. The corner is a vertex of the panel layout, and its distance to the roof is 0.000000.

---

## Design Variations

### Parameter Tables

The comparison changes only `max_depth`. All other values and the seed are fixed.

| Design | Width × depth | Height scale | Base height | Panels u × v (pass limit) | Branch length | Branch angle | Depth | Seed | Compared |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| A | 30 × 20 | 2.0 | 4.0 | 8 × 6 (16) | 2.5 | 45° | 2 | 26 | max_depth |
| B | 30 × 20 | 2.0 | 4.0 | 8 × 6 (16) | 2.5 | 45° | 3 | 26 | max_depth |

Fixed values in the code: length scale 0.7, angle jitter 4°, reach 4.0, tolerance 0.01, fit tolerance 0.1, roots at (7.5, 5), (22.5, 5), (7.5, 15) and (22.5, 15).

| Result | Branches | Contacts | Contact rate |
| :---: | :---: | :---: | :---: |
| A (depth 2) | 28 | 16 of 16 | 100 % |
| B (depth 3) | 52 | 26 of 32 | 81 % |

1. **Variation A — reference**

   ![Variation A, max_depth 2](images/comparison_depth2.png)

   - Front view with `max_depth` = 2. Each tree splits twice and ends in four tips. All 16 tips reach a corner, so nothing is pruned. The supports are simple, but each tree carries the roof in only four points.

2. **Variation B — comparison**

   ![Variation B, max_depth 3](images/comparison_depth3.png)

   - Same view and settings, only `max_depth` = 3. Each tree now ends in eight shorter tips, and the roof is carried in 26 points. Six tips found no free corner within the reach and were pruned, so the trees are no longer identical. The extra level spreads the load over more points, but not every new tip can be used.

### Terminal Contact

![Close-up of one terminal contact](images/attachment_closeup.png)

- **Target:** Panel corner [11.23, 3.3, 4.92]
- **Measured endpoint gap:** 0.000000 model units
- **Tolerance:** 0.01 model units

---

## Challenges and Solutions

### Supports that did not carry the roof evenly

The first version used a single 1 × 1 starting panel layout. After the refinement, the panel corners were too far apart, and each tree could only reach corners on one side. The output showed **16 of 32** contacts, and the trees looked one-sided in the front view.

`u_count` and `v_count` were raised to 8 and 6 without any change in the code. The corners then lay closer to the tips, and the contacts increased to **26 of 32**, with all four trees carrying the roof on both sides.

A second test set `pass_limit` to 0. This gave an even 8 × 6 grid and four identical trees, but 4 panels were over the fit tolerance (largest gap 0.1008 > 0.1). The refinement from A03 was therefore kept, and `pass_limit` was set back to 16. The small differences between the trees are accepted, because a correct panel fit was judged more important than perfect symmetry.

### Point IDs instead of coordinates

The first run of Generate Supports stopped with `'Guid' object is not subscriptable`. The panel corners arrived as Rhino point IDs, not as coordinates. The fix was to read the coordinates with `rs.PointCoordinates` before the growth starts.

### Development Record

- **Intention and prediction:** The intention was to let the panel corners guide the supports, so each branch ends at a real panel vertex. A higher `max_depth` was expected to give more contacts, but also more pruned branches, because the corners are limited.

- **Meaningful revision:** Panel start layout changed from 1 × 1 to 8 × 6 (Generate Panels sliders).

  | | Before | After |
  | --- | :---: | :---: |
  | `u_count` × `v_count` | 1 × 1 | 8 × 6 |
  | Refinement passes | 10 | 2 |
  | Quads / over tolerance | 36 / 0 | 60 / 0 |
  | Largest panel gap | 0.0741 | 0.0848 |
  | Support contacts | 16 of 32 | 26 of 32 |

  The denser layout gives more targets close to the tips, while the fit stays below 0.1.

- **Checks:** The centre sample was expected at Z = 6.0 and was observed at [15, 10, 6]. The traced branch was expected to end on a corner, and the gap was 0.000000 against a tolerance of 0.01, with a distance of 0.000000 to the roof. The panel summary shows 0 panels over tolerance.

- **Study conclusion:** Depth 2 attaches every tip but uses few contacts. Depth 3 gives 26 contacts and a more even support of the roof. Depth 3 was selected, together with the 8 × 6 start layout and seed 26.

- **Learning and limitations:** A class makes it easier to keep the state of one branch together with its decision, and the traced instance shows exactly why a branch was kept. Recursion with pruning only keeps the parts that lead to contact. The mapping from U and V to model units must be checked with a known sample. It remains uncertain how to obtain identical trees without losing the adaptive panel fit, for example by letting tips attach to the roof surface instead of only to corners.

---

## References and AI Acknowledgments

**Course material**

- ACD E26 lectures 1–10 (NumPy, rhinoscriptsyntax, recursion, classes).
- Assignment 4 brief, report template and Grasshopper starter.
- Own earlier work: A02 (recursive growth, seeded jitter, records with depth) and A03 (heightmap surface and adaptive panelization).

**Grasshopper and Python**

- **Rhino & Grasshopper**
  - [Rhino.Python Guides](https://developer.rhino3d.com/guides/rhinopython/)
  - [rhinoscriptsyntax reference](https://developer.rhino3d.com/api/RhinoScriptSyntax/)
- **Surface Tessellations**
  - [Voronoi diagrams](https://en.wikipedia.org/wiki/Voronoi_diagram)
  - [Delaunay triangulation](https://en.wikipedia.org/wiki/Delaunay_triangulation)
- **Object-Oriented Programming**
  - [Python tutorial on classes](https://docs.python.org/3/tutorial/classes.html)

### AI Declaration

AI was used in chat mode throughout the assignment as a learning and support tool. It provided guidance during the development process, answered questions and helped identify possible solutions when difficulties arose or parts of the Grasshopper definition did not work as expected.

AI was also used to assist with writing and structuring the README, reviewing the technical explanations and checking the consistency of the documentation with the assignment requirements. Questions were asked throughout the process to improve understanding and clarify uncertainties.