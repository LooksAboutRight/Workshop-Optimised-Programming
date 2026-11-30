"""The Tools view and the sketch editor show a tool with its touch-off point at the origin (T20)."""

import unittest
from dataclasses import replace

from wop.core.contour_solver import build_contour
from wop.core.geometry import Point
from wop.core.sketch.constants import ORIGIN
from wop.core.sketch.model import Sketch
from wop.core.sketch.modes import TOOL, contour_from_sketch, sketch_from_contour
from wop.core.sketch.move import move_sketch
from wop.core.sketch.sketch_io import sketch_from_dict, sketch_to_dict
from wop.core.tool_types import TOOL_TYPES, make_tool
from wop.core.tooling.tool_reference import tip_of, with_tip_at_origin
from wop.core.tooling.tool_shape import at_touch_off, shape_to_definition
from wop.ui.app_model import AppModel
from wop.ui.sketch_session import SketchSession
from wop.ui.tool_preview import tool_svg


def holder():
    return make_tool("holder", 1, TOOL_TYPES.get("holder").default())  # drawn with the sharp corner of the insert at the origin


def drawn(tool):
    """The tool with a sketch of its outline, as after a visit to the sketch editor."""
    contour = build_contour("tool_shape", tool.name, shape_to_definition(tool.shape, tool.points))
    return replace(tool, kind="", definition=None, sketch=sketch_to_dict(sketch_from_contour(contour)))


class TouchedOffToolTests(unittest.TestCase):
    def assert_same_shape(self, first, second):
        for a, b in zip(first.shape.pieces, second.shape.pieces, strict=True):
            self.assertTrue(a.segment.start.is_close(b.segment.start) and a.segment.end.is_close(b.segment.end))

    def test_a_tool_is_shown_at_its_touch_off_point_and_is_planned_as_before(self):
        tool = holder()
        self.assertGreater(tip_of(tool).distance_to(Point(0, 0)), 0.01)  # else this tests nothing
        shown = at_touch_off(tool)
        self.assertTrue(shown.moved)
        self.assertTrue(tip_of(shown.tool).is_close(Point(0, 0)))
        self.assert_same_shape(with_tip_at_origin(shown.tool), with_tip_at_origin(tool))
        self.assertFalse(at_touch_off(shown.tool).moved)

    def test_the_picture_of_the_tools_view_is_that_of_the_moved_tool(self):
        tool = holder()
        self.assertEqual(tool_svg(tool), tool_svg(with_tip_at_origin(tool)))

    def test_the_sketch_goes_with_the_shape(self):
        shown = at_touch_off(drawn(holder()))
        self.assertEqual((shown.revalued, shown.removed), (0, 0))
        contour = build_contour("tool_shape", "t", shape_to_definition(shown.tool.shape, shown.tool.points))
        kept = sketch_from_contour(replace(contour, sketch=shown.tool.sketch))
        self.assertEqual(sketch_to_dict(kept), shown.tool.sketch)  # the drawing itself, not one made new from the outline

    def test_a_dimension_to_the_origin_takes_the_new_value_and_a_relation_to_it_is_removed(self):
        sketch = Sketch()
        first, second = sketch.add_point(2, 0), sketch.add_point(5, 4)
        sketch.add_line(first, second)
        between = sketch.add_constraint("distance_z", (first, second), (4,))
        to_origin = sketch.add_constraint("distance_x", (ORIGIN, first), (2,))
        on_line = sketch.add_constraint("vertical", (ORIGIN, first), ())
        self.assertEqual(move_sketch(sketch, -1, -0.5), (1, 1))
        self.assertEqual(sketch.constraints[between].values, (4,))
        self.assertAlmostEqual(sketch.constraints[to_origin].values[0], 1)
        self.assertNotIn(on_line, sketch.constraints)


class SketchEditorTargetTests(unittest.TestCase):
    def test_the_editor_opens_the_tool_at_its_touch_off_point_and_says_so(self):
        model = AppModel()
        model.auto_check = False
        number = model.add_tool_of_type("holder")
        before = model.program.equipped_tool(number)
        target = model.tool_sketch_target(number)
        session = SketchSession(target=target)
        self.assertIn("touch-off point", session.notes[0])
        self.assertTrue(contour_from_sketch(session.sketch, TOOL, "t", "t").is_valid)
        target.commit(session.result())  # OK without a change
        stored = model.program.tool(number)
        self.assertTrue(tip_of(stored).is_close(Point(0, 0)))
        for a, b in zip(sorted(stored.shape.segments, key=str), sorted(before.shape.segments, key=str)):
            self.assertTrue(a.start.is_close(b.start) or a.start.is_close(b.end))
        self.assertEqual(SketchSession(target=model.tool_sketch_target(number)).notes, [])


if __name__ == "__main__":
    unittest.main()
