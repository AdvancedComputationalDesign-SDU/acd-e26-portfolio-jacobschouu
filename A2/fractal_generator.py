"""Assignment 2: Recursive Spatial Systems with Shapely.

Coordinates are planar (x, y), headings are degrees counterclockwise from +x,
and depth counts upward: max_depth=0 includes the root segment.
Each record contains a Shapely LineString and its recursion depth.
"""

from pathlib import Path
import math
import random

import matplotlib.pyplot as plt
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point


def growth_rule(start_point, angle, length, depth, params, scene, rng):
    """Return (angle, length) after optional attraction and bounded jitter."""
    new_angle = float(angle)
    new_length = float(length)

    # Influence A: Turn child branches toward an attractor point.
    if params.get("influence_a_on", False) and "attractor" in scene:
        target = scene["attractor"]
        dx = target.x - start_point[0]
        dy = target.y - start_point[1]
        if dx != 0.0 or dy != 0.0:
            bearing = math.degrees(math.atan2(dy, dx))
            turn = (bearing - new_angle + 180.0) % 360.0 - 180.0
            strength = params.get("attraction_strength", 0.10)
            new_angle = new_angle + strength * turn

    # Bounded randomness using the run's shared rng object.
    angle_jitter = params.get("angle_jitter", 0.0)
    length_jitter = params.get("length_jitter", 0.0)
    if angle_jitter > 0.0:
        new_angle += rng.uniform(-angle_jitter, angle_jitter)
    if length_jitter > 0.0:
        new_length *= rng.uniform(1.0 - length_jitter, 1.0 + length_jitter)

    return new_angle, max(0.5, new_length)


def accept_segment(candidate, depth, params, scene):
    """Return True to keep candidate, or False if it hits the obstacle."""
    if not params.get("influence_b_on", False):
        return True

    obstacle = scene.get("obstacle")
    if obstacle is not None and candidate.intersects(obstacle):
        return False

    return True


def endpoint(start_point, angle, length):
    """Return an XY tuple using Shapely rotation and translation (degrees)."""
    step = rotate(Point(length, 0), angle, origin=(0, 0))
    return translate(step, xoff=start_point[0], yoff=start_point[1]).coords[0]


def generate_fractal(start_point, angle, length, depth, params, scene, rng):
    """Return a NEW list of generated segment/depth records."""
    max_depth = params["max_depth"]
    min_length = params.get("min_length", 1.0)
    if depth > max_depth or length < min_length:
        return []

    adj_angle, adj_length = growth_rule(
        start_point, angle, length, depth, params, scene, rng
    )
    end_point = endpoint(start_point, adj_angle, adj_length)
    candidate = LineString([start_point, end_point])

    if not accept_segment(candidate, depth, params, scene):
        return []

    records = [{"geometry": candidate, "depth": depth}]

    if depth < max_depth:
        branch_angle = params.get("branch_angle", 26.0)
        length_scale = params.get("length_scale", 0.75)
        next_length = adj_length * length_scale

        for delta in (-branch_angle, branch_angle):
            child_records = generate_fractal(
                end_point,
                adj_angle + delta,
                next_length,
                depth + 1,
                params,
                scene,
                rng,
            )
            records.extend(child_records)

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
    return generate_fractal(
        params["start_point"], params["angle"], params["length"], 0, params, scene, rng
    )


def draw_result(ax, records, scene):
    """Draw segment records on ax; scene holds your references. Return None."""
    max_depth = max((r["depth"] for r in records), default=1)
    cmap = plt.cm.viridis

    for record in records:
        x, y = record["geometry"].xy
        depth = record["depth"]
        color = cmap(depth / max_depth if max_depth > 0 else 0.0)
        linewidth = max(0.6, 3.0 * (0.76 ** depth))
        ax.plot(x, y, color=color, linewidth=linewidth, solid_capstyle="round")

    obstacle = scene.get("obstacle")
    if obstacle is not None:
        ox, oy = obstacle.exterior.xy
        ax.plot(ox, oy, color="#d95f02", linestyle="--", linewidth=1.5)

    attractor = scene.get("attractor")
    if attractor is not None:
        ax.scatter(
            [attractor.x],
            [attractor.y],
            color="#1b9e77",
            edgecolor="black",
            linewidth=0.6,
            s=55,
            zorder=5,
        )

    ax.set_xlim(-200, 200)
    ax.set_ylim(-20, 380)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")


def run_case(case_name, influence_a_on, influence_b_on, show_window=True):
    params = {
        "start_point": (0.0, 0.0),
        "angle": 90.0,
        "length": 42,
        "length_scale": 0.90,
        "branch_angle": 42,
        "min_length": 2.72,
        "max_depth": 7,
        "seed": 67,
        "influence_a_on": influence_a_on,
        "influence_b_on": influence_b_on,
        "attraction_strength": 0.21,
        "angle_jitter": 3.14,
        "length_jitter": 0.5,
    }
    scene = {
        "attractor": Point(35.0, 260.0),
        "obstacle": Point(-10.0, 85.0).buffer(22.0),
    }

    records = build_design(params, scene)

    fig, ax = plt.subplots(figsize=(6, 6))
    draw_result(ax, records, scene)

    output_dir = Path(__file__).resolve().parent / "images"
    output_dir.mkdir(parents=True, exist_ok=True)

    img_path = output_dir / f"{case_name}.png"
    fig.savefig(img_path, dpi=300, bbox_inches="tight", pad_inches=0.1)
    print(f"{case_name}: {len(records)} segments -> {img_path}")

    if show_window:
        plt.show()
    plt.close(fig)


def main():
    cases = [
        ("baseline", False, False),
        ("combined", True, True),
    ]
    for i, (name, a_on, b_on) in enumerate(cases):
        run_case(name, a_on, b_on, show_window=(i == len(cases) - 1))


if __name__ == "__main__":
    main()

