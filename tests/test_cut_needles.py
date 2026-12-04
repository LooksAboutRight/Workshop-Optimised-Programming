"""A cut on material with loops of no area (a line out and back) drops them after every strip: each split doubled them, and in a bolt project
turned with a left-hand VNMG (found by a contributor) they grew to millions of pieces, so the planning took minutes and gigabytes."""

import time
import unittest
from pathlib import Path

from wop.adapters.project_files import load_project
from wop.core.program_model.program import plan_program

PROJECT = Path(__file__).parent / "data" / "projects" / "bolt_left_hand.wop.json"


class NeedleTests(unittest.TestCase):
    def test_the_bolt_project_plans_in_seconds(self):
        program = load_project(PROJECT).program
        start = time.perf_counter()
        plan_program(program)
        self.assertLess(time.perf_counter() - start, 30)


if __name__ == "__main__":
    unittest.main()
