# Step 2: Subdividing Rows and Panels according to distance and area rules

#! python 3
#r: numpy

### Import NumPy for array math and rhinoscriptsyntax for Rhino geometry helpers
import numpy as np
import rhinoscriptsyntax as rs

## Find a 3D points on the "parametized surface"
def _eval_norm_uv(surface_id, u_norm, v_norm):                           
    uv_param = rs.SurfaceParameter(surface_id, (u_norm, v_norm))        # Get the matching UV on the surface
    return rs.EvaluateSurface(surface_id, uv_param[0], uv_param[1])     # Get the point on the surface


## Find the surface area of a panels 
def _surface_area_value(srf_id):                                       
    if srf_id is None: 
        return 0.0                                                      # Checking to see if panel exists
    return float(rs.SurfaceArea(srf_id)[0])                             # Get the panel area (it's a float)


## Find distance from panelcenter to clostest surface point
def _center_gap(surface_id, pts):  
    center_x = sum(p[0] for p in pts) / len(pts)  
    center_y = sum(p[1] for p in pts) / len(pts)  
    center_z = sum(p[2] for p in pts) / len(pts)                        # Average corners x, y and z coordinate
    center = (center_x, center_y, center_z)                             # Combining the values into one point

    closest_uv = rs.SurfaceClosestPoint(surface_id, center)             # Find the the closest point to panel center on the surface (u,v) 
    closest_pt = rs.EvaluateSurface(surface_id, closest_uv[0], closest_uv[1])  # Get the surface point at that spot
    return float(rs.Distance(center, closest_pt))                       # Get the distance from center to corrosponding clossest point


## Make panels same as UV grid on surface, and then calculate each panels "area" and "gap"
def build_layout(surface_id, grid):  
    u_values = sorted(float(u) for u in grid["u"])                      # Sort U grid divisions as floats
    v_values = sorted(float(v) for v in grid["v"])                      # Sort V grid divisions as floats
    panels = []  # Store panel data dictionaries here

    for j in range(len(v_values) - 1):                                  # Loop over V intervals
        v0, v1 = v_values[j], v_values[j + 1]                           # Row (V)'s min and max (bounds)
        for i in range(len(u_values) - 1):                              # Loop over U intervals 
            u0, u1 = u_values[i], u_values[i + 1]                       # Coloum (U)'s min and max (bounds)

            p1 = _eval_norm_uv(surface_id, u0, v0)                     # Bottom-left corner point
            p2 = _eval_norm_uv(surface_id, u1, v0)                     # Bottom-right corner point
            p3 = _eval_norm_uv(surface_id, u1, v1)                     # Top-right corner point
            p4 = _eval_norm_uv(surface_id, u0, v1)                     # Top-left corner point

            panel_points = [p1, p2, p3, p4]                                # Combine the 4 corner points
            srf_id = rs.AddSrfPt(panel_points)                             # Create a panel from the points
            area = _surface_area_value(srf_id)                             # Calculate the area of the panel
            gap = _center_gap(surface_id, panel_points)                    # Find disance from panel center to corrosponding surface point
            srf_geometry = rs.coercegeometry(srf_id)                       # Coerce into RhinoCommon geometry for Grasshopper output

            panels.append(                                              # Save the panel's info
                {                                                       
                    "i": i,                                             # Column index
                    "j": j,                                             # Row index
                    "surface_id": srf_geometry,                         # Panel geometry
                    "area": area,                                       # Panel area
                    "gap": gap,                                         # Panel gap error
                }  
            ) 

    return {"grid": {"u": u_values, "v": v_values}, "panels": panels}  # Get the grid and panel list


## Surface strips scoring
def score_strip(panels, fit_tolerance):  
    if not panels:
        return 0.0                                                        # Checking for invalid panels

    max_gap = max(float(p["gap"]) for p in panels)                        # Largest gap in the strip
    if max_gap <= fit_tolerance:                                          
        return 0.0                                                        # If the max_gap is less then tolorance, then its good and we neglegt it

    avg_gap = sum(float(p["gap"]) for p in panels) / len(panels)            # Average gap across the strip
    total_area = sum(float(p["area"]) for p in panels)                      # Finding the total area of a strip

    distance_error = max_gap + 0.5 * avg_gap                    # Find combined gap by weighing the max_gap more then the average.
                                                                # This gives max_gap more importance then the avg_gap, so bad strips are easilier flagged
    return distance_error * total_area                          # Multiplying combined strip gab and area to find the worst overall strip

#--------------------------------------------------------------------------------------------------------------------
# Split the single highest-scoring row or column at its midpoint
def insert_division(layout, fit_tolerance):                  
    u_values = list(layout["grid"]["u"])                        # Copy current U divisions
    v_values = list(layout["grid"]["v"])                        # Copy current V divisions
    panels = layout["panels"]                                   # Current list of panels

    u_strips = {}                                               # Group panels by U interval `i`
    v_strips = {}                                               # Group panels by V interval `j`
    for panel in panels:                                        # Assign each panel to its U column and V row
        u_strips.setdefault(panel["i"], []).append(panel)       # Add panel to U strip `i`
        v_strips.setdefault(panel["j"], []).append(panel)       # Add panel to V strip `j`

    best_score = 0.0                                            # Highest strip score found so far
    best_choice = None                                          # Best strip as ("u", idx) or ("v", idx)

    for index, strip_panels in u_strips.items():                # Score each U column strip
        score = score_strip(strip_panels, fit_tolerance)        # Compute strip score
        if score > best_score:                                  # Update best if higher
            best_score = score                                  # Save new high score
            best_choice = ("u", index)                          # Get the U strip `idx`

    for index, strip_panels in v_strips.items():                # Score each V row strip
        score = score_strip(strip_panels, fit_tolerance)        # Compute strip score
        if score > best_score:                                  # Update best if higher
            best_score = score                                  # Save new high score
            best_choice = ("v", index)                          # Remember V strip `idx`

    if best_choice is None:  
        return None                                             # If there is no new "best choise" then splitting done, stop loop

    axis, index = best_choice                                   # Unpack winning axis and strip index
    new_u = list(u_values)                                      # Copy U list for update
    new_v = list(v_values)                                      # Copy V list for update

    if axis == "u":                                             # Split a U column strip
        new_u.insert(index + 1, 0.5 * (new_u[index] + new_u[index + 1]))  # Insert midpoint in U
        return {"u": sorted(new_u), "v": new_v}                 # Return updated grid

    new_v.insert(index + 1, 0.5 * (new_v[index] + new_v[index + 1]))  # Insert midpoint in V
    return {"u": new_u, "v": sorted(new_v)}                     # Return updated grid

# Ensure initial U and V counts are at least 1
panels_u, panels_v = max(1, int(u_count)), max(1, int(v_count))  
grid = {                                                        # Initial normalized grid from 0.0 to 1.0
    "u": [i / panels_u for i in range(panels_u + 1)],           # Initial U divisions
    "v": [j / panels_v for j in range(panels_v + 1)],           # Initial V divisions
}  # End initial grid

layout = build_layout(surface, grid)                            # Build initial panels and measurements
passes_completed = 0                                            # Track completed refinement passes

for _ in range(max(0, int(pass_limit))):                        # Run up to `pass_limit` refinement steps
    if all(panel["gap"] <= fit_tolerance for panel in layout["panels"]):  # Stop if all panels pass tolerance
        break                                                   # Exit loop early
    new_grid = insert_division(layout, fit_tolerance)           # Pick worst strip and add one split
    if new_grid is None:                                        # Stop if no strip can be split
        break                                                   # Exit loop early
    layout = build_layout(surface, new_grid)                    # Rebuild panels on the refined grid
    passes_completed += 1                                       # Increment pass counter

panel_surfaces = [panel["surface_id"] for panel in layout["panels"]]  # Output final panel geometries
panel_errors = [panel["gap"] for panel in layout["panels"]]             # Output final panel error distances
over_tolerance = sum(gap > fit_tolerance for gap in panel_errors)       # Count panels still above tolerance
print(f"Passes completed: {passes_completed}")                          # Print completed pass count
print(f"Quads: {len(panel_surfaces)} | Over tolerance: {over_tolerance}")  # Print quad count and failures
if panel_errors:                                                        # Check that error list is non-empty
    print(f"Largest sampled gap: {max(panel_errors):.4f}")              # Print largest remaining gap