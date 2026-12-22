#! python 3
#r: numpy
"""Heightmap to Surface. Paste into a Grasshopper Python 3 Script component.

Inputs: width, depth, uv_spacing, height_scale.
Outputs: surface and lifted_points. Keep out for messages.
"""

from math import ceil
import numpy as np
import rhinoscriptsyntax as rs

def build_surface(width, depth, uv_spacing, height_scale):
    """Generate the height field, lift the XY grid, and interpolate a surface.

    Inputs: footprint dimensions, source point spacing in model units, and
    height scale. Return one dictionary with 'surface' (the NURBS surface ID)
    and 'lifted_points' (the Rhino point IDs for the lifted grid).
    """
    nu = max(4, ceil(width / uv_spacing) + 1)
    nv = max(4, ceil(depth / uv_spacing) + 1)
    U, V = np.meshgrid(np.linspace(0, 1, nu),
                       np.linspace(0, 1, nv), indexing="xy")
    H = height_scale * np.sin(np.pi * U) * np.sin(np.pi * V)
    grid = np.stack((width * U, depth * V, H), axis=-1)

    ordered = []
    for i in range(nu):
        for j in range(nv):
            ordered.append(tuple(map(float, grid[j, i])))

    roof = rs.AddSrfPtGrid((nu, nv), ordered, degree=(3, 3))
    points = []
    for point in ordered:
        points.append(rs.AddPoint(point))

    i = nu // 2
    j = nv // 2
    print("Height:", H[j, i])
    print("XYZ:", grid[j, i])
    return {"surface": roof, "lifted_points": points}

surface, lifted_points = None, []
try:
    result = build_surface(width, depth, uv_spacing, height_scale)
except NotImplementedError as error:
    print(error)
else:
    surface = result["surface"]
    lifted_points = result["lifted_points"]

