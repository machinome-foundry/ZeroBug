<!-- SPDX-FileCopyrightText: 2026 Luis Henrique Cassis Fagundes -->
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->

# ZeroBug frames and mates — P1-09 blocked finding

Status: **blocked for the tested identity-preserving root-motion route**.
The attempted migration was rejected and all five production files restored
to the exact original source. This is a focused diagnostic deliverable, not a
completed migration, a collision certification, or a universal claim that no
Python workaround exists.

Date: 8 October 2026. Implementation: Sol 6.1, xhigh, with independent parent
assessment. No comparison with Astra is claimed. Parent owns the commit;
nothing was pushed, published or changed outside this project.

## Boundary and finding

Project baseline: `4ea7c725da6b8289b2a62b91410257e966c55840`, initially clean
on `main`, at `/mnt/data/machinome-projects/Robots/ZeroBug`.
Recorded/tested framework pin:
`6cc56a24529a47f3cb988754ece7d5ab654c5cc3`, verified independently by the
parent. The reproducer labels this as a recorded pin, **not dynamic detection**.

The public API/craft contracts, workspace queue and project source/specs,
READMEs, NOTICE/CREDITS and original records were read. No framework
implementation was inspected. Geometry, controls, ports, instructions, gait,
upstream source/license and the six declared Coxa/body contacts remain unchanged.

The original root applies a common body pose to its chassis and six legs:
`B = T(0,0,height+29.15) Rz(yaw) Ry(pitch) Rx(roll)`.
Static hip mates can preserve the original order `B T(hip)` without new nodes
by giving the existing root this common pose. Public world meshes and serialized
exports support that composition. **Generated OpenSCAD omits the root's own
operations**, however, so snapshots lose height/tilt even at identical cameras.

The public `optimize=False` option was tested in isolated controls; it does
not restore the omitted motion. Root wrappers, new joints/tree identities,
private framework calls, manual conjugation placement machinery and framework
repairs are not authorized substitutes for this request. The finding needs
separate framework authority before this tested route can be accepted.

## Bounded scalar reproduction

The project-owned helper uses one original Body Top plate, a directly mated
scalar seat at `(-28,-48,-29.15)`, and four body drivers. It compares root motion
against an original-style child-motion control with the **same world plate**.
Default is height 40 mm and zero angles; compound is height 55 mm,
roll 12°, pitch -12°, yaw 18°. An inherited root control also sets the
documented `optimize=False`.

The helper archives original raw STL and generated SCAD immediately before
publication sweeps, evaluates every actual serialized operation, and renders
the archived SCAD with OpenSCAD to a separate binary STL. It measures actual
rendered bounds as well as the full transform encoded by SCAD; this is not
merely a textual or camera comparison.

`_build_p1-09_evidence/scalar-complete-corrected-finding.json` records:

| Control | Mesh/export maximum frame error | SCAD frame error | Rendered/world bounds error, mm |
| --- | ---: | ---: | ---: |
| Root, default | 8.882e-16 | 69.15 | 69.1499996185 |
| Child, default | 8.882e-16 | 0 | 1.431e-6 |
| Root, compound | 1.137e-13 | 69.8268681781 | 88.5582775419 |
| Child, compound | 1.137e-13 | 0 | 2.904e-6 |
| Root, compound, unoptimized | 1.137e-13 | 69.8268681781 | 88.5582775419 |

The root SCAD contains only `translate([-28,-48,-29.15])` around the imported
plate. Default world pose instead puts its origin at `(-28,-48,40)`.
Rendered root bounds agree with the omitted-pose SCAD within
`8.583068833445395e-7` mm. The actual standalone `--no-widget` export, document
v2, matches analytic world pose exactly at default and within
`7.105427357601002e-15` at compound. The child control preserves both SCAD
world frames exactly.

The `3e-5` mm bounds tolerance addresses binary-STL float32 output in this
**diagnostic**, not exact intrinsic-geometry equivalence or a migration waiver.
All archived source STL bytes are independently checked against the public
local geometry. Three diagnostic tests pass on restored production:
agent 3/3 in 21.58 s; independent parent 3/3 in 21.82 s. They deliberately pin
this recorded omission; a future framework correction should invalidate those
expectations and prompt reassessment.

## Rejected candidate and evidence history

All generated evidence remains separately ignored in `_build_p1-09_evidence/`,
outside swept live `_build/`. No original assets were recovered from candidate
files or overwritten. `rejected-candidate-production.patch` contains the entire
five-file production diff; `rejected-candidate-source/` preserves those sources,
the full candidate helper and the eight migration tests, which are **not**
active deliverable tests.

The candidate declared 32 physical/drawing-datum rigid mates across body,
gripper, mirrored legs/servos, fixture, chassis and six hip seats. There were no
count/parameter/flexible-part blockers and no existing joints to reuse.
Co-located imports were not given fake connectors.

Its complete numerical gate covered 166 states / 7,202 leaf 4×4 poses, with
zero refusals, max translation difference `8.526512829121202e-14` mm and max
attitude-entry difference `4.218847493575595e-15`. All 14 raw original/candidate
STLs were byte-identical. Coverage included four gait-phase offsets across a
full time cycle, every control endpoint, compound body poses, six timed
instructions, both inherited pose wrappers, fixtures and repeated states.
Original and candidate mesh/B-rep suites each passed 23 mechanical and 3
layout tests, and both ten-model finite-build sweeps passed. These successes
**did not** certify the candidate after the image failure.

Full publication evaluation preserved 11,786 descendant frames over 142 root
states, max `2.842170943040401e-14`; each publication was grounded against
6,816 actual leaf matrices, max `7.645439836778678e-12`. The candidate root
frame intentionally moved, and compiler bindings factored 231 → 230.
The strict metadata failure and narrow ordered AST qualification with five
negative controls are retained; neither exception is active in restored source.

The image gate rejected `after-default.png`, `after-compound.png`,
`after-axis.png`: 428,546 / 429,292 / 85,928 differing RGBA pixels, maximum
channel difference 251. Exact camera/drive/time commands were used. Archived
candidate SCAD begins a bare union, Body Top Z=0.05 and hip Z=-29.15,
without outer B; `optimize=False` also omits B. These artifacts establish the
project witness independently of the scalar control.

Corrections are retained honestly:

- Before edits, the parent required a fresh `before-complete` capture because
  the initial instruction records omitted observable `sim.time`. Both genuine
  original captures/raw archives remain; no candidate was relabeled baseline.
- The original top-camera image cropped the gripper; its failed image/log remain
  beside the corrected, parent-inspected complete before image.
- An initial left-femur connector roll sign was a genuine production error.
  The complete quick gate and the parent's independent check caught it; Sol
  corrected the seat and added a red/green handed full-attitude control.
  Failed candidate capture/source, +1 mm and 90° roll mutation failures, and
  restored green logs remain.
- Earlier import/default/driver-iteration/control-STL harness failures remain.
  The first scalar harness incorrectly assumed snapshot emitted `viewer.json`;
  its SCAD/STL and `scalar-complete-failed-harness.log` remain. The corrected
  helper explicitly runs the public build after archival.

## Restoration and reproduction

All five production files were restored with `apply_patch`; their Git diff
against the original commit is empty. No original tests/assets were changed.
The remaining deliverables are this report, the scalar helper and
`simulation/test_root_scad_finding.py`.

The final normal default build and original-camera restored PNG both succeed.
`restored-final-default-image-comparison.json` records **zero differing RGBA
pixels at 1200×900** versus the genuine original default image. The parent
independently viewed and reproduced this comparison. `restored-live-check.json`
pins 84 nodes / 48 rigid leaves / 14 raw models, seven drivers, six instructions
and the original 231 bindings. Every live raw STL is byte-identical to the
original archive; live publication metadata, operations and bindings are exact
except for timestamps, with no extra STL or live error. The parent independently
verified that equality. No diagnostic CAD ran after final restoration.

To reproduce the bounded finding from this project, use a distinct unused tag:

~~~sh
env PYTHONPATH=/mnt/data/machinome-projects/Robots/ZeroBug /home/asa/devel/machinome/.venv/bin/python -m simulation.tools.check_frame_migration reproduce independent-root-scad
env PYTHONPATH=/mnt/data/machinome-projects/Robots/ZeroBug /home/asa/devel/machinome/.venv/bin/pytest -q simulation/test_root_scad_finding.py
~~~

The JSON stores exact snapshot/build/render/export commands, full matrices,
bounds, hashes and logs. Original mechanical suites use the current CLI
`--mesh` and `--brep`; they were neither weakened nor geometrically repaired.

After diagnostics, restore live presentation with a normal
`machinome build simulation.zerobug:ZeroBug` using the workspace executable.
Website pin remains `5861275df905bd9bcc3d06550b03adc06c0b68fd`; this finding
is not a migrated project or website intake.
