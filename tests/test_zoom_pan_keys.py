"""Zoom and pan without a wheel or a middle button (N56, N57), with the real PySide6, offscreen."""

import os
import sys
import unittest

try:
    import PySide6  # noqa: F401
    HAVE_REAL_QT = not hasattr(sys.modules["PySide6"], "_fake")
except ImportError:
    HAVE_REAL_QT = False

if HAVE_REAL_QT:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication, QDialog, QLineEdit, QVBoxLayout

    APP = QApplication.instance() or QApplication([])

from wop.core.geometry import Point
from wop.ui.sketch_constants import TOOL_LINE, TOOL_SELECT
from wop.ui.sketch_session import SketchSession


def shown_in_a_window(test: unittest.TestCase, *widgets):
    """A window with the widgets in it, active, so its shortcuts work."""
    window = QDialog()
    layout = QVBoxLayout(window)
    for widget in widgets:
        layout.addWidget(widget)
    window.resize(700, 600)
    window.show()
    window.activateWindow()
    QTest.qWaitForWindowActive(window)
    test.addCleanup(window.deleteLater)
    test.addCleanup(window.close)
    return window


@unittest.skipUnless(HAVE_REAL_QT, "needs the real PySide6")
class SketchCanvasZoomPanTests(unittest.TestCase):
    def setUp(self):
        from wop.ui.qt.sketch_canvas import SketchCanvas

        self.session = SketchSession()
        self.session.snapping = False
        self.session.set_tool(TOOL_LINE)
        for x, z in ((0, 0), (5, 10)):
            self.session.press(Point(x, z), 0.5)
            self.session.release(Point(x, z), 0.5)
        self.session.cancel()
        self.session.set_tool(TOOL_SELECT)
        self.canvas = SketchCanvas(self.session)
        self.field = QLineEdit()  # something else in the window that has the keyboard
        shown_in_a_window(self, self.canvas, self.field)

    def drag(self, start: QPoint, end: QPoint, modifier) -> None:
        QTest.mousePress(self.canvas, Qt.LeftButton, modifier, start)
        QTest.mouseMove(self.canvas, end)
        QTest.mouseRelease(self.canvas, Qt.LeftButton, modifier, end)

    def test_ctrl_up_and_down_zoom_wherever_the_keyboard_is(self):
        start = self.canvas.scale
        for widget in (self.canvas, self.field):
            widget.setFocus()
            QTest.keyClick(widget, Qt.Key_Up, Qt.ControlModifier)
            self.assertGreater(self.canvas.scale, start)
            QTest.keyClick(widget, Qt.Key_Down, Qt.ControlModifier)
            self.assertAlmostEqual(self.canvas.scale, start)

    def test_ctrl_drag_pans_and_leaves_the_selection(self):
        on_the_line = self.canvas.to_screen(Point(2.5, 5)).toPoint()
        QTest.mouseClick(self.canvas, Qt.LeftButton, Qt.NoModifier, on_the_line)
        selected = set(self.session.selected_pieces)
        before = self.canvas.origin.toPoint()
        self.drag(on_the_line, on_the_line + QPoint(60, 40), Qt.ControlModifier)
        self.assertEqual(self.canvas.origin.toPoint() - before, QPoint(60, 40))
        self.assertEqual(self.session.selected_pieces, selected)
        self.assertEqual(self.session.sketch.points[1].position, Point(0, 0))
        QTest.mouseMove(self.canvas, on_the_line)  # the button is up: the picture stays
        self.assertEqual(self.canvas.origin.toPoint() - before, QPoint(60, 40))

    def test_ctrl_right_drag_adds_a_box_to_the_selection(self):
        self.session.set_tool(TOOL_LINE)
        for x, z in ((20, 0), (25, 10)):  # a second line, apart from the first
            self.session.press(Point(x, z), 0.5)
            self.session.release(Point(x, z), 0.5)
        self.session.set_tool(TOOL_SELECT)
        QTest.mouseClick(self.canvas, Qt.LeftButton, Qt.NoModifier, self.canvas.to_screen(Point(2.5, 5)).toPoint())
        before = self.canvas.origin.toPoint()
        start = self.canvas.to_screen(Point(27, -2)).toPoint()
        end = self.canvas.to_screen(Point(18, 12)).toPoint()
        QTest.mousePress(self.canvas, Qt.RightButton, Qt.ControlModifier, start)
        QTest.mouseMove(self.canvas, end)
        self.assertIsNotNone(self.session.band)
        QTest.mouseRelease(self.canvas, Qt.RightButton, Qt.ControlModifier, end)
        self.assertIsNone(self.session.band)
        self.assertEqual(len(self.session.selected_pieces), 2)
        self.assertEqual(self.canvas.origin.toPoint(), before)

    def test_ctrl_drag_pans_with_a_drawing_tool_and_draws_nothing(self):
        self.session.set_tool(TOOL_LINE)
        pieces = len(self.session.sketch.pieces())
        before = self.canvas.origin.toPoint()
        self.drag(QPoint(100, 100), QPoint(150, 100), Qt.ControlModifier)
        self.assertEqual(self.canvas.origin.toPoint() - before, QPoint(50, 0))
        self.assertEqual((self.session.pending, len(self.session.sketch.pieces())), ([], pieces))


@unittest.skipUnless(HAVE_REAL_QT, "needs the real PySide6")
class PictureZoomKeyTests(unittest.TestCase):
    def test_ctrl_up_and_down_zoom_the_2d_picture(self):
        from wop.ui.qt.overlay_svg import OverlaySvgWidget

        picture = OverlaySvgWidget()
        picture.load(b'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"/>')
        field = QLineEdit()
        shown_in_a_window(self, picture, field)
        field.setFocus()
        QTest.keyClick(field, Qt.Key_Up, Qt.ControlModifier)
        self.assertGreater(picture._view.zoom, 1.0)
        QTest.keyClick(field, Qt.Key_Down, Qt.ControlModifier)
        self.assertAlmostEqual(picture._view.zoom, 1.0)

    def test_only_the_picture_that_is_shown_zooms(self):
        from PySide6.QtWidgets import QStackedWidget

        from wop.ui.qt.gl_view import GLSceneView
        from wop.ui.qt.overlay_svg import OverlaySvgWidget

        stack = QStackedWidget()
        picture, solid = OverlaySvgWidget(), GLSceneView()
        picture.load(b'<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100"/>')
        stack.addWidget(picture)
        stack.addWidget(solid)
        window = shown_in_a_window(self, stack)
        QTest.keyClick(window, Qt.Key_Up, Qt.ControlModifier)
        self.assertGreater(picture._view.zoom, 1.0)
        self.assertEqual(solid.camera.zoom, 1.0)


if __name__ == "__main__":
    unittest.main()
