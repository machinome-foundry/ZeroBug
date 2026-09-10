# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: GPL-3.0-only
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Firmware-derived symbolic kinematics for the ZeroBug machine."""

from solid_node.math import acos, atan, cos, sin, sqrt

from .layout import BODY_CAD_TO_HIP, COXA_LENGTH, FEMUR_LENGTH, TIBIA_LENGTH


def world_to_body(point, height, roll, pitch, yaw):
    """Apply the inverse Rz(yaw) Ry(pitch) Rx(roll) chassis transform."""

    x0 = point[0]
    y0 = point[1]
    z0 = point[2] - height - BODY_CAD_TO_HIP

    x1 = cos(yaw) * x0 + sin(yaw) * y0
    y1 = -sin(yaw) * x0 + cos(yaw) * y0
    z1 = z0

    x2 = cos(pitch) * x1 - sin(pitch) * z1
    y2 = y1
    z2 = sin(pitch) * x1 + cos(pitch) * z1

    return (
        x2,
        cos(roll) * y2 + sin(roll) * z2,
        -sin(roll) * y2 + cos(roll) * z2,
    )


def solve_leg(body_point, hip_xy):
    """Return coxa/femur/tibia angles using ZeroBug.cpp's IK convention."""

    delta_x = body_point[0] - hip_xy[0]
    delta_y = body_point[1] - hip_xy[1]
    down = -BODY_CAD_TO_HIP - body_point[2]
    radial = sqrt(delta_x * delta_x + delta_y * delta_y)
    shoulder_to_foot = sqrt(
        (radial - COXA_LENGTH) * (radial - COXA_LENGTH) + down * down
    )
    elevation = atan((radial - COXA_LENGTH) / down)
    femur_inner = acos(
        (TIBIA_LENGTH * TIBIA_LENGTH - FEMUR_LENGTH * FEMUR_LENGTH
         - shoulder_to_foot * shoulder_to_foot)
        / (-2.0 * FEMUR_LENGTH * shoulder_to_foot)
    )
    knee_inner = acos(
        (shoulder_to_foot * shoulder_to_foot - TIBIA_LENGTH * TIBIA_LENGTH
         - FEMUR_LENGTH * FEMUR_LENGTH)
        / (-2.0 * FEMUR_LENGTH * TIBIA_LENGTH)
    )
    return (
        atan(delta_y / delta_x),
        90.0 - elevation - femur_inner,
        90.0 - knee_inner,
    )
