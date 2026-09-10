# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: GPL-3.0-only
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Millimetre/degree layout transcribed from ZeroBug's design sources."""

COXA_LENGTH = 11.6
FEMUR_LENGTH = 44.0
TIBIA_LENGTH = 69.0

BODY_CAD_TO_HIP = 29.15
SEAT_GAP = 0.05
STEP_HEIGHT = 20.0

LEG_NAMES = (
    "left_front",
    "left_middle",
    "left_rear",
    "right_rear",
    "right_middle",
    "right_front",
)

HIP_POSITIONS = (
    (-28.0, -48.0),
    (-35.0, 0.0),
    (-28.0, 48.0),
    (28.0, 48.0),
    (35.0, 0.0),
    (28.0, -48.0),
)

FOOT_TARGETS = (
    (-70.0, -85.0, 0.0),
    (-90.0, 0.0, 0.0),
    (-70.0, 85.0, 0.0),
    (70.0, 85.0, 0.0),
    (90.0, 0.0, 0.0),
    (70.0, -85.0, 0.0),
)

TRIPOD_PHASES = (0.0, 180.0, 0.0, 180.0, 0.0, 180.0)

# STEP root occurrence relative to the body CAD origin.
GRIPPER_ORIGIN = (4.379976323, -81.040655046, -17.989321277)

# The claw roots are read from the paired claw meshes' proximal bounds.
GRIPPER_CENTER_X = -4.379976323
LEFT_CLAW_PIVOT = (1.120023677, -5.96, -15.6606788635)
RIGHT_CLAW_PIVOT = (-9.879976323, -5.96, -15.6606788635)

# EMAX ES08AII nominal case envelope in the product-local frame recovered
# independently from both upstream visualizer occurrences.  The output shaft
# is local +Y at X=Z=0; the case is offset toward -X beneath it.
SERVO_CASE = (23.6, 20.8, 11.6)
SERVO_CASE_CENTER_X = -6.0
SERVO_SEAT_CLEARANCE = 0.05
SERVO_SHAFT_LENGTH = 6.85
SERVO_HORN_BASE_Y = 25.05
SERVO_HORN_THICKNESS = 2.6
