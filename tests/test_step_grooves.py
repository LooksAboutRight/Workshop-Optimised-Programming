"""STEP import of face grooves, recessed faces and cavities: the section is the material at every Z (requirement C21)."""

import math
import unittest

from wop.core.contour_solver import build_contour
from wop.core.sketch.modes import TURNING, problems, sketch_from_contour
from wop.core.turned_profile import StepFace, StepSolid, StepSurface, contour_from_profile, contour_from_section, turned_profile

from .test_step_import import ORIGIN, Z_AXIS, circle, cylinder, end_face


def corners(imported) -> set[tuple[float, float]]:
    """(radius, z) of every piece end."""
    contour = build_contour("import", "import", imported.definition)
    return {(round(p.x, 3), round(p.z, 3)) for s in contour.segments for p in (s.start, s.end)}


def contour_of(imported):
    return build_contour("import", "import", imported.definition)


class FaceGrooveTests(unittest.TestCase):
    def test_a_face_groove_is_in_the_outside_and_leaves_the_centre(self):
        faces = (cylinder(30, 0, 20), end_face(0, 30, False), cylinder(20, 15, 20, inward=True), cylinder(15, 15, 20),
                 end_face(15, 20, True), end_face(20, 30, True))
        profile = turned_profile(StepSolid(faces))
        self.assertEqual(profile.bores, ())
        groove = {(20.0, 0.0), (20.0, -5.0), (15.0, -5.0), (15.0, 0.0), (0.0, 0.0)}
        outside = contour_from_profile(profile)
        self.assertLessEqual(groove, corners(outside))
        self.assertEqual(problems(sketch_from_contour(contour_of(outside)), TURNING), [])
        self.assertEqual(corners(contour_from_section(profile)), corners(outside))

    def test_a_hub_below_the_rim_with_a_bore_right_through(self):
        faces = (
            cylinder(30, 0, 20), cylinder(25, 10, 20, inward=True), cylinder(12, 10, 16), cylinder(5, 0, 16, inward=True),
            end_face(0, 30, False), end_face(10, 25, True), end_face(16, 12, True), end_face(20, 30, True),
        )
        profile = turned_profile(StepSolid(faces))
        section = contour_of(contour_from_section(profile))
        self.assertTrue(section.is_closed)
        self.assertEqual(
            corners(contour_from_section(profile)),
            {(5.0, -20.0), (30.0, -20.0), (30.0, 0.0), (25.0, 0.0), (25.0, -10.0), (12.0, -10.0), (12.0, -4.0), (5.0, -4.0)},
        )
        self.assertEqual(corners(contour_from_profile(profile)), {(5.0, -20.0), (30.0, -20.0), (30.0, 0.0), (25.0, 0.0)})
        self.assertEqual(len(profile.bores), 1)
        self.assertLessEqual({(25.0, -10.0), (12.0, -4.0), (5.0, -20.0)}, corners(contour_from_profile(profile, 0)))

    def test_a_face_groove_with_a_round_bottom(self):
        torus = StepSurface("torus", (0.0, 0.0, 17.5), Z_AXIS, radius=17.5, minor_radius=2.5)

        def quarter(a: float, b: float) -> tuple:
            return tuple((17.5 + 2.5 * math.cos(t), 0.0, 17.5 + 2.5 * math.sin(t)) for t in (a + (b - a) * i / 8 for i in range(9)))

        faces = (
            cylinder(30, 0, 20), end_face(0, 30, False), end_face(20, 30, True),
            cylinder(20, 17.5, 20, inward=True), cylinder(15, 17.5, 20),
            StepFace(torus, False, (quarter(-math.pi / 2, 0.0), quarter(-math.pi, -math.pi / 2))),  # the material is outside the tube
        )
        profile = turned_profile(StepSolid(faces))
        outline = contour_of(contour_from_profile(profile))
        self.assertAlmostEqual(min(p.z for s in outline.segments for p in (s.start, s.end) if 15.0 < p.x < 20.0), -5.0, 3)
        self.assertEqual(problems(sketch_from_contour(outline), TURNING), [])

    def test_a_cavity_open_at_no_face_is_left_out(self):
        faces = (cylinder(30, 0, 40), end_face(0, 30, False), end_face(40, 30, True),
                 cylinder(20, 10, 30, inward=True), cylinder(10, 10, 30), end_face(10, 20, True), end_face(30, 20, False))
        profile = turned_profile(StepSolid(faces))
        self.assertEqual(corners(contour_from_section(profile)), {(0.0, -40.0), (30.0, -40.0), (30.0, 0.0), (0.0, 0.0)})
        self.assertTrue(any("cavity" in message for message in profile.messages))


if __name__ == "__main__":
    unittest.main()
