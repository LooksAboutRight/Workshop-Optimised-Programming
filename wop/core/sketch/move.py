"""Moving a whole sketch: every point goes by the same step, the origin and the spindle axis stay where they are."""

from __future__ import annotations

from .constants import SOLVE_TOLERANCE
from .model import Sketch
from .relations import Constraint, relation_for


def move_sketch(sketch: Sketch, dx: float, dz: float) -> tuple[int, int]:
    """Move every point by (dx, dz). The relations between the pieces hold as before; one that ties the shape to the origin or to the
    spindle axis may not. Such a dimension takes the value the shape has now, any other such relation is removed.
    Returns (relations that took a new value, relations that were removed)."""
    for point in list(sketch.points.values()):
        sketch.move_point(point.point_id, point.x + dx, point.z + dz)
    revalued = removed = 0
    for constraint_id in list(sketch.constraints):
        constraint = sketch.constraints.get(constraint_id)
        if constraint is None or _holds(sketch, constraint):  # None: it went with a relation removed before
            continue
        measured = relation_for(constraint.kind).measure(sketch.constraint_args(constraint))
        if measured:
            sketch.set_values(constraint_id, measured)
            if _holds(sketch, sketch.constraints[constraint_id]):
                revalued += 1
                continue
        sketch.remove_constraint(constraint_id)
        removed += 1
    return revalued, removed


def _holds(sketch: Sketch, constraint: Constraint) -> bool:
    equations = relation_for(constraint.kind).equations(sketch.constraint_args(constraint), constraint.values)
    return all(abs(value) <= SOLVE_TOLERANCE for value in equations)
