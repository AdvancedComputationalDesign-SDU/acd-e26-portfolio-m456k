"""Assignment 2: Recursive Spatial Systems with Shapely.

This is a function scaffold, not a completed recursive generator.
TODO: design the baseline, stopping and branching rules in generate_fractal(),
then implement two spatial influences in growth_rule() and/or accept_segment().
Setup, endpoint calculation, seeded run creation and drawing are supplied.

Coordinates are planar (x, y), headings are degrees counterclockwise from +x,
and depth counts upward: max_depth=0 includes the root segment.
Each record contains a Shapely LineString and its recursion depth.
"""

from pathlib import Path
import json
import math
import random

import matplotlib.pyplot as plt
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, box


def growth_rule(start_point, angle, length, depth, params, scene):
    """Return (angle, length) after reading the local environment.

    Inputs: start_point (XY), angle (degrees), length (units), depth (integer),
    params (your settings) and scene (your named Shapely reference geometries).
    Return: two finite numbers. If unused, return (angle, length) unchanged.

    TODO: Choose a spatial query and how its result changes growth.
    You may implement either or both influences here or use accept_segment().
    """
    # Influence A (attraction)switched off: direction and length stay the same
    if not params["influence_a_on"]:
        return angle, length

    # Direction from the start of this branch to the attractor (the light)
    target = scene["attractor"]
    dx = target.x - start_point[0]
    dy = target.y - start_point[1]
    if dx == 0 and dy == 0:
        return angle, length
    bearing = math.degrees(math.atan2(dy, dx))

    # Shortest turn toward the light, between -180 and +180 degrees
    turn = (bearing - angle + 180) % 360 - 180
    return angle + params["attraction_strength"] * turn, length


def accept_segment(candidate, depth, params, scene):
    """Return True to keep this candidate segment.

    Inputs: candidate (LineString), depth (integer), params (your settings)
    and scene (your named Shapely reference geometries).
    Return: a Boolean. If unused, explicitly return True.

    TODO: Decide whether a spatial rule should accept or reject the candidate.
    Explain what rejection means for subsequent growth in your generator.
    """
    # Wall (influence B) switched off: Every branch is kept.
    if not params["influence_b_on"]:
        return True

    # Keep the branch only if it does not touch or cross the wall
    # and stays at least the clearance distance away from it
    wall = scene["wall"]
    return (not candidate.intersects(wall)
            and candidate.distance(wall) >= params["wall_clearance"])


def endpoint(start_point, angle, length):
    """Return an XY tuple using Shapely rotation and translation (degrees)."""
    step = rotate(Point(length, 0), angle, origin=(0, 0))
    return translate(step, xoff=start_point[0], yoff=start_point[1]).coords[0]


def generate_fractal(start_point, angle, length, depth, params, scene, rng):
    """Return a NEW list of generated segment/depth records.

    Inputs
    ------
    start_point : XY coordinate tuple
    angle : heading in degrees counterclockwise from +x
    length : current nominal segment length
    depth : current level, starting at 0; max_depth is inclusive
    params : settings dictionary, including your rule/influence controls
    scene : dictionary of reference Shapely geometry
    rng : local random.Random instance, shared within this run

    Return
    ------
    list of dicts: {"geometry": a Shapely LineString, "depth": an integer}
    Return [] when this call produces no accepted geometry.

    TODO: Design your baseline, stopping conditions, branching and state transfer.
    Connect two distinguishable spatial influences with independent on/off controls.
    Do not draw here or use a shared global output list.
    """
    # Base case: stop if we went past max depth or the branch got too short
    if depth > params["max_depth"] or length < params["min_length"]:
        return []

    # Influence A: may change the direction and length before the branch is made
    angle, length = growth_rule(start_point, angle, length, depth, params, scene)

    # Make this branch as a line from start to tip
    tip = endpoint(start_point, angle, length)
    segment = LineString([start_point, tip])

    # Influence B: a rejected branch is dropped, together with all branches that would grow from it
    if not accept_segment(segment, depth, params, scene):
        return []

    records = [{"geometry": segment, "depth": depth}]

    # Last level: keep this branch but don't grow any new branches
    if depth == params["max_depth"]:
        return records

    # Grow two new branches from the tip, one turning left and one turning right
    for turn in (params["angle_delta"], -params["angle_delta"]):
        # Small random wobble on the turn, kept between -angle_jitter and +angle_jitter
        wobble = rng.uniform(-params["angle_jitter"], params["angle_jitter"])
        branch_records = generate_fractal(
            tip, angle + turn + wobble, length * params["length_scale"],
            depth + 1, params, scene, rng)
        records.extend(branch_records)

    # Send back this branch plus everything that grew from it
    return records


def build_design(params, scene):
    """Start a fresh reproducible run; importing this file does not run it."""
    if type(params["max_depth"]) is not int or not 0 <= params["max_depth"] <= 10:
        raise ValueError("Use integer max_depth from 0 to 10 (start small).")
    if not all(math.isfinite(params[key]) for key in ("angle", "length")):
        raise ValueError("Initial angle and length must be finite.")
    if len(params["start_point"]) != 2 or not all(
            math.isfinite(value) for value in params["start_point"]):
        raise ValueError("start_point must contain two finite coordinates.")
    if params["length"] <= 0:
        raise ValueError("Use a positive initial length.")
    rng = random.Random(params["seed"])
    return generate_fractal(params["start_point"], params["angle"],
                            params["length"], 0, params, scene, rng)


def draw_result(ax, records, scene):
    """Draw segment records on ax; scene holds your references. Return None."""
    attractor = scene["attractor"]

    for record in records:
        segment = record["geometry"]
        x, y = segment.xy

        # Width shows depth: the trunk (depth 0) is 5 thick, each level 0.6 thinner
        width = 5 - 0.6 * record["depth"]

        # Colour shows distance to the light: close = green, middle = olive, far = brown
        distance = segment.distance(attractor)
        if distance < 60:
            colour = "limegreen"
        elif distance < 100:
            colour = "olivedrab"
        else:
            colour = "saddlebrown"

        ax.plot(x, y, color=colour, linewidth=width)

    # Draw the wall and the light, so it is clear what the branches react to
    wall_x, wall_y = scene["wall"].exterior.xy
    ax.fill(wall_x, wall_y, color="salmon", alpha=0.4)
    ax.scatter([attractor.x], [attractor.y], marker="*", s=250, color="orange")

    # Same view in every image, so the four cases can be compared
    ax.set_xlim(-100, 100)
    ax.set_ylim(-5, 145)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")


def main():
    params = {
        "start_point": (0.0, 0.0),
        "angle": 90.0,
        "length": 40.0,
        "max_depth": 7,
        "seed": 26,
        "influence_a_on": False,
        "influence_b_on": False,
        "angle_delta": 25.0,     #generation rules
        "length_scale": 0.7,     
        "min_length": 1.0,
        "angle_jitter": 0.0,  
        "attraction_strength": 0.25,   # 0 = no pull, 1= branch turns fully toward the light 
        "wall_clearance": 1.0,         # branches must stay at least this far from the wall
    }      
    scene = {
        "attractor": Point(60.0, 120.0),        # light, the branches grow toward
        "wall": box(22.0, 70.0, 34.0, 95.0),    # obstacle: min x, min y, max x, max y
    }    
    try:
        records = build_design(params, scene)
    except NotImplementedError as error:
        print(error)
        print("Complete the generating TODOs before exporting the four study cases.")
        return None
    fig, ax = plt.subplots(figsize=(6, 6))
    draw_result(ax, records, scene)
    output_dir = Path(__file__).resolve().parent / "images"
    output_dir.mkdir(exist_ok=True)
    # These paths are overwritten on each run. Change both filenames per case,
    # or rename the exported PNG/JSON pair before running the next comparison.
    fig.savefig(output_dir / "baseline.png", dpi=300,
                bbox_inches="tight", pad_inches=0)
    metadata = {
        "parameters": params,
        "scene_wkt": {name: geometry.wkt for name, geometry in scene.items()},
        "segments": len(records),
        "status": "Recursive tree; attraction (A) and wall (B) switches are recorded in parameters.",
    }
    (output_dir / "baseline.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(metadata)
    plt.show()
    plt.close(fig)


if __name__ == "__main__":
    main()
