# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Mechanical contracts for the shared-frame printed body stack."""

from solid_node.test import TestCase

from .body import BodyStack


class BodyStackTest(TestCase):
    node = BodyStack

    def test_all_three_authored_prints_are_present(self):
        self.assertEqual(
            {child.name for child in self.body_stack.children},
            {"top", "bottom", "spacer"},
        )

    def test_body_parts_keep_the_common_plan_frame(self):
        top = self.body_stack.top.mesh.bounds
        bottom = self.body_stack.bottom.mesh.bounds
        self.assertAlmostEqual(top[0][0], bottom[0][0], delta=0.01)
        self.assertAlmostEqual(top[1][0], bottom[1][0], delta=0.01)
        self.assertAlmostEqual(top[0][1], bottom[0][1], delta=0.01)
        self.assertAlmostEqual(top[1][1], bottom[1][1], delta=0.01)
        self.assertAlmostEqual(top[0][2], 0.05, delta=0.01)
        self.assertAlmostEqual(bottom[0][2], -48.05, delta=0.01)
        self.assertAlmostEqual(self.body_stack.spacer.mesh.bounds[1][2], 0.0, delta=0.01)

    def test_printed_solids_are_connected(self):
        self.assertNoDisconnectedSolids(self.body_stack)

    def test_body_parts_do_not_interfere(self):
        self.assertNoSolidInterference(self.body_stack)
