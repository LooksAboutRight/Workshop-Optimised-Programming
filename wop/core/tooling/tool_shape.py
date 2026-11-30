"""Tool shapes and the contour editor (a tool shape is edited as a closed contour).

`shape_to_definition` turns the shape of any tool (made by a tool type or drawn) into a closed contour definition with
cutting flags and named points, ready for the contour editor. `tool_from_contour` does the way back: the cutting flags
become the roles of the pieces, so what the user marked as cutting edge may touch the material and the rest never.
A tool that was changed in the editor is a free shape: it keeps no tool type and no type form (`kind` is empty).
`at_touch_off` gives the tool as the window shows it: its touch-off point at the origin, its sketch moved with it.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from ..constants import GEOMETRY_TOLERANCE_MM
from ..contour import ArcCenterStep, Contour, ContourDefinition, ContourError, LineStep, NamedPoint, Step
from ..geometry import ArcSegment, Point
from ..sketch.model import SketchError
from ..sketch.move import move_sketch
from ..sketch.sketch_io import sketch_from_dict, sketch_to_dict
from .tool import Tool, ToolError, ToolSegment, ToolSegmentRole, ToolShape
from .tool_reference import tip_of, with_tip_at_origin


def shape_to_definition(shape: ToolShape, points: tuple[NamedPoint, ...] = ()) -> ContourDefinition:
    """The outline as a closed chain of steps: a line for each line piece, an arc by centre for each arc piece."""
    steps: list[Step] = []
    for piece in shape.pieces:
        cutting = piece.role is ToolSegmentRole.CUTTER
        segment = piece.segment
        if isinstance(segment, ArcSegment):
            steps.append(ArcCenterStep(segment.end, segment.center, segment.direction, cutting))
        else:
            steps.append(LineStep(segment.end, cutting=cutting))
    return ContourDefinition(shape.pieces[0].segment.start, tuple(steps), True, points)


def tool_from_contour(tool: Tool, contour: Contour) -> Tool:
    """The tool with the outline of the contour (closed, valid) and its named points; it becomes a free shape."""
    if not contour.is_valid:
        raise ToolError(contour.error or "the shape has no valid outline")
    if not contour.is_closed:
        raise ToolError("the shape is not closed")
    cutting = contour.cutting or (False,) * len(contour.segments)
    pieces = tuple(
        ToolSegment(segment, ToolSegmentRole.CUTTER if flag else ToolSegmentRole.HOLDER)
        for segment, flag in zip(contour.segments, cutting)
    )
    try:
        shape = ToolShape(pieces)
    except ContourError as error:  # not expected: a valid contour is connected
        raise ToolError(str(error)) from error
    return replace(tool, shape=shape, kind="", definition=None, points=contour.points, sketch=contour.sketch)


@dataclass(frozen=True)
class TouchedOffTool:
    """A tool with its touch-off point at the origin, and what moving it there did."""

    tool: Tool
    moved: bool = False
    revalued: int = 0  # dimensions of its sketch that took a new value
    removed: int = 0  # relations of its sketch that no longer held and were removed


def at_touch_off(tool: Tool) -> TouchedOffTool:
    """The tool moved so that its touch-off point is the origin, as the planner and the checks use it (`tool_reference`), with
    its sketch (the drawing the sketch editor opens) moved by the same step."""
    tip = tip_of(tool)
    if tip.distance_to(Point(0, 0)) <= GEOMETRY_TOLERANCE_MM:
        return TouchedOffTool(tool)
    moved = with_tip_at_origin(tool)
    if tool.sketch is None:
        return TouchedOffTool(moved, True)
    try:
        sketch = sketch_from_dict(tool.sketch)
    except SketchError:  # the editor makes a new drawing from the outline
        return TouchedOffTool(replace(moved, sketch=None), True)
    revalued, removed = move_sketch(sketch, -tip.x, -tip.z)
    return TouchedOffTool(replace(moved, sketch=sketch_to_dict(sketch)), True, revalued, removed)
