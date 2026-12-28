# Surface Generation 
#! python 3
# r: numpy

# Inputs:  width, depth, uv_spacing, height_scale, seed, z_placement
# Outputs: surface

import numpy as np
import Rhino.Geometry as rg


def heightmap(U, V, p1, p2):
    """Asymmetric scalar field, phase-shifted by p1 and p2 (radians)."""
    return 0.6 * U + 0.8 * np.sin(np.pi * (1.3 * U + 0.7 * V) + p1) * np.cos(0.5 * np.pi * V + p2)


assert width > 0 and depth > 0 and uv_spacing > 0, "width, depth and uv_spacing must be positive"

# Two random phase shifts between 0 and 2*pi, reproducible from the seed
rng = np.random.default_rng(int(seed))
p1, p2 = rng.uniform(0, 2 * np.pi, 2)

# Number of points in X and Y
nx = max(2, int(round(width / uv_spacing)) + 1)
ny = max(2, int(round(depth / uv_spacing)) + 1)

U, V = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij")

# Field-to-elevation mapping: z = z_placement + height_scale * field value
Z = z_placement + height_scale * heightmap(U, V, p1, p2)

# Interpolation points, only used to build the surface
grid_points = [
    rg.Point3d(float(width * U[i, j]), float(depth * V[i, j]), float(Z[i, j]))
    for i in range(nx)
    for j in range(ny)
]

surface = rg.NurbsSurface.CreateThroughPoints(
    grid_points, nx, ny, min(3, nx - 1), min(3, ny - 1), False, False
)

# Check one known point: U=1, V=0
expected_z = z_placement + height_scale * heightmap(1.0, 0.0, p1, p2)
actual_z = grid_points[(nx - 1) * ny].Z
assert np.isclose(actual_z, expected_z), "Known point check failed"
print(f"p1 = {p1:.3f}, p2 = {p2:.3f}")
print(f"Check at (width, 0): expected z = {expected_z:.4f}, actual z = {actual_z:.4f}")