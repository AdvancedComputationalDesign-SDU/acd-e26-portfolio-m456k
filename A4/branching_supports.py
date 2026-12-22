#! python 3
# Generate Supports | Grasshopper Python 3
#
# Suggested inputs
#   surface            — the reference roof.
#   roots              — one or more points where supports begin.
#   length, angle, max_depth, seed — example controls for recursive 3D growth.
#   program_volumes    — optional 3D regions such as a clear entrance or passage.
#   attachment_targets — optional panel-edge curves or shared vertex points.
# Outputs
#   support_curves     — the 3D branches that make up the supports.
#   contact_points     — terminal points with verified contact on the chosen geometry.
#
# TODO Design the recursive growth of your 3D supports and decide where each branch stops.
# Consider how attraction or repulsion could serve the space beneath the canopy.

"""Recursive 3D supports (adapted from A02).

Inputs: surface, roots, length, angle, max_depth, seed, attachment_targets.
Outputs: support_curves, contact_points and support_pipes. Keep out for messages.
"""

import random
import rhinoscriptsyntax as rs


def nearest(point, points):
    """Return the point in the list that is closest to point."""
    best = points[0]
    for other in points:
        if rs.Distance(point, other) < rs.Distance(point, best):
            best = other
    return best


class Branch:
    """One branch of a support tree with its start, heading, length and depth."""
    
    def __init__(self, start, heading, length, depth):
        self.start = start
        self.heading = heading
        self.length = length
        self.depth = depth
        self.target = None
        self.gap = None

    def tip(self):
        """Return the end point: start + heading * length."""
        return (self.start[0] + self.heading[0] * self.length,
                self.start[1] + self.heading[1] * self.length,
                self.start[2] + self.heading[2] * self.length)

    def children(self, params, rng):
        """Make two new branches, one turned +angle and one turned -angle.

        The branches turn in x on even depths and in y on odd depths.
        """
        if self.depth % 2 == 0:
            axis = (0, 1, 0)
        else:
            axis = (1, 0, 0)
        branches = []
        for turn in (params["angle_delta"], -params["angle_delta"]):
            wobble = rng.uniform(-params["angle_jitter"], params["angle_jitter"])
            heading = rs.VectorRotate(self.heading, turn + wobble, axis)
            branches.append(Branch(self.tip(), heading,
                                   self.length * params["length_scale"], self.depth + 1))
        return branches

    def attach(self, targets, reach, tolerance):
        """Connect the last branch to the closest free corner.

        Return the line if the corner is close enough, otherwise return None.
        """
        if not targets:
            return None
        target = nearest(self.start, targets)
        if rs.Distance(self.start, target) > reach:
            return None
        line = rs.AddLine(self.start, target)
        self.gap = rs.Distance(rs.CurveEndPoint(line), target)
        if self.gap > tolerance:
            return None
        self.target = target
        targets.remove(target)  # each corner holds at most one branch
        return line

    def __repr__(self):
        start = [round(value, 2) for value in self.start]
        target = [round(value, 2) for value in self.target]
        return f"Branch(depth={self.depth}, start={start}, target={target}, gap={self.gap})"


def generate_fractal(branch, params, targets, rng):
    """Grow the tree from this branch.

    Return the lines with their depth (as in A02) and the last branches that touch the roof.
    """
    # Stop rule: at max_depth the branch attaches to a corner or misses
    if branch.depth == params["max_depth"]:
        line = branch.attach(targets, params["reach"], params["tolerance"])
        if line is None:
            return [], []
        return [{"geometry": line, "depth": branch.depth}], [branch]

    records, attached = [], []
    for child in branch.children(params, rng):
        child_records, child_attached = generate_fractal(child, params, targets, rng)
        records.extend(child_records)
        attached.extend(child_attached)

    # Pruning: keep this branch only if a branch above it made contact
    if not attached:
        return [], []
    records.insert(0, {"geometry": rs.AddLine(branch.start, branch.tip()),
                       "depth": branch.depth})
    return records, attached


params = {
    "angle_delta": angle,
    "length_scale": 0.7,   # as in A02
    "max_depth": int(max_depth),
    "angle_jitter": 4.0,   # degrees, as in A02
    "reach": 4.0,          # longest last branch allowed to attach
    "tolerance": 0.01,     # largest accepted endpoint gap in model units
    "radii": [0.25, 0.18, 0.12, 0.08, 0.06],  # pipe radius for depth 0, 1, 2, ...
}

# The corners arrive as point IDs, so read their XYZ coordinates first
free_targets = [rs.PointCoordinates(target) for target in attachment_targets]
records, attached = [], []

for root in roots:
    rng = random.Random(int(seed))  # the same seed for every tree, so the trees match
    trunk = Branch((root[0], root[1], root[2]), (0, 0, 1), length, 0)
    tree_records, tree_attached = generate_fractal(trunk, params, free_targets, rng)
    records.extend(tree_records)
    attached.extend(tree_attached)

support_curves = [record["geometry"] for record in records]
contact_points = [rs.AddPoint(branch.target) for branch in attached]

# Thickness: the pipe radius is read from the list by depth
support_pipes = []
for record in records:
    radius = params["radii"][record["depth"]]
    support_pipes.extend(rs.AddPipe(record["geometry"], 0, radius, cap=1))

possible = len(roots) * 2 ** int(max_depth)
print(f"Branches: {len(support_curves)} | Contacts: {len(attached)} of {possible}")

# Trace one instance: its state and the decision of attach()
if attached:
    traced = attached[0]
    print("Traced instance:", traced)
    print(f"Gap {traced.gap:.6f} <= tolerance {params['tolerance']} -> contact")
    u, v = rs.SurfaceClosestPoint(surface, traced.target)
    roof_point = rs.EvaluateSurface(surface, u, v)
    print(f"Target distance to roof: {rs.Distance(traced.target, roof_point):.6f}")
