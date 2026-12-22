
# Assignment 3: Adaptive Surface Panelization

## Run Instructions

Open `adaptive_panelization.gh` in Rhino 8 Grasshopper.

[Download my Grasshopper definition](adaptive_panelization.gh)

The definition contains two Python 3 Script components:

- **Heightmap to Surface:** Generates the reference surface and the lifted points using `surface_generation.py`.
- **Surface to Panels:** Receives the reference surface and creates the panels using `adaptive_panelization.py`.

The panel errors are connected to the Gradient and Custom Preview components to show how well the panels fit the reference surface.

To reproduce the results, set `u_count` and `v_count` to either 1 × 1 or 3 × 2. Change `pass_limit` to 0, 2, 4, 8 and 16 to see the development of the panels.

The remaining settings are kept the same for both starting grids.

## Algorithm

The surface is generated using a sine function to create a heightmap. The XY points are lifted along the Z-axis, and a NURBS surface is created through the points.

The surface is then divided into quad panels. The fit of each panel is measured as the distance between its area centroid and the closest point on the reference surface.

### Pseudo-code

    build_surface:
        Create a regular XY grid using NumPy
        Calculate the height using a sine function
        Lift the points along Z
        Create the NURBS reference surface

    build_layout:
        Evaluate the surface at the UV values
        Create a quad from each set of four corners
        Calculate the area and centroid of each panel
        Measure the gap to the reference surface

    score_strip:
        Calculate the excess gap for each panel
        Multiply the excess gap by the panel area
        Add the values for the whole strip

    insert_division:
        Compare all U and V strip scores
        Select the strip with the highest score
        Insert the midpoint of the selected UV interval

    Refinement loop:
        Build the starting layout
        Check the panel gaps
        Insert one grid line
        Rebuild the panels and calculate the new gaps
        Repeat until the tolerance or pass limit is reached

### Strip-scoring rule

The scoring rule is:

`Score = sum(area × max(0, gap - fit_tolerance))`

Panels with a gap below or equal to the tolerance contribute zero to the score. The rule prioritises strips with large panels and large gaps.

If two strips have the same score, the first one checked is selected. U strips are checked before V strips.

### Example of a strip decision

The following example is taken from the first pass of the 1 × 1 starting grid.

The panel area is 2400, the measured gap is 2.0000, and the fit tolerance is 0.100.

| Strip | Area | Gap | Excess gap | Score |
| --- | ---: | ---: | ---: | ---: |
| U 0 | 2400 | 2.0000 | 1.9000 | 4560 |
| V 0 | 2400 | 2.0000 | 1.9000 | 4560 |

Both strips have the same score. U 0 is selected because the U strips are checked first.

The midpoint of the selected interval is 0.5.

Before refinement:

    U = [0, 1]
    V = [0, 1]

After refinement:

    U = [0, 0.5, 1]
    V = [0, 1]

The new grid contains two panels instead of one.

## Settings

| Setting | Value |
| --- | --- |
| Height field | height_scale × sin(πU) × sin(πV) |
| Height scale | 2.0 |
| XY footprint | 60 × 40 |
| Source point spacing | 1.0 |
| Source point count | 61 × 41 = 2501 |
| Starting grids | 1 × 1 and 3 × 2 |
| Fit tolerance | 0.100 |
| Gradient bounds | 0–0.500 |
| Strip ranking | Area × excess gap |
| Tie-break | First strip checked, U before V |

## Comparison

The two starting grids are compared using the same reference surface, fit tolerance, colour scale and viewpoint.

Red represents larger gaps, while green represents smaller gaps.

The largest sampled gap refers to the largest measured centroid-to-surface distance among the panels. It does not represent the maximum distance across the entire panel surface.

### Starting grid: 1 × 1

| Pass 0 | Pass 2 |
| --- | --- |
| ![1x1 Pass 0](images/1x1_pass_0.png) | ![1x1 Pass 2](images/1x1_pass_2.png) |

| Pass 4 | Pass 8 |
| --- | --- |
| ![1x1 Pass 4](images/1x1_pass_4.png) | ![1x1 Pass 8](images/1x1_pass_8.png) |

**Pass limit 16 – Final layout**

![1x1 Final layout](images/1x1_pass_16.png)

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 1 | 1 | 2.0000 |
| 2 | 2 | 4 | 4 | 0.4981 |
| 4 | 4 | 8 | 8 | 0.4506 |
| 8 | 8 | 24 | 12 | 0.1703 |
| 16 | 10 | 36 | 0 | 0.0734 |

The starting layout consists of one flat panel with a large gap to the reference surface.

At pass 2, the surface is divided into four panels. The gap decreases, but all four panels are still above the tolerance.

At pass 4, the outer panels have smaller gaps, while the panels around the middle still have larger gaps.

At pass 8, most of the outer areas are green, but some gaps remain around the middle.

The refinement stops after 10 passes because all 36 panels meet the fit tolerance.

### Starting grid: 3 × 2

| Pass 0 | Pass 2 |
| --- | --- |
| ![3x2 Pass 0](images/3x2_pass_0.png) | ![3x2 Pass 2](images/3x2_pass_2.png) |

| Pass 4 | Pass 8 |
| --- | --- |
| ![3x2 Pass 4](images/3x2_pass_4.png) | ![3x2 Pass 8](images/3x2_pass_8.png) |

| Pass limit | Passes completed | Quad count | Panels over tolerance | Largest sampled gap |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 6 | 6 | 0.5451 |
| 2 | 2 | 12 | 8 | 0.4305 |
| 4 | 4 | 20 | 8 | 0.1922 |
| 8 | 7 | 36 | 0 | 0.1000 |
| 16 | 7 | 36 | 0 | 0.1000 |

The 3 × 2 grid starts with six panels and a smaller gap than the 1 × 1 grid.

At pass 2, the new divisions reduce the gaps in some areas, while larger gaps remain in the panels that need further refinement.

At pass 4, the additional grid lines improve the fit, reducing the largest sampled gap to 0.1922. However, eight panels are still above the tolerance.

The refinement stops after seven passes because all panels meet the tolerance. The result is therefore the same for pass limits 8 and 16.

### Final comparison

| Starting grid | Passes completed | Final quad count | Largest sampled gap |
| --- | ---: | ---: | ---: |
| 1 × 1 | 10 | 36 | 0.0734 |
| 3 × 2 | 7 | 36 | 0.1000 |

The 3 × 2 grid reaches the tolerance in fewer passes because it starts with more panels.

During refinement, the number of panels over tolerance can increase even when the largest sampled gap decreases. This is because each new grid line creates additional panels.

Both starting grids end with 36 panels, but the grid lines are placed differently.

I would keep the final layout from the 1 × 1 starting grid because it achieves a smaller sampled gap with the same number of panels.

## Development Record

- **Prediction:** I expected the largest gaps to appear near the centre of the surface, where the height is greatest. I also expected the gaps to decrease as more grid lines were added.

- **Revision:** I simplified the height field to a single sine-based shape. This made it easier to understand the surface geometry and observe how the adaptive grid lines improved the panel fit.

- **Checks:** The expected height at the centre of the reference surface is 2.0. The output showed a height of 2.0 at the point (30, 20, 2). The 3 × 2 starting grid produced six panels at pass 0, as expected. I also checked the first strip decision for the 1 × 1 grid. The new U value was 0.5, and the grid kept its original endpoints and remained sorted.

- **Conclusion:** Both starting grids meet the fit tolerance. The results show that the starting grid affects the placement of new lines and the number of passes needed. The 1 × 1 layout gives a smaller final sampled gap with the same number of panels.

## AI Assistance Record

### Tools and Scope

I used ChatGPT for guidance in understanding the assignment, working with Grasshopper and structuring the README.

### Selected Interactions

**Interaction 1 – Results and documentation**

- **Request and response:** I asked for help understanding the strip scores, sampled gaps and refinement process.
- **Contribution:** Explanations of the results and assistance with the README.
- **Decision:** I used the results from my own tests.
- **Check and learning:** I compared the different starting grids and checked how the gaps decreased during refinement.

## References

- **Python for CAD Applications**:
  - Rhino.Python Guides
  - RhinoScriptSyntax Documentation

- **Grasshopper and GhPython**:
  - Grasshopper Primer

- **Mathematical Functions and Array Operations**:
  - NumPy Mathematical Functions
  - NumPy Array Indexing