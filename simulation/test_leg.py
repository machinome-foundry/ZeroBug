# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Mechanical contracts for one left/right ZeroBug leg pair."""

import numpy as np

from solid_node.test import TestCase

from .leg import LegPairFixture


class LegPairFixtureTest(TestCase):
    node = LegPairFixture

    def test_each_leg_contains_the_three_printed_link_stages(self):
        for leg in (self.node.left, self.node.right):
            self.assertEqual({child.name for child in leg.children}, {"hip_stage"})
            self.assertEqual(
                {child.name for child in leg.hip_stage.children},
                {"coxa_assembly", "femur_stage"},
            )
            self.assertEqual(
                {child.name for child in leg.hip_stage.coxa_assembly.children},
                {"coxa", "hip_servo", "femur_servo"},
            )
            self.assertEqual(
                {child.name for child in leg.hip_stage.femur_stage.children},
                {"femur", "tibia_stage"},
            )
            self.assertEqual(
                {child.name for child in leg.hip_stage.femur_stage.tibia_stage.children},
                {"tibia", "foot", "tibia_servo"},
            )

    def test_authored_prints_remain_connected(self):
        self.assertNoDisconnectedSolids(self.node)

    def test_each_leg_contains_three_servo_envelopes(self):
        for leg in (self.node.left, self.node.right):
            hip = leg.hip_stage
            coxa = hip.coxa_assembly
            self.assertIn("hip_servo", {child.name for child in coxa.children})
            self.assertIn("femur_servo", {child.name for child in coxa.children})
            self.assertIn(
                "tibia_servo",
                {
                    child.name
                    for child in hip.femur_stage.tibia_stage.children
                },
            )

    def test_handed_prints_preserve_volume(self):
        self.assertAlmostEqual(
            self.node.left.hip_stage.coxa_assembly.coxa.mesh.volume,
            self.node.right.hip_stage.coxa_assembly.coxa.mesh.volume,
            delta=0.01,
        )

    def test_authored_joint_overlap_inventory(self):
        self.assertNoSolidInterference(self.node)
        self.assertAlmostEqual(
            self.node.left.hip_stage.femur_stage.tibia_stage.tibia.mesh.volume,
            self.node.right.hip_stage.femur_stage.tibia_stage.tibia.mesh.volume,
            delta=0.01,
        )

    def test_joint_stack_matches_the_authored_default_centroids(self):
        left = self.node.left
        coxa = left.hip_stage.coxa_assembly.coxa.mesh.centroid
        femur = left.hip_stage.femur_stage.femur.mesh.centroid
        tibia = left.hip_stage.femur_stage.tibia_stage.tibia.mesh.centroid
        self.assertTrue(np.allclose(coxa, (-4.713, 5.351, 2.025), atol=0.02))
        self.assertTrue(np.allclose(femur, (-29.610, -15.936, 12.758), atol=0.02))
        self.assertTrue(np.allclose(tibia, (-52.137, 0.110, 17.422), atol=0.02))
