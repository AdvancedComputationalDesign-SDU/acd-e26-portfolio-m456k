# Assignment 2: Fractal Generation Documentation

**A recursive tree that grows toward light and is cut by a wall**

## Table of Contents

- [Pseudo-Code](#pseudo-code)
- [Technical Explanation](#technical-explanation)
- [Geometric Influences](#geometric-influences)
- [Parameters & Seeds](#parameters--seeds)
- [Appearance Mapping](#appearance-mapping)
- [Experiments](#experiments)
- [Challenges and Solutions](#challenges-and-solutions)
- [Development Record](#development-record)
- [AI Assistance Record](#ai-assistance-record)
- [References](#references)

---

## Pseudo-Code

A symmetric binary tree grows from one root. Influence A bends the branches toward a light source. Influence B removes branches that come too close to a wall. The wall stands between the tree and the light, so the two influences can interact.

Coordinates are planar (x, y). Angles are in degrees, counterclockwise from +x. Each branch is stored as a Shapely `LineString` with its depth.

| Function | Inputs | Return |
| --- | --- | --- |
| `generate_fractal` | Start point, angle, length, depth, params, scene, rng | List of `{"geometry", "depth"}` records, `[]` if nothing is made |
| `growth_rule` | Start point, angle, length, depth, params, scene | `(angle, length)`, unchanged when A is off |
| `accept_segment` | Segment, depth, params, scene | `True` = keep, `False` = reject, always `True` when B is off |

```text
generate_fractal(start, angle, length, depth):
    if depth > max_depth or length < min_length:
        return []

    angle, length = growth_rule(...)              # influence A
    tip = endpoint(start, angle, length)
    segment = LineString(start, tip)

    if not accept_segment(segment, ...):          # influence B
        return []                                 # branch and everything above it removed

    records = [segment, depth]
    if depth == max_depth:
        return records

    for turn in (+25°, -25°):
        wobble = rng.uniform(-jitter, +jitter)
        records += generate_fractal(tip, angle + turn + wobble,
                                    length * 0.7, depth + 1)
    return records

growth_rule:
    if A is off: return angle, length
    bearing = direction from start to attractor
    turn = shortest turn from angle to bearing
    return angle + strength * turn, length

accept_segment:
    if B is off: return True
    return not touching the wall and distance to wall >= clearance

main:
    for each case (baseline, A only, B only, A + B):
        set the two switches, run, save PNG + JSON
```

The four cases differ only in `influence_a_on` and `influence_b_on`. Seed, settings, scene and view stay the same.

---

## Technical Explanation

The baseline is adapted from the recursive tree in Lecture 7 (±28°, scale 0.72). The turn was changed to ±25° and the scale to 0.70 to make the crown narrower, so it reaches the wall and the light.

One call makes one branch and then calls itself twice from the tip. Each new branch gets:
- the tip of the previous branch as its start point,
- the previous angle ± 25°,
- the previous length × 0.7,
- depth + 1.

The recursion stops when the depth passes `max_depth = 7` or the length falls below `min_length = 1.0`. At depth 7 the branch is kept but no new branches grow. Without pruning, the tree has 2⁸ − 1 = 255 segments. Each call returns its own branch plus everything that grew from it, so no global list is needed.

A random wobble between −`angle_jitter` and +`angle_jitter` is added to each turn with `rng.uniform`. For the four comparison images the jitter is 0.0, because a removed branch skips its random draws and would shift the randomness of all later branches. The randomness is shown in a separate check instead.

---

## Geometric Influences

**Influence A – attraction (`growth_rule`).**
The angle from the start of the branch to the attractor `Point(60, 120)` is found with `atan2`. The shortest turn toward it is `(bearing − angle + 180) % 360 − 180`, and 25 % of that turn is applied. The length stays the same. This changes direction only, never the number of branches.
Expected result at the root: 90° → 83.4°.
Based on `attraction_heading()` from Lecture 7.

**Influence B – wall (`accept_segment`).**
A branch is kept only if it does not touch the wall `box(22, 70, 34, 95)` and stays at least 1.0 away from it (`intersects` and `distance`). The whole line is tested, not only its end point, since a line can cross a box with both ends outside. A rejected branch is not drawn, and nothing grows from it.
Based on the clearance rule from Lecture 6.

**Together.** A changes *where* the tree grows. B decides *if* it can grow there. Since the wall stands between the root and the light, A pulls branches into the wall and B removes them.

---

## Parameters & Seeds

| Figure | Axiom/Init | Depth | Angle Δ | Length L | Scale s | Active influences | Seed | Notes |
|---|---|---:|---:|---:|---:|---|---|---|
| Baseline | (0, 0), 90° | 7 | ±25° | 40 | 0.70 | None | 26 | 255 segments |
| A only | (0, 0), 90° | 7 | ±25° | 40 | 0.70 | A | 26 | 255 segments |
| B only | (0, 0), 90° | 7 | ±25° | 40 | 0.70 | B | 26 | 192 segments |
| A + B | (0, 0), 90° | 7 | ±25° | 40 | 0.70 | A and B | 26 | 98 segments |

Shared: `min_length = 1.0`, `angle_jitter = 0.0`, `attraction_strength = 0.25`, `wall_clearance = 1.0`, view x −100…100, y −5…145.
Each image has a matching JSON file in `images/` with the full settings.

---

## Appearance Mapping

- **Width = depth.** `5 − 0.6 × depth`: the trunk is 5.0 and the tips 0.8. This shows the hierarchy of the tree.
- **Colour = distance to the light.** Under 60 units green, 60–100 olive, over 100 brown. Parts near the light look like leaves, parts far away look like wood.
- **Why distance and not depth.** Width already shows depth. Distance to the light makes influence A visible: when A is on, the brown band disappears.
- **Scene.** The wall (salmon rectangle) and the light (orange star) are drawn in all four images, since the scene is the same.

---

## Experiments

**Predictions (before running):**
- A only: the crown leans toward the light; still 255 segments.
- B only: branches near the wall disappear; left side unchanged.
- A + B: more branches are pulled into the wall, so more are removed than with B alone.

![Baseline](images/baseline.png)
*Figure 1 – Baseline: symmetric tree, 255 segments. The wall and light have no effect.*

![A only](images/A_only.png)
*Figure 2 – A only: the crown leans toward the light. Still 255 segments. No brown, since every branch is now within 100 units of the light.*

![B only](images/B_only.png)
*Figure 3 – B only: branches at the wall are removed with everything above them. 192 segments.*

![A + B](images/combined.png)
*Figure 4 – A + B: the light pulls the right side into the wall, where it is cut early. 98 segments.*

**Result.** All predictions held. The baseline has 255 segments, B only 192 and A + B 98, so the combination removes far more branches than the wall alone. Attraction removes nothing by itself, but it moves the tree into the wall.

**Sensitivity.** The attraction strength controls how strongly branches turn toward the light. I selected 0.25 because it produces a visible effect while keeping the tree readable.

---

## Challenges and Solutions

- **Randomness vs. fair comparison.** Pruning shifts the random draws. → Jitter 0.0 for the four images, separate repeatability check.

---

## Development Record

**Intention.** To see how a direction-changing influence and a removing influence affect the same tree, and whether they interact. Starting point: the Lecture 7 tree and attraction formula, and the Lecture 6 clearance rule. Own decisions: ±25°, scale 0.70, depth 7, length stop 1.0, the wall between the tree and the light, strength 0.25, clearance 1.0.

**Revision.** A random wobble was added to the turn of each new branch, because the brief asks for bounded randomness with a fixed seed.

Before:
```python
branch_records = generate_fractal(
    tip, angle + turn, length * params["length_scale"],
    depth + 1, params, scene, rng)
```

After:
```python
wobble = rng.uniform(-params["angle_jitter"], params["angle_jitter"])
branch_records = generate_fractal(
    tip, angle + turn + wobble, length * params["length_scale"],
    depth + 1, params, scene, rng)
```

With `angle_jitter = 4.0` the tree becomes slightly uneven, but the same seed always gives the same tree. With `angle_jitter = 0.0` the original symmetric tree returns, which is used for the four comparison images.

**Checks.**

| Check | Expected | Observed |
|---|---|---|
| Depth 0, 1, 2 | 1, 3, 7 segments | 1, 3, 7 (depth 7: 255) |
| Attraction on | Crown leans toward the light, count unchanged | Leans right, 255 |
| Both switches off | Same tree as before the hooks | 255, same shape |
| Wall | Branches near wall removed | 192, left side unchanged |
| Seed 26 twice, seed 27 (jitter 4°) | Same tree / different tree | Same tree / different tree |

The segment counts are printed by the code and stored in the JSON files.

**Conclusion.** A alone moves the tree, B alone removes a small part, and together they remove far more. Final settings: strength 0.25, clearance 1.0.

**Learning and limits.** A recursive call returns a whole sub-tree, so one rejection near the root removes many segments. A seed alone does not keep a comparison fair when branches are pruned. The attraction only steers; it does not avoid the wall, so a repelling rule would be needed for that.


## AI Assistance Record

**Tool:** ChatGPT (OpenAI)

**Used for:** Understanding the assignment brief and starter code, planning my approach, troubleshooting issues, and checking my work throughout the process with screenshots. I also used AI to understand Git commits, as I had not used them properly in the previous assignment.

### 1. Recursive Baseline

**Prompt:** "How can I use an attractor to make the branches of my recursive tree grow toward a light source?"

**AI assistance:** Helped me understand how to calculate the direction toward an attractor and use it to influence branch growth.

### 2. Appearance Mapping

**Prompt:** "How do I do the appearance mapping? My idea was to go from green to darker green and brown as the distance from the attractor increases."

**AI assistance:** Helped me understand how to map colours based on distance from the attractor and create a gradual transition between green, dark green, and brown.

### 3. Image Generation and Saving

**Prompt:** "Why am I only getting one image? How can I make my code generate and save multiple images?"

**AI assistance:** Helped me troubleshoot why my code was only producing one image and explained how to generate and save multiple outputs.

---

## References

- Lecture 6 – Functions and Planar Geometry (ACD E26, SDU)
- Lecture 7 – Recursion in Computational Design (ACD E26, SDU)
- Assignment 2 starter code and BRIEF.md (ACD E26, SDU)
- ChatGPT (OpenAI), see AI Assistance Record