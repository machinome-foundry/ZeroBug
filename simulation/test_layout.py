# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Contracts that keep transcribed kinematics tied to the upstream sources."""

from __future__ import annotations

import re
from pathlib import Path

from simulation.layout import (
    BODY_CAD_TO_HIP,
    COXA_LENGTH,
    FEMUR_LENGTH,
    FOOT_TARGETS,
    HIP_POSITIONS,
    TIBIA_LENGTH,
)


ROOT = Path(__file__).parents[1]


def triples(source: str, expression: str) -> tuple[tuple[float, float, float], ...]:
    return tuple(
        tuple(float(value) for value in match)
        for match in re.findall(expression, source)
    )


def pairs(source: str, expression: str) -> tuple[tuple[float, float], ...]:
    return tuple(
        tuple(float(value) for value in match)
        for match in re.findall(expression, source)
    )


def test_firmware_link_lengths_match() -> None:
    header = (ROOT / "ZeroBug/ZeroBug.h").read_text()
    readings = {
        name: float(value)
        for name, value in re.findall(
            r"int\s+(coxa|femur|tibia)\s*=\s*([0-9.]+)\s*;", header
        )
    }
    assert readings == {
        "coxa": COXA_LENGTH,
        "femur": FEMUR_LENGTH,
        "tibia": TIBIA_LENGTH,
    }


def test_firmware_hip_and_foot_layout_match() -> None:
    source = (ROOT / "ZeroBug/ZeroBug.cpp").read_text()
    foot_targets = triples(
        source,
        r"leg\[\d\]\.setto\((-?[0-9.]+),\s*(-?[0-9.]+),\s*(-?[0-9.]+)\);",
    )[:6]
    hip_xy = pairs(
        source,
        r"coxaPos\[\d\]\.setto\((-?[0-9.]+),\s*(-?[0-9.]+),\s*bodyHeight\);",
    )
    assert foot_targets == FOOT_TARGETS
    assert hip_xy == HIP_POSITIONS


def test_processing_joint_placement_match() -> None:
    source = (ROOT / "walktestHex3D/walktestHex3D.pde").read_text()
    assert "translate(0, 0, Hex.coxaPos[0].z + 26);" in source
    assert "translate(-Hex.coxa, 0, 0);" in source
    assert "translate(Hex.femur, 0, 0);" in source
    assert BODY_CAD_TO_HIP == 29.15
