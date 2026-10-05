# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Builder-supplied hardware represented from catalogue dimensions."""

import cadquery as cq

from machinome.node.cadquery import CadQueryNode

from .layout import (
    SERVO_CASE,
    SERVO_CASE_CENTER_X,
    SERVO_HORN_BASE_Y,
    SERVO_HORN_THICKNESS,
    SERVO_SEAT_CLEARANCE,
    SERVO_SHAFT_LENGTH,
)


class EmaxES08AII(CadQueryNode):
    """Nominal ES08AII case, output shaft, and horn envelope.

    The shaft axis is local +Y at X=Z=0, matching the product frame recovered
    from the two independent upstream visualizer occurrences. Placement
    belongs to the joint assembly. Cable, mounting tabs, fasteners, splines,
    and cosmetic fillets are omitted so the solid is a conservative case and
    output envelope rather than a false copy of the manufacturer's moulding.
    """

    color = "#16191D"
    angular_deflection = 0.5

    def render(self):
        nominal_length, height, nominal_width = SERVO_CASE
        length = nominal_length - 2.0 * SERVO_SEAT_CLEARANCE
        width = nominal_width - 2.0 * SERVO_SEAT_CLEARANCE
        case = (
            cq.Workplane("XY")
            .box(length, height, width, centered=(True, False, True))
            .edges()
            .fillet(1.0)
            .translate((SERVO_CASE_CENTER_X, 0.0, 0.0))
        )
        shaft_solid = cq.Solid.makeCylinder(
            2.0,
            SERVO_SHAFT_LENGTH,
            cq.Vector(0.0, height, 0.0),
            cq.Vector(0.0, 1.0, 0.0),
        )
        horn_solid = cq.Solid.makeCylinder(
            5.0,
            SERVO_HORN_THICKNESS,
            cq.Vector(0.0, SERVO_HORN_BASE_Y, 0.0),
            cq.Vector(0.0, 1.0, 0.0),
        )
        return case.union(cq.Workplane().newObject([shaft_solid])).union(
            cq.Workplane().newObject([horn_solid])
        )
