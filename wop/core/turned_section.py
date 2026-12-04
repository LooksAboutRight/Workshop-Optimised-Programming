"""The half section of a turned part from the pieces of its profile (requirements C19, C20).

At every Z the material is a set of rings: from the axis to the outer envelope, less the voids. A void lies under a face that
looks at the axis, down to the next face that looks away from it (the inner wall of a face groove), or to the axis (a bore).
The boundary of that material is the section: the pieces of the faces along Z, and across the axis the parts where the
material differs on the two sides. It is exact for bores, face grooves, recessed faces and cavities alike.

A span is anything with `z1`, `z2`, `at(z)` and `inward` (`turned_profile._Span`).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

from .constants import STEP_ENVELOPE_TOLERANCE_MM

ZR = tuple[float, float]
Ring = tuple[Any, Any]  # (the span under the ring, None: the axis; the span over it)
SAME_Z = 1e-8


@dataclass(frozen=True)
class Edge:
    """A piece of the section: its two ends, and the span it follows (None: a straight piece across the axis)."""

    a: ZR
    b: ZR
    span: Any = None

    def reversed(self) -> Edge:
        return Edge(self.b, self.a, self.span)


def _rings(z: float, outer: Any, round_spans: Sequence[Any]) -> list[Ring]:
    """The material at z, from the axis outwards."""
    top = outer.at(z)
    faces: list[Any] = []
    for span in sorted((s for s in round_spans if s.z1 < z < s.z2), key=lambda s: s.at(z)):
        if span.at(z) < top - STEP_ENVELOPE_TOLERANCE_MM and not (faces and span.at(z) - faces[-1].at(z) <= STEP_ENVELOPE_TOLERANCE_MM):
            faces.append(span)
    rings: list[Ring] = []
    under = None
    for index, face in enumerate(faces):
        if not face.inward:
            continue
        floor = faces[index - 1] if index else None
        if floor is not None:
            if floor.inward:
                continue
            rings.append((under, floor))
        under = face
    rings.append((under, outer))
    return rings


def _across(z: float, left: list[ZR], right: list[ZR]) -> list[Edge]:
    """The straight pieces at z: where there is material on one side only."""
    values = sorted({v for ring in left + right for v in ring})
    edges: list[Edge] = []
    previous = 0  # the side with the material of the piece below: -1 left, 1 right, 0 none or both
    for low, high in zip(values, values[1:]):
        middle = (low + high) / 2
        side = int(any(a < middle < b for a, b in right)) - int(any(a < middle < b for a, b in left))
        if side and high - low <= STEP_ENVELOPE_TOLERANCE_MM / 5:
            continue
        if side and side == previous and abs(edges[-1].b[1] - low) <= STEP_ENVELOPE_TOLERANCE_MM / 5:
            edges[-1] = Edge(edges[-1].a, (z, high))
        elif side:
            edges.append(Edge((z, low), (z, high)))
        previous = side
    return edges


def section_edges(outer_runs: Sequence[tuple[Any, float, float]], round_spans: Sequence[Any]) -> list[Edge]:
    """The boundary of the material, in no order. `outer_runs`: the outer envelope as (span or None, z from, z to)."""
    marks = sorted({z for span, a, b in outer_runs for z in (a, b)} | {z for s in round_spans for z in (s.z1, s.z2)})
    marks = [z for z in marks if outer_runs[0][1] - SAME_Z <= z <= outer_runs[-1][2] + SAME_Z]
    cuts = marks[:1]
    for z in marks[1:]:
        if z - cuts[-1] > SAME_Z:
            cuts.append(z)
    slices: list[tuple[float, float, list[Ring]]] = []
    for a, b in zip(cuts, cuts[1:]):
        middle = (a + b) / 2
        outer = next((span for span, low, high in outer_runs if low <= middle <= high), None)
        slices.append((a, b, [] if outer is None else _rings(middle, outer, round_spans)))

    stretches: dict[int, list[list[Any]]] = {}  # per span: [span, z from, z to], joined where it goes on
    for a, b, rings in slices:
        for span in (s for ring in rings for s in ring if s is not None):
            own = stretches.setdefault(id(span), [])
            if own and abs(own[-1][2] - a) <= SAME_Z:
                own[-1][2] = b
            else:
                own.append([span, a, b])
    edges = [Edge((a, span.at(a)), (b, span.at(b)), span) for own in stretches.values() for span, a, b in own]

    def heights(rings: list[Ring], z: float) -> list[ZR]:
        return [(0.0 if under is None else under.at(z), over.at(z)) for under, over in rings]

    for index, z in enumerate(cuts):
        left = heights(slices[index - 1][2], z) if index else []
        right = heights(slices[index][2], z) if index < len(slices) else []
        edges += _across(z, left, right)
    return edges


def chains_of(edges: Sequence[Edge]) -> list[list[Edge]]:
    """The edges joined at their ends into outlines, each in order. An open one starts at its end of lower Z."""
    ends: list[ZR] = []

    def node(point: ZR) -> int:
        for index, other in enumerate(ends):
            if math.dist(point, other) <= STEP_ENVELOPE_TOLERANCE_MM:
                return index
        ends.append(point)
        return len(ends) - 1

    joints = [(node(edge.a), node(edge.b)) for edge in edges]
    at: dict[int, list[int]] = {}
    for index, (a, b) in enumerate(joints):
        if a == b:
            continue  # too short to matter
        at.setdefault(a, []).append(index)
        at.setdefault(b, []).append(index)
    unused = {index for index, (a, b) in enumerate(joints) if a != b}
    chains: list[list[Edge]] = []

    def walk(start: int) -> None:
        chain: list[Edge] = []
        here = start
        while True:
            index = next((i for i in at.get(here, ()) if i in unused), None)
            if index is None:
                break
            unused.discard(index)
            a, b = joints[index]
            chain.append(edges[index] if a == here else edges[index].reversed())
            here = b if a == here else a
        if chain:
            chains.append(chain)

    for start in sorted((n for n, found in at.items() if len(found) == 1), key=lambda n: ends[n][0]):
        walk(start)
    while unused:
        walk(joints[min(unused)][0])
    return chains


def extent(chain: Sequence[Edge], value: Callable[[ZR], float]) -> tuple[float, float]:
    """The lowest and highest of a coordinate over the ends of a chain."""
    found = [value(point) for edge in chain for point in (edge.a, edge.b)]
    return min(found), max(found)


def split_section(chain: list[Edge]) -> tuple[list[Edge], list[list[Edge]]]:
    """(the outside with the end faces, the bores) of the section. A bore begins at the innermost point of an end face;
    both are returned with the outside from back to front, each bore from lower to higher Z."""
    z_min, z_max = extent(chain, lambda p: p[0])
    closed = math.dist(chain[0].a, chain[-1].b) <= STEP_ENVELOPE_TOLERANCE_MM
    corners = [edge.a for edge in chain] + ([] if closed else [chain[-1].b])

    def mouth(z: float) -> int:
        on_face = [i for i, p in enumerate(corners) if abs(p[0] - z) <= STEP_ENVELOPE_TOLERANCE_MM]
        return min(on_face, key=lambda i: corners[i][1])

    back, front = mouth(z_min), mouth(z_max)
    if not closed:
        if back > front:  # walked the other way round
            return split_section([edge.reversed() for edge in reversed(chain)])
        bores = [list(chain[:back]), list(chain[front:])]
        return chain[back:front], [_rising(bore) for bore in bores if bore]
    one = chain[back:front] if back < front else chain[back:] + chain[:front]
    other = chain[front:back] if front < back else chain[front:] + chain[:back]
    if extent(one, lambda p: p[1])[1] < extent(other, lambda p: p[1])[1]:
        one, other = [e.reversed() for e in reversed(other)], [e.reversed() for e in reversed(one)]
    return one, [_rising(other)]


def _rising(chain: list[Edge]) -> list[Edge]:
    return chain if chain[0].a[0] <= chain[-1].b[0] else [edge.reversed() for edge in reversed(chain)]
