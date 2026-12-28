# Surface evaluations from nu and nv (numbers of UV)
#! python 3
#r: numpy

# Creating Main Surface
### Import NumPy for array math and rhinoscriptsyntax for Rhino geometry helpers
import numpy as np
import rhinoscriptsyntax as rs


### Combine normalized U/V grids (scaled by depth/width) with Z heights into 3D points
def source_grid(U, V, H, depth=1, width=1):
    result = np.stack((depth * U, width * V, H), axis=-1)
    return result


### Compute an asymmetric heightmap across normalized U and V coordinates
def heightmap(U, V, a=1):
    result = a * (0.6 * U + 0.8 * np.sin(np.pi * (1.3 * U + 0.7 * V)) * np.cos(0.5 * np.pi * V))
    return result


### Build a degree-3 NURBS surface through the 2D grid of 3D points
def generate_surface(grid):
    nu, nv, _ = grid.shape
    ordered = [tuple(map(float, grid[i, j])) for i in range(nu) for j in range(nv)]
    return rs.AddSrfPtGrid((nu, nv), ordered, degree=(3, 3))


### Sample 3D points on the surface at normalized UV divisions
def sample_surface(surface, u_div, v_div):
    grid = []
    for j in range(v_div):
        row = []
        for i in range(u_div):
            uv = (i / (u_div - 1), j / (v_div - 1))
            u, v = rs.SurfaceParameter(surface, uv)
            row.append(rs.EvaluateSurface(surface, u, v))
        grid.append(row)
    return grid


### Compute counter-clockwise corner point indices for each quad cell in a flattened grid
def quad_indicies(u_div, v_div):
    faces = []
    for j in range(v_div - 1):
        for i in range(u_div - 1):
            tmp = j * u_div + i
            faces.append((tmp, tmp + 1, tmp + u_div + 1, tmp + u_div))
    return faces


### Validate inputs, build the UV mesh, and generate the base NURBS surface
assert nu >= 2 and nv >= 2
iters = max(0, int(iterations)) if "iterations" in globals() and iterations is not None else 0

U, V = np.meshgrid(
    np.linspace(0, 1, nu),
    np.linspace(0, 1, nv),
    indexing="xy",
)

H = heightmap(U, V, a=amplitude)
src_pts = source_grid(U, V, H, depth=depth, width=width)
surface = generate_surface(src_pts)

### Sample a grid of points on the surface and add them to the document
cur_u = max(2, int(u_div))
cur_v = max(2, int(v_div))

grid = sample_surface(surface, cur_u, cur_v)
pt_list = [pt for row in grid for pt in row]
points = rs.AddPoints(pt_list)


## For the Grasshopper setup

### The inputs for the 1st py3 component are:
    ###nu
    ###nv
    ###width
    ###depth
    ###amplitude
    ###u_div
    ###v_div

### The outputs are:
    ###out
    ###points
    ###surface
    ###panels