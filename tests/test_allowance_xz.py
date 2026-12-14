"""A finishing allowance with its own value in X and in Z (requirement B36): turning along a contour, simple turning and grooving."""

import unittest
from dataclasses import replace
from unittest import mock

from wop.core.analytic.allowance_xz import pushed
from wop.core.blocks.turning import TurningBlock
from wop.core.blocks.turning_common import TurningSide
from wop.core.geometry import LineSegment, Point
from wop.core.program_model.operations import LinearMove
from wop.ui import app_constants
from wop.ui.block_forms import form_for

from .test_blocks_grooving import block as groove
from .test_blocks_grooving import context as groove_context
from .test_toolpath_limits import SHAFT, SPINDLE, context, contour_block, contour_of

STEP = [LineSegment(Point(0, 0), Point(8, 0)), LineSegment(Point(8, 0), Point(8, -10)), LineSegment(Point(8, -10), Point(10, -10)),
        LineSegment(Point(10, -10), Point(10, -20)), LineSegment(Point(10, -20), Point(6, -24)), LineSegment(Point(6, -24), Point(6, -30))]


def ends(path):
    return [(round(s.start.x, 6), round(s.start.z, 6), round(s.end.x, 6), round(s.end.z, 6)) for s in path]


def moves(result):
    return [(round(op.end.x, 4), round(op.end.z, 4)) for op in result.operations if isinstance(op, LinearMove)]


class PushTests(unittest.TestCase):
    def test_equal_allowances_push_nothing(self):
        self.assertEqual(ends(pushed(STEP, 0.3, 0.3, True)), ends(STEP))

    def test_more_in_x_lifts_the_diameters_and_the_slopes_and_stretches_the_faces(self):
        self.assertEqual(ends(pushed(STEP, 0.5, 0.2, True)), [
            (0, 0, 8, 0), (8, 0, 8.3, 0), (8.3, 0, 8.3, -10), (8.3, -10, 10, -10), (10, -10, 10.3, -10), (10.3, -10, 10.3, -20),
            (10.3, -20, 6.3, -24), (6.3, -24, 6.3, -30)])

    def test_more_in_z_moves_the_faces_and_the_slopes(self):
        self.assertEqual(ends(pushed(STEP, 0.2, 0.5, True)), [
            (0, 0.3, 8, 0.3), (8, 0.3, 8, 0), (8, 0, 8, -9.7), (8, -9.7, 10, -9.7), (10, -9.7, 10, -10), (10, -10, 10, -20),
            (10, -20, 10, -20.3), (10, -20.3, 6, -24.3), (6, -24.3, 6, -30)])


class ContourAndTurningTests(unittest.TestCase):
    def setUp(self):
        self.shape = contour_of(SHAFT)

    def rough(self, x, z):
        block = replace(contour_block(self.shape), finish_allowance_mm=x, finish_allowance_z_mm=z, finish_pass=False)
        return block.generate(context(self.shape))

    def test_an_empty_z_is_the_x_allowance(self):
        self.assertEqual(moves(self.rough(0.3, None)), moves(self.rough(0.3, 0.3)))

    def test_the_roughing_leaves_x_on_a_diameter_and_z_on_a_shoulder(self):
        cut = moves(self.rough(0.1, 0.5))
        self.assertTrue(any(abs(x - 8.1) <= 1e-4 for x, _z in cut), "0.1 on the diameter of radius 8")
        self.assertTrue(any(abs(z + 19.5) <= 1e-4 or abs(z + 34.5) <= 1e-4 for _x, z in cut), "0.5 on a shoulder of the neck")
        self.assertFalse(any(8 < x < 8.1 - 1e-4 and -18 < z < -2 for x, z in cut))

    def test_simple_turning_takes_both_values(self):
        block = TurningBlock(block_id="t", tool_number=1, spindle=SPINDLE, side=TurningSide.OUTSIDE, target_radius_mm=8, end_z_mm=-20,
                             feed_mm_per_rev=0.2, depth_of_cut_mm=2, finish_allowance_mm=0.1, finish_allowance_z_mm=0.6, finish_pass=False)
        result = block.generate(context())
        self.assertAlmostEqual(result.removed.bounds.min_z, -19.4, delta=1e-4)  # the shoulder at -20
        self.assertAlmostEqual(min(x for x, z in moves(result) if z < -18), 8.1, delta=1e-4)

    def test_the_form_shows_the_x_value_in_the_empty_z_field(self):
        specs = {spec.path[0]: spec for spec in form_for(contour_block(self.shape)) if len(spec.path) == 1}
        self.assertIn("same as X", specs["finish_allowance_z_mm"].placeholder)
        self.assertIn("per side", specs["finish_allowance_mm"].label)

    def test_the_grey_text_follows_the_unit_of_the_window(self):
        with mock.patch.object(app_constants, "DISPLAY_UNITS", "inch"):
            specs = form_for(replace(contour_block(self.shape), finish_allowance_mm=0.254))
        texts = [spec.placeholder for spec in specs if spec.path == ("finish_allowance_z_mm",)]
        self.assertEqual(texts, ["same as X: 0.01 in"])


class GroovingTests(unittest.TestCase):
    def test_x_stays_on_the_bottom_and_z_on_the_walls(self):
        block = groove(start_z_mm=-10, width_mm=8, bottom_radius_mm=10, finish_allowance_mm=0.2, finish_allowance_z_mm=0.5)
        bounds = block.generate(groove_context()).removed.bounds
        self.assertAlmostEqual(bounds.min_x, 10.2, delta=1e-4)
        self.assertAlmostEqual(bounds.max_z, -10.5, delta=1e-4)
        self.assertAlmostEqual(bounds.min_z, -17.5, delta=1e-4)


if __name__ == "__main__":
    unittest.main()
