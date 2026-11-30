"""Zoom a drawing with the keyboard (requirement N56), for a computer whose mouse has no wheel."""

from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QPointF
from PySide6.QtGui import QCursor, QKeySequence, QShortcut
from PySide6.QtWidgets import QWidget

from .qt_constants import ZOOM_IN_KEYS, ZOOM_OUT_KEYS


def add_zoom_keys(widget: QWidget, zoom: Callable[[int], None]) -> None:
    """While `widget` is shown in the active window, the keys call `zoom` with one step in (+1) or out (-1), wherever the
    keyboard focus is in that window."""
    for keys, notches in ((ZOOM_IN_KEYS, 1), (ZOOM_OUT_KEYS, -1)):
        QShortcut(QKeySequence(keys), widget).activated.connect(lambda n=notches: zoom(n))


def zoom_point(widget: QWidget) -> QPointF:
    """The place a zoom by key goes round: the mouse when it is over the widget, else the middle of the widget."""
    mouse = QPointF(widget.mapFromGlobal(QCursor.pos()))
    if 0 <= mouse.x() < widget.width() and 0 <= mouse.y() < widget.height():
        return mouse
    return QPointF(widget.width() / 2, widget.height() / 2)
