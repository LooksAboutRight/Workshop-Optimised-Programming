"""The check follows an arc of a large radius as straight chords (found on a contributor's crowned roller: an arc of a very large radius over
492 mm took minutes for every change)."""

import time
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from wop.adapters.project_files import load_project
from wop.core.geometry import ArcDirection, Point
from wop.core.program_model.operations import ArcMove, LinearMove, Rapid, SetSpindle, SpindleMode, SpindleSetting, StopSpindle
from wop.core.program_model.program import plan_program
from wop.core.verify import FindingKind, _with_flat_arcs_as_chords, verify_plan

PROJECT = Path(__file__).parent / "data" / "projects" / "crowned_roller.wop.json"


class FlatArcTests(unittest.TestCase):
    def test_a_large_arc_becomes_chords_of_one_move_and_a_small_one_stays(self):
        big = ArcMove(Point(17, -100), Point(-183, -50), ArcDirection.CW, 0.1)  # radius 200 (start at (17, 0))
        small = ArcMove(Point(18, -1), Point(17, -1), ArcDirection.CCW, 0.1)  # radius 1
        moves = _with_flat_arcs_as_chords([(0, big)], Point(17, 0))
        self.assertGreater(len(moves), 2)
        self.assertTrue(all(isinstance(move, LinearMove) for _i, move, _same in moves))
        self.assertEqual([same for _i, _m, same in moves][:2], [False, True])
        self.assertAlmostEqual(moves[-1][1].end.distance_to(big.end), 0, places=9)
        self.assertEqual(_with_flat_arcs_as_chords([(0, small)], Point(17, 0)), [(0, small, False)])

    def test_the_roller_is_checked_in_seconds(self):
        program = load_project(PROJECT).program
        plan = plan_program(program)
        start = time.perf_counter()
        verify_plan(program, plan)
        self.assertLess(time.perf_counter() - start, 20)


class OneFindingPerMoveTests(unittest.TestCase):
    """The chords of one arc are one move: what is wrong with it is reported once, as for the arc itself."""

    def findings(self, spindle_stopped: bool, clamp_z: float):
        """The findings of one block of one arc move of radius 40, far from the part."""
        program = load_project(PROJECT).program
        program = replace(program, raw_part=replace(program.raw_part, front_z_mm=0, length_outside_mm=-clamp_z, outline=None))
        plan = plan_program(program)
        block = plan.blocks[0]
        start, end = Point(60, -20), Point(60, -40)
        operations = [StopSpindle()] if spindle_stopped else [SetSpindle(SpindleSetting(SpindleMode.CONSTANT_RPM, 500))]
        operations += [Rapid(start), ArcMove(end, Point(60 + 1500 ** 0.5, -30), ArcDirection.CCW, 0.1)]
        self.assertGreater(len(_with_flat_arcs_as_chords([(0, operations[-1])], start)), 2)  # checked as chords
        found = verify_plan(program, replace(plan, blocks=(replace(block, operations=tuple(operations)),)))
        self.places = [finding.position for finding in found if finding.move_number == 2]
        return [finding.kind for finding in found if finding.move_number == 2]

    def test_a_stopped_spindle_is_reported_once(self):
        self.assertEqual(self.findings(True, -200).count(FindingKind.SPINDLE_OFF), 1)
        self.assertEqual(self.places, [Point(60, -40)])  # the end of the arc

    def test_an_arc_behind_the_clamping_plane_is_reported_once(self):
        with mock.patch("wop.core.verify.program_jaws", return_value=(None, None)):  # no jaws: only the clamping plane itself
            found = self.findings(False, -10)
        self.assertEqual(len(found), len(set(found)), found)
        self.assertIn(FindingKind.CLAMP_PLANE, found)


if __name__ == "__main__":
    unittest.main()
