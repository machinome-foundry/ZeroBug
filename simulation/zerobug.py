# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Driven whole-machine simulation for the ZeroBug hexapod."""

from machinome.math import cos, sin
from machinome.motion.ports import RotationalPort
from machinome.node.assembly import AssemblyNode
from machinome.simulation import Driver, Instruction

from .body import BodyStack
from .gripper import Gripper
from .kinematics import solve_leg, world_to_body
from .layout import (
    BODY_CAD_TO_HIP,
    FOOT_TARGETS,
    GRIPPER_ORIGIN,
    HIP_POSITIONS,
    STEP_HEIGHT,
    TRIPOD_PHASES,
)
from .leg import LeftLeg, RightLeg


MAX_STRIDE = 20.0


class Chassis(AssemblyNode):
    """The common-frame body stack and front gripper."""

    grip = RotationalPort(unit="deg")

    body = BodyStack()
    gripper = Gripper()

    def render(self):
        self.gripper.translate(GRIPPER_ORIGIN)

    def simulate(self):
        self.gripper.opening = self.grip.value


class ZeroBug(AssemblyNode):
    """A seven-control kinematic model of the complete ZeroBug robot."""

    height = Driver(default=40.0, range=(25.0, 55.0), unit="mm")
    roll = Driver(default=0.0, range=(-12.0, 12.0), unit="deg")
    pitch = Driver(default=0.0, range=(-12.0, 12.0), unit="deg")
    yaw = Driver(default=0.0, range=(-18.0, 18.0), unit="deg")
    stride = Driver(default=0.0, range=(0.0, MAX_STRIDE), unit="mm")
    gait_phase = Driver(default=0.0, range=(0.0, 360.0), unit="deg")
    grip = Driver(default=0.0, range=(0.0, 58.0), unit="deg")

    instructions = {
        "Rest": Instruction(
            {"height": 25.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
             "stride": 0.0, "gait_phase": 0.0, "grip": 0.0},
            duration=1.0,
        ),
        "Stand": Instruction(
            {"height": 40.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
             "stride": 0.0, "gait_phase": 0.0, "grip": 0.0},
            duration=1.0,
        ),
        "Crouch": Instruction(
            {"height": 28.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
             "stride": 0.0, "gait_phase": 0.0},
            duration=1.0,
        ),
        "Walk": Instruction(
            {"height": 40.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
             "stride": 6.0, "gait_phase": 0.0},
            duration=1.0,
        ),
        "Turn": Instruction(
            {"height": 40.0, "roll": 0.0, "pitch": 0.0, "yaw": 2.0,
             "stride": 0.0, "gait_phase": 180.0},
            duration=1.0,
        ),
        "Present": Instruction(
            {"height": 40.0, "roll": 0.0, "pitch": 0.0, "yaw": 0.0,
             "stride": 0.0, "gait_phase": 0.0, "grip": 58.0},
            duration=1.0,
        ),
    }

    chassis = Chassis()
    left_front = LeftLeg()
    left_middle = LeftLeg()
    left_rear = LeftLeg()
    right_rear = RightLeg()
    right_middle = RightLeg()
    right_front = RightLeg()

    def _place_in_body_frame(self, node, hip_xy=None):
        if hip_xy is not None:
            node.translate((hip_xy[0], hip_xy[1], -BODY_CAD_TO_HIP))
        node.rotate(self.roll, (1.0, 0.0, 0.0))
        node.rotate(self.pitch, (0.0, 1.0, 0.0))
        node.rotate(self.yaw, (0.0, 0.0, 1.0))
        node.translate((0.0, 0.0, self.height + BODY_CAD_TO_HIP))

    def simulate(self):
        self.chassis.grip = self.grip
        self._place_in_body_frame(self.chassis)

        legs = (
            self.left_front,
            self.left_middle,
            self.left_rear,
            self.right_rear,
            self.right_middle,
            self.right_front,
        )
        for leg, hip_xy, nominal, phase_offset in zip(
            legs, HIP_POSITIONS, FOOT_TARGETS, TRIPOD_PHASES
        ):
            phase = self.gait_phase + 360.0 * self.time + phase_offset
            foot_target = (
                nominal[0],
                nominal[1] + self.stride * cos(phase),
                nominal[2]
                + STEP_HEIGHT * (self.stride / MAX_STRIDE)
                * (0.5 + 0.5 * sin(phase)),
            )
            angles = solve_leg(
                world_to_body(
                    foot_target,
                    self.height,
                    self.roll,
                    self.pitch,
                    self.yaw,
                ),
                hip_xy,
            )
            leg.coxa_angle = angles[0]
            leg.femur_angle = angles[1]
            leg.tibia_angle = angles[2]
            self._place_in_body_frame(leg, hip_xy)
