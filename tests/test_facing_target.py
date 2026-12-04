"""The target Z of a new facing block is a preference (X20), and a finished face at Z0 with stock in front of it is made with the raw
part's front Z: the facing takes the stock off and the checks see it."""

from __future__ import annotations

import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from wop.adapters.project_files import load_project
from wop.core.blocks import facing
from wop.core.program_model.operations import LinearMove, SpindleMode, SpindleSetting
from wop.core.program_model.program import plan_program

PROJECT = Path(__file__).resolve().parent.parent / "examples" / "blocks" / "facing.wop.json"


class FacingTargetTests(unittest.TestCase):
    def test_a_new_block_takes_the_preference(self):
        spindle = SpindleSetting(SpindleMode.CONSTANT_RPM, 1000)
        with mock.patch.object(facing, "FACING_TARGET_Z_MM", 0):
            self.assertEqual(facing.FacingBlock.example("f", 1, spindle).target_z_mm, 0)

    def test_front_z_is_the_stock_on_a_face_at_z0(self):
        program = load_project(PROJECT).program
        program = replace(program, raw_part=replace(program.raw_part, front_z_mm=2), blocks=tuple(replace(b, target_z_mm=0) for b in program.blocks))
        block = plan_program(program).blocks[0]
        self.assertAlmostEqual(block.residual_before.bounds.max_z, 2)  # the checks and the picture have the stock
        here, levels = None, []
        for operation in block.operations:
            end = getattr(operation, "end", None)
            if isinstance(operation, LinearMove) and here is not None and abs(end.z - here.z) < 1e-9 and abs(end.x - here.x) > 1:
                levels.append(round(end.z, 6))
            here = end if end is not None else here
        self.assertEqual(levels[-1], 0)
        self.assertTrue(all(0 <= level < 2 for level in levels), levels)


if __name__ == "__main__":
    unittest.main()
