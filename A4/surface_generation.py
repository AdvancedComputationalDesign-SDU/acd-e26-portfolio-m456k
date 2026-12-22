#! python 3
#r: numpy
# Generate Surface | Grasshopper Python 3
#
# Suggested inputs from A3
#   width, depth  — canopy footprint in model units.
#   uv_spacing    — spacing of the source XY grid in model units.
#   height_scale  — vertical scale for your heightmap values.
# Outputs
#   surface       — one NURBS reference surface for the canopy.
#   lifted_points — optional points for checking elevations.
#
# TODO Generate a heightmap and use it to shape your canopy surface.
# Choose how field values map to elevations and check one known point.


"""Heightmap to Surface (adapted from A03).

Inputs: width, depth, uv_spacing, height_scale, base_height.
Outputs: surface and lifted_points. Keep out for messages.
"""

from math import ceil
import numpy as np
import rhinoscriptsyntax as rs

def build_surface(width, depth, uv_spacing, height_scale, base_height):
    """Generate the height field, lift the XY grid, and interpolate a surface.

    Inputs: footprint dimensions, source point spacing in model units,
    height scale, and the base height of the roof edges in model units.
    Return one dictionary with 'surface' (the NURBS surface ID)
    and 'lifted_points' (the Rhino point IDs for the lifted grid).
    """
    nu = max(4, ceil(width / uv_spacing) + 1)
    nv = max(4, ceil(depth / uv_spacing) + 1)
    U, V = np.meshgrid(np.linspace(0, 1, nu),
                       np.linspace(0, 1, nv), indexing="xy")
    H = height_scale * np.sin(np.pi * U) * np.sin(np.pi * V)
    # The roof edges are raised by base_height so people can walk below
    grid = np.stack((width * U, depth * V, base_height + H), axis=-1)

    ordered = []
    for i in range(nu):
        for j in range(nv):
            ordered.append(tuple(map(float, grid[j, i])))

    roof = rs.AddSrfPtGrid((nu, nv), ordered, degree=(3, 3))
    points = []
    for point in ordered:
        points.append(rs.AddPoint(point))

    # Check one sample: expected Z = base_height + H at the centre point
    i = nu // 2
    j = nv // 2
    print("Height:", H[j, i])
    print("Expected Z:", base_height + H[j, i])
    print("XYZ:", grid[j, i])
    return {"surface": roof, "lifted_points": points}

surface, lifted_points = None, []
try:
    result = build_surface(width, depth, uv_spacing, height_scale, base_height)
except NotImplementedError as error:
    print(error)
else:
    surface = result["surface"]
    lifted_points = result["lifted_points"]