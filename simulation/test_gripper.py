# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Mechanical contracts for the front gripper."""

import numpy as np

from solid_node.test import TestCase

from .gripper import GripperFixture
from .layout import GRIPPER_CENTER_X

def forward_tip(mesh):
    vertices = mesh.vertices
    return vertices[vertices[:, 1] < vertices[:, 1].min() + 0.5].mean(axis=0)


class GripperFixtureTest(TestCase):
    node = GripperFixture

    def test_authored_parts_are_present_and_connected(self):
        self.assertEqual(
            {child.name for child in self.node.gripper.children},
            {"body", "left", "right"},
        )
        self.assertNoDisconnectedSolids(self.node.gripper)
        self.assertNoSolidInterference(self.node.gripper)

    def test_closed_tips_share_the_measured_center_plane(self):
        left = forward_tip(self.node.gripper.left.claw.mesh)
        right = forward_tip(self.node.gripper.right.claw.mesh)
        self.assertAlmostEqual((left[0] + right[0]) / 2, GRIPPER_CENTER_X, delta=0.5)

    def test_opening_moves_tips_apart_symmetrically(self):
        closed_left = forward_tip(self.node.gripper.left.claw.mesh)
        closed_right = forward_tip(self.node.gripper.right.claw.mesh)
        closed_width = abs(closed_left[0] - closed_right[0])

        self.node.set_state(grip=58.0)
        open_left = forward_tip(self.node.gripper.left.claw.mesh)
        open_right = forward_tip(self.node.gripper.right.claw.mesh)
        open_width = abs(open_left[0] - open_right[0])

        self.assertGreater(open_width, closed_width + 20.0)
        self.assertAlmostEqual(
            (open_left[0] + open_right[0]) / 2,
            GRIPPER_CENTER_X,
            delta=0.1,
        )
        self.assertAlmostEqual(
            np.linalg.norm(open_left - closed_left),
            np.linalg.norm(open_right - closed_right),
            delta=0.5,
        )
