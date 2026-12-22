#! python 3
# Generate Panels | Grasshopper Python 3
#
# Suggested inputs from A3
#   surface            — the reference roof to panelize.
#   u_count, v_count   — starting panel counts in the two surface directions.
#   pass_limit, fit_tolerance — controls if you reuse A3 refinement.
# Optional input when support locations guide the layout
#   contact_points     — verified support ends you want the layout to respond to.
# Outputs
#   panel_surfaces     — the panels of the final layout.
#   panel_errors       — optional panel-fit measurements in model units.
#   attachment_targets — optional panel-edge curves or shared vertex points for supports.
#
# TODO Panelize your canopy surface and choose which geometry to share.


"""Surface to Panels. Paste into a Grasshopper Python 3 Script component.

Inputs: surface, u_count, v_count, pass_limit, fit_tolerance.
Outputs: panel_surfaces and panel_errors. Keep out for the summary.
"""

import rhinoscriptsyntax as rs

def build_layout(surface_id, grid):
    """Sample the reference surface, build the quad panels, and measure fit.

    Inputs: the reference surface ID and a grid with sorted 'u' and 'v' lists.
    Return: {'grid': grid, 'panels': panels}. Each panel record has 'i', 'j',
    'surface_id', 'area', and 'gap'. Here i and j locate the U and V intervals,
    area is the panel surface area, and gap is the sampled fit distance.
    """
    points = []
    for v in grid["v"]:
        row = []
        for u in grid["u"]:
            actual_u, actual_v = rs.SurfaceParameter(surface_id, (u, v))
            row.append(rs.EvaluateSurface(surface_id, actual_u, actual_v))
        points.append(row)

    panels = []
    for j in range(len(grid["v"]) - 1):
        for i in range(len(grid["u"]) - 1):
            corners = [points[j][i], points[j][i + 1],
                       points[j + 1][i + 1], points[j + 1][i]]
            panel_id = rs.AddSrfPt(corners)
            area = rs.SurfaceArea(panel_id)[0]
            centroid = rs.SurfaceAreaCentroid(panel_id)[0]
            u, v = rs.SurfaceClosestPoint(surface_id, centroid)
            closest = rs.EvaluateSurface(surface_id, u, v)
            gap = rs.Distance(centroid, closest)
            panels.append({"i": i, "j": j, "surface_id": panel_id,
                           "area": area, "gap": gap})
    return {"grid": grid, "panels": panels, "points": points}


def score_strip(panels, fit_tolerance):
    """Return one score from a strip's panel gaps, areas, and fit tolerance.

    A higher score means the strip should be refined first.
    """
    score = 0
    for panel in panels:
        score += panel["area"] * max(0, panel["gap"] - fit_tolerance)
    return score


def insert_division(layout, fit_tolerance):
    """Group panels by U and V interval and choose one strip using score_strip.

    Return a new grid with one value inserted in U or V, or None if there is
    no strip to refine. Keep existing values and endpoints.
    """
    grid = layout["grid"]
    best_score = 0
    best_direction = None
    best_index = None
    best_strip = []

    for direction in ["u", "v"]:
        if direction == "u":
            key = "i"
        else:
            key = "j"
        for index in range(len(grid[direction]) - 1):
            strip = []
            for panel in layout["panels"]:
                if panel[key] == index:
                    strip.append(panel)
            score = score_strip(strip, fit_tolerance)
            print(direction, index, "Score:", score)
            if score > best_score:
                best_score = score
                best_direction = direction
                best_index = index
                best_strip = strip

    if best_direction is None:
        return None

    new_grid = {"u": grid["u"].copy(), "v": grid["v"].copy()}
    values = new_grid[best_direction]
    midpoint = (values[best_index] + values[best_index + 1]) / 2
    values.insert(best_index + 1, midpoint)

    print("Winning strip:", best_direction, best_index)
    for panel in best_strip:
        print("Panel:", panel["i"], panel["j"],
              "Area:", panel["area"], "Gap:", panel["gap"])
    print("Inserted UV:", midpoint)
    print("New grid:", new_grid)
    return new_grid

panels_u, panels_v = int(u_count), int(v_count)
grid = {
    "u": [i / panels_u for i in range(panels_u + 1)],
    "v": [j / panels_v for j in range(panels_v + 1)],
}

panel_surfaces, panel_errors = [], []
passes_completed = 0

try:
    layout = build_layout(surface, grid)
    for _ in range(int(pass_limit)):
        if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):
            break
        new_grid = insert_division(layout, fit_tolerance)
        if new_grid is None:
            break
        layout = build_layout(surface, new_grid)
        passes_completed += 1
except NotImplementedError as error:
    print(error)
else:
    panel_surfaces = [panel["surface_id"] for panel in layout["panels"]]
    panel_errors = [panel["gap"] for panel in layout["panels"]]
    attachment_targets = [rs.AddPoint(p) for row in layout["points"] for p in row]
    over_tolerance = sum(gap > fit_tolerance for gap in panel_errors)
    print(f"Passes completed: {passes_completed}")
    print(f"Quads: {len(panel_surfaces)} | Over tolerance: {over_tolerance}")
    print(f"Largest sampled gap: {max(panel_errors):.4f}")