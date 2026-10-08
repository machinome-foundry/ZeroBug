# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Diagnostic expectations at the recorded pin, not migration certification.

A future framework correction should invalidate the omission expectations.
"""

import tempfile
from pathlib import Path
import unittest

from simulation.tools.check_frame_migration import EVIDENCE, reproduce


class RootScadFinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        EVIDENCE.mkdir(exist_ok=True)
        tag = Path(tempfile.mkdtemp(prefix='test-root-scad-', dir=EVIDENCE)).name
        cls.finding = reproduce(tag)

    def test_world_mesh_and_actual_exports_keep_the_declared_pose(self):
        for case in self.finding['cases'].values():
            self.assertLess(case['mesh_matrix_error'], 1e-9)
            self.assertLess(case['export_matrix_error'], 1e-9)
        self.assertLess(max(self.finding['standalone_export_matrix_errors'].values()), 1e-9)

    def test_generated_root_scad_omits_motion_with_both_public_options(self):
        for name in ('root:default', 'root:compound', 'unoptimized:compound'):
            case = self.finding['cases'][name]
            self.assertGreater(case['scad_matrix_error'], 60.)
            self.assertGreater(case['rendered_bounds_vs_world_error_mm'], 60.)
            self.assertLess(case['rendered_bounds_vs_scad_error_mm'], 3e-5)

    def test_original_style_child_control_keeps_scad_world_pose(self):
        for name in ('child:default', 'child:compound'):
            case = self.finding['cases'][name]
            self.assertLess(case['scad_matrix_error'], 1e-9)
            self.assertLess(case['rendered_bounds_vs_world_error_mm'], 3e-5)
