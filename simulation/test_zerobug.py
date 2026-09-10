# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Whole-machine contracts for the driven ZeroBug model."""

from itertools import combinations

import numpy as np

from solid_node.motion.ports import declared_ports
from solid_node.simulation import (
    ScenarioTest,
    qualified_drivers,
    qualified_instructions,
)
from solid_node.test import TestCase, testing_instant

from .layout import FOOT_TARGETS, LEG_NAMES
from .seats import COXA_SEAT_CONTACTS
from .zerobug import ZeroBug


def rigid_parts(node, prefix=""):
    """Return path-addressed topmost rigid parts using the public tree."""

    found = []
    for child in node.children:
        path = f"{prefix}.{child.name}" if prefix else child.name
        if child.rigid:
            found.append((path, child))
        else:
            found.extend(rigid_parts(child, path))
    return found


def bounds_overlap(first, second):
    return bool(
        np.all(first[1] >= second[0]) and np.all(second[1] >= first[0])
    )


class ZeroBugTest(TestCase):
    node = ZeroBug

    def test_root_contains_chassis_and_six_named_legs(self):
        self.assertEqual(
            {child.name for child in self.node.children},
            {"chassis", *LEG_NAMES},
        )

    def test_root_publishes_only_the_seven_intent_controls(self):
        self.assertEqual(
            set(qualified_drivers(self.node)),
            {"height", "roll", "pitch", "yaw", "stride", "gait_phase", "grip"},
        )

    def test_every_leg_joint_port_is_bound(self):
        for name in LEG_NAMES:
            leg = getattr(self.node, name)
            self.assertEqual(
                set(declared_ports(type(leg))),
                {"coxa_angle", "femur_angle", "tibia_angle"},
            )
            for port in (leg.coxa_angle, leg.femur_angle, leg.tibia_angle):
                self.assertIsNotNone(port.value)

    def test_default_feet_land_at_firmware_targets(self):
        for name, target in zip(LEG_NAMES, FOOT_TARGETS):
            foot = (
                getattr(self.node, name)
                .hip_stage.femur_stage.tibia_stage.foot.mesh
            )
            lowest = foot.vertices[foot.vertices[:, 2] <= foot.bounds[0, 2] + 0.2]
            contact = lowest.mean(axis=0)
            self.assertTrue(np.allclose(contact, target, atol=0.5))

    def test_opposite_middle_feet_are_mirrored(self):
        left = self.node.left_middle.hip_stage.femur_stage.tibia_stage.foot.mesh
        right = self.node.right_middle.hip_stage.femur_stage.tibia_stage.foot.mesh
        left_low = left.vertices[left.vertices[:, 2] <= left.bounds[0, 2] + 0.2].mean(axis=0)
        right_low = right.vertices[right.vertices[:, 2] <= right.bounds[0, 2] + 0.2].mean(axis=0)
        self.assertTrue(np.allclose(left_low, (-right_low[0], right_low[1], right_low[2]), atol=0.5))

    @testing_instant(0.25)
    def test_tripods_are_half_a_cycle_apart(self):
        self.node.set_state(stride=20.0, gait_phase=0.0, time=0.25)
        first = self.node.left_front.hip_stage.femur_stage.tibia_stage.foot.mesh
        second = self.node.left_middle.hip_stage.femur_stage.tibia_stage.foot.mesh
        self.assertAlmostEqual(first.bounds[0, 2], 20.0, delta=0.5)
        self.assertAlmostEqual(second.bounds[0, 2], 0.0, delta=0.5)

    def test_instruction_demo_is_complete(self):
        self.assertEqual(
            set(qualified_instructions(self.node)),
            {"Rest", "Stand", "Crouch", "Walk", "Turn", "Present"},
        )


class ZeroBugScenarioTest(ScenarioTest):
    node = ZeroBug
    dt = 0.25
    meshes = True

    def test_demo_preserves_the_attachment_inventory(self):
        sim = self.simulation()
        instant = 0.0
        samples = []

        def assert_inventory():
            parts = rigid_parts(self.node)
            bounds = {path: part.mesh.bounds for path, part in parts}
            expected = {frozenset(pair) for pair in COXA_SEAT_CONTACTS}
            observed_expected = set()
            for (first_path, first), (second_path, second) in combinations(parts, 2):
                if not bounds_overlap(bounds[first_path], bounds[second_path]):
                    continue
                pair = frozenset((first_path, second_path))
                if pair in expected:
                    self.assertIntersectVolumeAbove(first, second, 250.0)
                    observed_expected.add(pair)
                else:
                    try:
                        self.assertNotIntersecting(first, second)
                    except AssertionError as error:
                        raise AssertionError(
                            f"unexpected contact at t={sim.time}: "
                            f"{first_path} / {second_path}: {error}"
                        ) from error
            self.assertEqual(observed_expected, expected)
            samples.append(sim.time)

        for name in ("Rest", "Stand", "Crouch", "Walk", "Turn", "Present"):
            sim.at(instant).trigger(name)
            instant += 1.0
        sim.every(0.25, assert_inventory)
        sim.run(instant)
        self.assertEqual(len(samples), 24)

    def test_demo_instructions_land_exactly(self):
        sim = self.simulation()
        instructions = qualified_instructions(self.node)
        arrivals = []
        instant = 0.0

        for name in ("Rest", "Stand", "Crouch", "Walk", "Turn", "Present"):
            instruction = instructions[name][2]
            sim.at(instant).trigger(name)
            instant += instruction.duration

            def record(current, expected=instruction.targets):
                arrivals.append(
                    all(current.state[key] == value for key, value in expected.items())
                )

            sim.at(instant).run(record)

        sim.run(instant)
        self.assertEqual(arrivals, [True] * 6)

    def test_present_opens_the_claws_without_detaching_the_gripper(self):
        sim = self.simulation()
        gripper = self.node.chassis.gripper
        closed_span = np.linalg.norm(
            gripper.left.claw.mesh.centroid - gripper.right.claw.mesh.centroid
        )
        closed_mount = np.linalg.norm(
            gripper.body.mesh.centroid - self.node.chassis.body.top.mesh.centroid
        )

        sim.at(0.0).trigger("Present")
        sim.run(1.0)

        open_span = np.linalg.norm(
            gripper.left.claw.mesh.centroid - gripper.right.claw.mesh.centroid
        )
        open_mount = np.linalg.norm(
            gripper.body.mesh.centroid - self.node.chassis.body.top.mesh.centroid
        )
        self.assertGreater(open_span, closed_span)
        self.assertAlmostEqual(open_mount, closed_mount, delta=0.02)
