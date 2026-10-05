# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Handed three-joint leg stacks using ZeroBug's authored STL frames."""

from machinome.motion.ports import RotationalPort
from machinome.node.assembly import AssemblyNode
from machinome.node.stl import StlNode
from machinome.simulation import Driver

from .hardware import EmaxES08AII
from .layout import COXA_LENGTH, FEMUR_LENGTH, SEAT_GAP


PRINTED_GREY = "#60656B"
FOOT_GREY = "#272B2F"


class CoxaPrint(StlNode):
    stl_source = "../CAD Files/Coxa.stl"
    color = PRINTED_GREY


class MirroredCoxaPrint(CoxaPrint):
    """The right-hand Coxa reading used by the upstream simulator."""

    def adjust(self, mesh):
        mirrored = mesh.copy()
        mirrored.apply_scale((1.0, 1.0, -1.0))
        if mirrored.volume < 0:
            mirrored.invert()
        return mirrored


class FemurPrint(StlNode):
    stl_source = "../CAD Files/femur.stl"
    color = PRINTED_GREY


class TibiaPrint(StlNode):
    stl_source = "../CAD Files/Tibia.stl"
    color = PRINTED_GREY


class MirroredTibiaPrint(TibiaPrint):
    """The left-hand Tibia reading used by the upstream simulator."""

    def adjust(self, mesh):
        mirrored = mesh.copy()
        mirrored.apply_scale((1.0, 1.0, -1.0))
        if mirrored.volume < 0:
            mirrored.invert()
        return mirrored


class SockPrint(StlNode):
    stl_source = "../CAD Files/Sock.stl"
    color = FOOT_GREY


class MirroredSockPrint(SockPrint):
    """The left-hand foot reading used by the upstream simulator."""

    def adjust(self, mesh):
        mirrored = mesh.copy()
        mirrored.apply_scale((1.0, 1.0, -1.0))
        if mirrored.volume < 0:
            mirrored.invert()
        return mirrored


class LeftTibiaStage(AssemblyNode):
    tibia = MirroredTibiaPrint()
    foot = MirroredSockPrint()
    tibia_servo = EmaxES08AII()

    def render(self):
        self.foot.translate((0.0, 0.0, -SEAT_GAP))
        self.tibia_servo.rotate(-90.0, (0.0, 1.0, 0.0))
        for part in (self.tibia, self.foot, self.tibia_servo):
            part.rotate(180.0, (0.0, 0.0, 1.0))
            part.rotate(90.0, (0.0, 1.0, 0.0))
            part.translate((0.0, 15.0, 0.0))

class RightTibiaStage(AssemblyNode):
    tibia = TibiaPrint()
    foot = SockPrint()
    tibia_servo = EmaxES08AII()

    def render(self):
        self.foot.translate((0.0, 0.0, SEAT_GAP))
        self.tibia_servo.rotate(90.0, (0.0, 1.0, 0.0))
        for part in (self.tibia, self.foot, self.tibia_servo):
            part.rotate(-90.0, (0.0, 1.0, 0.0))
            part.translate((0.0, -15.0, 0.0))

class LeftFemurStage(AssemblyNode):
    tibia_angle = RotationalPort(unit="deg")

    femur = FemurPrint()
    tibia_stage = LeftTibiaStage()

    def render(self):
        self.femur.translate((14.0, 0.0, 0.0))
        self.femur.rotate(180.0, (1.0, 0.0, 0.0))
        self.femur.rotate(-90.0, (0.0, 0.0, 1.0))
        self.tibia_stage.translate((FEMUR_LENGTH, 0.0, 0.0))

    def simulate(self):
        self.tibia_stage.rotate(
            -90.0 - self.tibia_angle.value,
            (0.0, 1.0, 0.0),
        )


class RightFemurStage(AssemblyNode):
    tibia_angle = RotationalPort(unit="deg")

    femur = FemurPrint()
    tibia_stage = RightTibiaStage()

    def render(self):
        self.femur.translate((14.0, 44.0, 0.0))
        self.femur.rotate(180.0, (1.0, 0.0, 0.0))
        self.femur.rotate(180.0, (0.0, 1.0, 0.0))
        self.femur.rotate(180.0, (1.0, 0.0, 0.0))
        self.femur.rotate(-90.0, (0.0, 0.0, 1.0))
        self.tibia_stage.translate((FEMUR_LENGTH, 0.0, 0.0))

    def simulate(self):
        self.tibia_stage.rotate(
            -90.0 - self.tibia_angle.value,
            (0.0, 1.0, 0.0),
        )


class LeftCoxaAssembly(AssemblyNode):
    """Printed Coxa plus the two STEP-placed servos for a left leg."""

    coxa = CoxaPrint()
    hip_servo = EmaxES08AII()
    femur_servo = EmaxES08AII()

    def render(self):
        self.hip_servo.rotate(90.0, (1.0, 0.0, 0.0))
        self.femur_servo.rotate(
            120.0,
            (0.577350269, 0.577350269, -0.577350269),
        )
        self.femur_servo.translate((-15.1, -11.6, 3.0))


class RightCoxaAssembly(AssemblyNode):
    """Printed Coxa plus the two STEP-placed servos for a right leg."""

    coxa = MirroredCoxaPrint()
    hip_servo = EmaxES08AII()
    femur_servo = EmaxES08AII()

    def render(self):
        self.hip_servo.rotate(-90.0, (1.0, 0.0, 0.0))
        self.femur_servo.rotate(
            -120.0,
            (0.577350269, 0.577350269, 0.577350269),
        )
        self.femur_servo.translate((-15.1, -11.6, -3.0))


class LeftHipStage(AssemblyNode):
    femur_angle = RotationalPort(unit="deg")
    tibia_angle = RotationalPort(unit="deg")

    coxa_assembly = LeftCoxaAssembly()
    femur_stage = LeftFemurStage()

    def render(self):
        self.coxa_assembly.translate((0.0, 0.0, -3.0))
        self.coxa_assembly.rotate(-90.0, (0.0, 0.0, 1.0))
        self.femur_stage.translate((-COXA_LENGTH, 0.0, 0.0))

    def simulate(self):
        self.femur_stage.rotate(
            180.0 - self.femur_angle.value,
            (0.0, 1.0, 0.0),
        )
        self.femur_stage.tibia_angle = self.tibia_angle.value


class RightHipStage(AssemblyNode):
    femur_angle = RotationalPort(unit="deg")
    tibia_angle = RotationalPort(unit="deg")

    coxa_assembly = RightCoxaAssembly()
    femur_stage = RightFemurStage()

    def render(self):
        self.coxa_assembly.rotate(180.0, (0.0, 1.0, 0.0))
        self.coxa_assembly.translate((0.0, 0.0, -3.0))
        self.coxa_assembly.rotate(-90.0, (0.0, 0.0, 1.0))
        self.femur_stage.translate((-COXA_LENGTH, 0.0, 0.0))

    def simulate(self):
        self.femur_stage.rotate(
            180.0 - self.femur_angle.value,
            (0.0, 1.0, 0.0),
        )
        self.femur_stage.tibia_angle = self.tibia_angle.value


class LeftLeg(AssemblyNode):
    coxa_angle = RotationalPort(unit="deg")
    femur_angle = RotationalPort(unit="deg")
    tibia_angle = RotationalPort(unit="deg")

    hip_stage = LeftHipStage()

    def simulate(self):
        self.hip_stage.rotate(self.coxa_angle.value, (0.0, 0.0, 1.0))
        self.hip_stage.femur_angle = self.femur_angle.value
        self.hip_stage.tibia_angle = self.tibia_angle.value


class RightLeg(AssemblyNode):
    coxa_angle = RotationalPort(unit="deg")
    femur_angle = RotationalPort(unit="deg")
    tibia_angle = RotationalPort(unit="deg")

    hip_stage = RightHipStage()

    def simulate(self):
        yaw = self.coxa_angle.value + 180.0
        self.hip_stage.rotate(yaw, (0.0, 0.0, 1.0))
        self.hip_stage.femur_angle = self.femur_angle.value
        self.hip_stage.tibia_angle = self.tibia_angle.value


class LegPairFixture(AssemblyNode):
    """Direct-build harness for the two authored handed leg stacks."""

    coxa = Driver(default=0.0, range=(-65.0, 65.0), unit="deg")
    femur = Driver(default=-40.0, range=(-100.0, 100.0), unit="deg")
    tibia = Driver(default=32.0, range=(-100.0, 100.0), unit="deg")

    left = LeftLeg()
    right = RightLeg()

    def render(self):
        self.right.translate((0.0, 150.0, 0.0))

    def simulate(self):
        for leg in (self.left, self.right):
            leg.coxa_angle = self.coxa
            leg.femur_angle = self.femur
            leg.tibia_angle = self.tibia
