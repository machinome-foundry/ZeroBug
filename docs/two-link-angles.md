# Two-link angle migration evidence

ZeroBug's planar femur/tibia triangle now comes from
`machinome_mechanics.two_link_angles`.  The project continues to own its body
transform, coxa offset, legacy quotient-based yaw and elevation, and servo
frames.  The helper receives the already computed shoulder-to-foot distance
as `(distance, 0)` with the firmware's 44 mm femur and 69 mm tibia.  Its
absolute shoulder becomes `90 - elevation - shoulder`; its relative elbow
becomes `-elbow - 90`.  Coxa yaw, left/right `+180` placement, hip
`180 - femur`, and tibia `-90 - tibia` mappings did not change.

The clean base was branch `main` at
`8135aa03b40f84eb5761e66236b77f020506e564`.  Validation ran from the project
root using the workspace executables and this explicit source overlay; no
shared installation changed:

```sh
export PYTHONPATH="$PWD:/home/asa/devel/machinome-studio/WTs/mechanics-two-link-angles"
/home/asa/devel/machinome-studio/.venv/bin/python scripts/check-two-link-angles
/home/asa/devel/machinome-studio/.venv/bin/machinome test --faceted simulation/leg.py
/home/asa/devel/machinome-studio/.venv/bin/machinome test --faceted simulation/zerobug.py
/home/asa/devel/machinome-studio/.venv/bin/pytest -q simulation/test_layout.py
/home/asa/devel/machinome-studio/.venv/bin/machinome test --exact simulation/leg.py
/home/asa/devel/machinome-studio/.venv/bin/machinome test --exact simulation/zerobug.py
/home/asa/devel/machinome-studio/.venv/bin/machinome build
/home/asa/devel/machinome-studio/.venv/bin/machinome snapshot --autocenter --viewall --imgsize 1000x800 --drive height=55 --drive roll=12 --drive pitch=-12 --drive yaw=18 --drive stride=20 --drive gait_phase=270 -o _build/two-link-angles-driven.png
```

The retained asserting probe independently states the former two `acos`
equations.  It compares all six default feet, all six legs in three states
covering the documented height, roll, pitch, yaw, stride, and gait extrema,
valid reaches 25.1 and 112.9 mm near the 25 and 113 mm triangle limits, and a
negative-down quadrant.  Maximum numeric difference was
`1.4210854715202004e-14` degrees.  Inner- and outer-unreachable inputs still
raise `ValueError`; planar and yaw quotient singularities still raise
`ZeroDivisionError`.

The same probe sends actual `solid2.get_animation_time()` expressions through
`world_to_body()` and the migrated `solve_leg()`.  OpenSCAD evaluated all
three returned joint expressions at `t = -1, 0, 0.25, 1, 2`; they agreed with
the independent former numeric equations within `4.01e-5` degrees, bounded by
OpenSCAD's printed echo precision.  An initial exploratory baseline call fed a
world-space middle-foot target directly to `solve_leg()` and reached an
expected `ValueError`; the durable probe correctly applies `world_to_body()`
before solving, as production does.  This was a probe-frame mistake, not a
project baseline failure.

The faceted and exact leg suites each passed 6/6.  The faceted and exact root
suites each passed 10/10, including default foot placement and the 24-sample
attachment-contact scenario.  The source-layout pytest passed 3/3.  The build
succeeded and republished the driven expressions.  The fresh driven image
`_build/two-link-angles-driven.png` has SHA-256
`0175af00d292d135cee61195b6d805836a5dcaf693597ddf960ffb6be02ee89b`.
Visual inspection shows the tilted chassis, six coherently articulated legs,
alternating lifted feet, intact handed link stacks, and attached gripper; no
link is flipped into the opposite knee branch.  The image and contracts cover
the modeled kinematics and rigid geometry, not balance, ground reaction,
torque, load, collision avoidance outside demonstrated controls, or gait
stability.

The mechanics source worktree planning HEAD was
`ed004da97e8276469a1acc07753becacfda742b7`; it did not contain the tested
implementation.  The tested uncommitted
`machinome_mechanics/linkages.py` code identity was SHA-256
`a9003c57561043e553cc2f6884e0221236b1fab94c422e354913aac2f08f53e9`.
Framework remained clean at
`8d2bd71171be81f13ba5dd492851ed8b3a9ababb` and viewer remained clean at
`4355da1a7f64dacd7d86eb27dbdfdf7ced94598f` before and after validation.
These are the live dependency heads exercised through the explicit overlay,
not a pinned environment.

The upstream firmware has an explicit inner/outer reach flag and adds 180
degrees to a negative elevation.  The existing simulation does neither;
supported poses stay in its established domain.  This focused helper migration
preserves that pre-existing behavior and does not claim to repair firmware
parity outside the modeled control envelope.

## Packaging follow-up

The project metadata now declares `machinome-mechanics>=0.1.0` alongside its
existing machinome dependency.  This is packaging follow-up only: no runtime
formula, CAD, control, or frame changed.  Machinome Mechanics 0.1.0 is founded
but unpublished, so a standalone project installation currently requires the
package from its source checkout rather than a public package index.
`tomllib` confirmed Python `>=3.11` and the ordered dependency list, and an
import through `PYTHONPATH="$PWD:/home/asa/devel/machinome-studio/machinome-mechanics"`
loaded both the merged package helper and `simulation.kinematics.solve_leg`.
`python -m build --no-isolation --wheel` succeeded; its generated METADATA
carried `machinome>=0.6`, `machinome-mechanics>=0.1.0`, and Python `>=3.11`.
The temporary wheel, build tree, and egg-info were removed after inspection.
