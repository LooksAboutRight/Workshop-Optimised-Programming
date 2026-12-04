"""Relations and dimensions of a sketch made from the points table (C17): the sketch is fully defined.

All of them go between the sharp corners (the typed points), so a fillet or chamfer keeps its own dimensions. A line along the part gets
horizontal, a face gets vertical. Each run of points joined that way gets one value: its X as a diameter across the spindle axis, its Z
from Z0; a run on the axis or at Z0 is tied to the origin instead. Surfaces that are not joined get their own dimension, also when the
values are equal: the table does not say that they belong together.

Placing: a diameter stands on the middle of its surface; the Z dimensions are stacked above the part, the shortest nearest.
"""

from __future__ import annotations

from collections.abc import Callable

from .constants import ORIGIN, POINT_TOLERANCE, TABLE_DIMENSION_GAP
from .mirror import AXIS_Z, mirror_helper
from .model import Sketch, SketchPoint


def _runs(points: list[SketchPoint], same: Callable[[SketchPoint, SketchPoint], bool]) -> list[list[SketchPoint]]:
    """The points in runs of neighbours that share a value."""
    runs = [[points[0]]]
    for before, point in zip(points, points[1:]):
        if same(before, point):
            runs[-1].append(point)
        else:
            runs.append([point])
    return runs


def _tie(sketch: Sketch, kind: str, run: list[SketchPoint]) -> None:
    for first, second in zip(run, run[1:]):
        sketch.add_constraint(kind, (first.point_id, second.point_id))


def dimension_table_sketch(sketch: Sketch, point_ids: list[int]) -> None:
    """Add the relations and dimensions to the sketch; `point_ids` are the typed points in the order of the outline."""
    points = [sketch.point(point_id) for point_id in point_ids]
    gap = TABLE_DIMENSION_GAP * max(max(p.x for p in points), max(p.z for p in points) - min(p.z for p in points))
    for run in _runs(points, lambda a, b: abs(a.x - b.x) <= POINT_TOLERANCE):
        _tie(sketch, "horizontal", run)
        _diameter(sketch, run)
    z_values = []
    for run in _runs(points, lambda a, b: abs(a.z - b.z) <= POINT_TOLERANCE):
        _tie(sketch, "vertical", run)
        outer = max(run, key=lambda p: p.x)  # its extension line is the shortest to the stack above the part
        if abs(outer.z) <= POINT_TOLERANCE:
            sketch.add_constraint("vertical", (ORIGIN, outer.point_id))
        else:
            z_values.append(outer)
    highest = max(p.x for p in points)
    for level, point in enumerate(sorted(z_values, key=lambda p: abs(p.z)), start=1):
        backwards = point.z < 0  # the value is positive: the point with the smaller Z comes first
        refs = (point.point_id, ORIGIN) if backwards else (ORIGIN, point.point_id)
        sketch.add_constraint("distance_z", refs, (abs(point.z),), (highest + level * gap - point.x / 2, 0.0))


def _diameter(sketch: Sketch, run: list[SketchPoint]) -> None:
    first = run[0]
    if first.x <= POINT_TOLERANCE:
        sketch.add_constraint("horizontal", (ORIGIN, first.point_id))
        return
    middle = (run[0].z + run[-1].z) / 2
    helper = mirror_helper(sketch, first.point_id, AXIS_Z)
    sketch.add_constraint("distance_x", (helper, first.point_id), (2 * first.x,), (0.0, middle - first.z))
