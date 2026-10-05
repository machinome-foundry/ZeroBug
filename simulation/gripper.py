# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""The authored front gripper with one symmetric opening input."""

from machinome.motion.ports import RotationalPort
from machinome.node.assembly import AssemblyNode
from machinome.node.stl import StlNode
from machinome.simulation import Driver

from .layout import LEFT_CLAW_PIVOT, RIGHT_CLAW_PIVOT, SEAT_GAP


PRINTED_GREY = "#60656B"


class GripperBody(StlNode):
    stl_source = "../CAD Files/gripper_body.stl"
    color = PRINTED_GREY


class LeftClaw(StlNode):
    stl_source = "../CAD Files/gripper_clawL.stl"
    color = "#767C83"


class RightClaw(StlNode):
    stl_source = "../CAD Files/gripper_clawR.stl"
    color = "#767C83"


class LeftClawStage(AssemblyNode):
    claw = LeftClaw()

    def render(self):
        self.claw.translate(tuple(-value for value in LEFT_CLAW_PIVOT))
        self.claw.translate((0.0, 0.0, -SEAT_GAP))


class RightClawStage(AssemblyNode):
    claw = RightClaw()

    def render(self):
        self.claw.translate(tuple(-value for value in RIGHT_CLAW_PIVOT))
        self.claw.translate((0.0, 0.0, -SEAT_GAP))


class Gripper(AssemblyNode):
    """Two independently printed claws turning about their authored roots."""

    opening = RotationalPort(unit="deg")

    body = GripperBody()
    left = LeftClawStage()
    right = RightClawStage()

    def render(self):
        self.left.translate(LEFT_CLAW_PIVOT)
        self.right.translate(RIGHT_CLAW_PIVOT)

    def simulate(self):
        self.left.rotate(self.opening.value / 2.0, (0.0, 0.0, 1.0))
        self.right.rotate(-self.opening.value / 2.0, (0.0, 0.0, 1.0))


class GripperFixture(AssemblyNode):
    """Direct-build harness that binds the gripper's required port."""

    grip = Driver(default=0.0, range=(0.0, 58.0), unit="deg")
    gripper = Gripper()

    def simulate(self):
        self.gripper.opening = self.grip
