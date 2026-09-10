# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Fixed-default wrappers used for reproducible instruction snapshots."""

from solid_node.simulation import Driver

from .zerobug import ZeroBug


class RestPose(ZeroBug):
    height = Driver(default=25.0, range=(25.0, 55.0), unit="mm")


class PresentedPose(ZeroBug):
    grip = Driver(default=58.0, range=(0.0, 58.0), unit="deg")
