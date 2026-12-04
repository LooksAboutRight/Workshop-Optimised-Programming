"""A STEP part imported into a drawn raw part: the whole half section, with the clamping plane kept (requirement C20)."""

import unittest
from pathlib import Path

from wop.adapters.step_files import read_step
from wop.core.constants import CLAMP_PLANE_POINT
from wop.core.program_model.raw_outline import raw_part_from_outline, starting_sketch
from wop.core.program_model.raw_part import RawPart
from wop.core.sketch.modes import RAW_PART, contour_from_sketch
from wop.core.turned_profile import StepSolid, turned_profile
from wop.ui.sketch_session import SketchSession
from wop.ui.sketch_target import SketchTarget

from .test_step_import import cylinder, end_face

BUSHING = Path(__file__).parent / "data" / "step" / "bushing_stepped_bore.step"  # d50 x 40, bore d30 x 15 from one end, d20 through


def raw_session(stick_out: float) -> SketchSession:
    """A raw part sketch of a bar whose clamping plane is `stick_out` behind its front."""
    bar = RawPart("steel", 60.0, stick_out, 0.0, 200.0, 2.0)
    sketch = starting_sketch(bar, 2.0 - stick_out - 20.0)
    return SketchSession(sketch, SketchTarget(RAW_PART, "Raw part", None, (), 1, lambda contour: None))


def raw_part(session: SketchSession) -> RawPart:
    return raw_part_from_outline("steel", contour_from_sketch(session.sketch, RAW_PART, "raw_part", "Raw part"))


class StepRawPartTests(unittest.TestCase):
    def test_a_through_bore_gives_a_closed_hollow_piece(self):
        for front in (True, False):
            with self.subTest(front=front):
                session = raw_session(30.0)
                messages = session.load_profile(turned_profile(read_step(BUSHING), front))
                raw = raw_part(session)
                self.assertAlmostEqual(raw.outer_diameter_mm, 50.0, 3)
                self.assertAlmostEqual(raw.length_mm, 40.0, 3)
                self.assertAlmostEqual(raw.inner_diameter_mm, 20.0, 3)
                self.assertAlmostEqual(raw.length_outside_mm, 30.0, 3)
                self.assertAlmostEqual(raw.front_z_mm, 0.0, 3)
                self.assertTrue(raw.outline.is_closed)
                self.assertTrue(any("clamping plane was kept" in m for m in messages))

    def test_blind_bores_give_an_open_outline_from_the_axis_to_the_axis(self):
        faces = (
            cylinder(20, 0, 50), end_face(0, 20, False), end_face(50, 20, True),
            cylinder(5, 40, 50, inward=True), end_face(40, 5, True),
            cylinder(8, 0, 12, inward=True), end_face(12, 8, False),
        )
        session = raw_session(25.0)
        session.load_profile(turned_profile(StepSolid(faces)))
        contour = raw_part(session).outline
        self.assertFalse(contour.is_closed)
        self.assertAlmostEqual(contour.segments[0].start.x, 0.0, 6)
        self.assertAlmostEqual(contour.segments[-1].end.x, 0.0, 6)
        corners = {(round(p.x, 3), round(p.z, 3)) for s in contour.segments for p in (s.start, s.end)}
        self.assertLessEqual({(5.0, 0.0), (5.0, -10.0), (0.0, -10.0), (8.0, -50.0), (8.0, -38.0), (0.0, -38.0)}, corners)

    def test_a_part_shorter_than_the_stick_out_asks_for_the_clamping_plane(self):
        session = raw_session(80.0)
        messages = session.load_profile(turned_profile(read_step(BUSHING)))
        self.assertNotIn(CLAMP_PLANE_POINT, session.sketch.labels)
        self.assertTrue(any("longer than this part" in m for m in messages))


if __name__ == "__main__":
    unittest.main()
