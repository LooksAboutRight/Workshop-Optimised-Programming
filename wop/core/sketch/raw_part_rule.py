"""The rule of a drawn raw part (the mode 'raw part' of the sketch editor).

A raw part is a solid or a hollow piece. Solid: an open profile that starts and ends on the spindle axis (the axis closes it).
Hollow: a closed loop wholly at X > 0. A closed loop that touches the axis is a solid one. One point has the name
`CLAMP_PLANE_POINT`; its Z is where the jaws begin, and it lies inside the length of the piece.
"""

from __future__ import annotations

from ..constants import CLAMP_PLANE_POINT, GEOMETRY_TOLERANCE_MM
from ..geometry import Segment, segments_to_polyline
from .constants import AUTO_STRAIGHT_MM
from .model import Sketch


def raw_part_problems(sketch: Sketch, segments: list[Segment], closed: bool) -> list[str]:
    """What is wrong with the outline of a raw part, in plain words (empty: it is one)."""
    found = []
    if not closed:
        for place, point in (("starts", segments[0].start), ("ends", segments[-1].end)):
            if abs(point.x) > GEOMETRY_TOLERANCE_MM:
                found.append(f"An open outline starts and ends on the spindle axis (X = 0): this one {place} at X = {point.x:g}")
    if CLAMP_PLANE_POINT not in sketch.labels:
        found.append(f"Name one point '{CLAMP_PLANE_POINT.capitalize()}': it marks where the jaws begin")
    else:
        z = sketch.point(sketch.labels[CLAMP_PLANE_POINT]).z
        heights = [point.z for point in segments_to_polyline(segments)]
        if not min(heights) + GEOMETRY_TOLERANCE_MM < z < max(heights) - GEOMETRY_TOLERANCE_MM:
            found.append("The clamping plane must lie inside the length of the piece")
    return found


def keep_clamp_plane(old: Sketch, new: Sketch) -> str:
    """Give an imported raw part the clamping plane of the drawing it replaces, at the same stick-out from the front.
    Returns what to tell the user."""
    ask = f"Name one point '{CLAMP_PLANE_POINT.capitalize()}' to mark where the jaws begin (the Point tool makes one)"
    if CLAMP_PLANE_POINT not in old.labels:
        return ask
    stick_out = max(point.z for point in old.points.values()) - old.point(old.labels[CLAMP_PLANE_POINT]).z
    heights = [point.z for point in new.points.values()]
    front, z = max(heights), max(heights) - stick_out
    if not min(heights) + GEOMETRY_TOLERANCE_MM < z < front - GEOMETRY_TOLERANCE_MM:
        return f"The old stick-out is longer than this part. {ask}"
    wall, radius = None, 0.0  # the outermost line along the axis that passes z
    for line in new.lines.values():
        a, b = new.point(line.start), new.point(line.end)
        if abs(a.x - b.x) <= AUTO_STRAIGHT_MM and min(a.z, b.z) - AUTO_STRAIGHT_MM <= z <= max(a.z, b.z) + AUTO_STRAIGHT_MM and a.x > radius:
            wall, radius = line, a.x
    if wall is None:
        point_id = new.add_point(max(point.x for point in new.points.values()), z)  # only its Z counts
    else:
        ends = [i for i in (wall.start, wall.end) if abs(new.point(i).z - z) <= AUTO_STRAIGHT_MM]
        point_id = ends[0] if ends else new.add_point(radius, z)
        if not ends:
            new.add_constraint("point_on_line", (point_id, wall.line_id))
    new.label_point(point_id, CLAMP_PLANE_POINT)
    return "The clamping plane was kept at the same stick-out from the front: check it"
