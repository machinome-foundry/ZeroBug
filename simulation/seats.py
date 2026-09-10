# SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes
# SPDX-License-Identifier: AGPL-3.0-or-later
# See root CREDITS and NOTICE for upstream authorship and modifications.

"""Named positive-volume contacts in the complete authored assembly.

The six coxa prints nest into the body bottom at their attachment seats. This
pair set is a mechanical inventory, not a collision-volume epsilon.
"""

from .layout import LEG_NAMES


BODY_BOTTOM = "chassis.body.bottom"
COXA_SEAT_CONTACTS = frozenset(
    (BODY_BOTTOM, f"{name}.hip_stage.coxa_assembly.coxa")
    for name in LEG_NAMES
)
