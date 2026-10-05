# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Printed ZeroBug body parts in their authored common coordinate frame."""

from machinome.node.assembly import AssemblyNode
from machinome.node.stl import StlNode

from .layout import SEAT_GAP


PRINTED_GREY = "#60656B"


class BodyTop(StlNode):
    """The unmodified upper body plate exported by the project."""

    stl_source = "../CAD Files/Body Top.stl"
    color = PRINTED_GREY


class BodyBottom(StlNode):
    """The unmodified lower body plate in the shared body frame."""

    stl_source = "../CAD Files/Body Bot.stl"
    color = PRINTED_GREY


class BodySpacer(StlNode):
    """The unmodified body spacer in the shared body frame."""

    stl_source = "../CAD Files/Spacer.stl"
    color = "#454A50"


class BodyStack(AssemblyNode):
    """The three authored body prints in their common CAD frame."""

    top = BodyTop()
    bottom = BodyBottom()
    spacer = BodySpacer()

    def render(self):
        # Separate coincident exported faces so a mesh kernel can ask whether
        # the independently printed pieces touch without float-noise overlap.
        self.top.translate((0.0, 0.0, SEAT_GAP))
        self.bottom.translate((0.0, 0.0, -SEAT_GAP))
