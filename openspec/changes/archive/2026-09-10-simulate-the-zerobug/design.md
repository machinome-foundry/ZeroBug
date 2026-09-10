## Context

ZeroBug is a GPL-3.0 micro-servo hexapod. Its mechanical source is split across eleven print STLs and one complete STEP assembly; its STM32 firmware carries six hip origins, six nominal foot targets, the 11.6/44/69 mm leg lengths, body-height convention, inverse kinematics, and gait tables; `walktestHex3D/` carries the corresponding part placement transforms and handed variants. The body top, body bottom, and spacer STLs already share their CAD coordinate frame. The Coxa, femur, Tibia, and Sock STLs retain the local frames used by the Processing simulator, as confirmed by matching their processed bounds against the simulator's embedded OBJ groups.

The machine frame is right-handed in millimetres: the body plan centre is X=Y=0, +Z is up, the floor is Z=0, and the gripper faces -Y. The CAD body origin is 29.15 mm above the six coxa axes. `height` measures those axes above the floor. Body `roll`, `pitch`, and `yaw` rotate the CAD frame; leg inverse kinematics transforms planted world-space foot targets back into that moving frame.

## Goals / Non-Goals

**Goals:**

- Reuse every published mechanical print mesh needed by the body, six legs, feet, and gripper without editing or redrawing it.
- Reproduce the firmware's six hip origins, nominal foot targets, link lengths, handed leg placement, and inverse-kinematics convention.
- Make the robot understandable through seven intent-level controls: `height`, `roll`, `pitch`, `yaw`, `stride`, `gait_phase`, and `grip`.
- Keep every one of the eighteen leg joints reachable as a bound rotational port while presenting makers with whole-robot controls.
- Provide a compact instruction demo and contracts that decide assembly, stance, source drift, motion safety, and gripper symmetry.

**Non-Goals:**

- Detailed PCB components, wiring, flexible leads, battery deformation, fasteners, servo torque, contact friction, or dynamic stability.
- Editing, repairing, simplifying, or republishing the upstream STL, STEP, firmware, EAGLE, image, or Processing files.
- Claiming that the geometric motion model predicts load capacity, servo life, gait stability, or safe operation around people.

## Decisions

### Import print STLs and transcribe only kinematic layout

`StlNode` imports the committed print files directly. `simulation/tools/probe.py` is retained as the measurement probe and `docs/measurements.md` records its readings. The layout module transcribes only values required at runtime from `ZeroBug/ZeroBug.cpp`, `ZeroBug/ZeroBug.h`, and `walktestHex3D/walktestHex3D.pde`; a source-drift test parses those files and compares every transcribed hip, foot, and link value.

The complete STEP assembly was considered as the primary import. Its many identically named `SOLID` and `COMPOUND` products do not provide stable unique `StepNode.part` selectors, while the authored print STLs and simulator transformations do. The STEP remains measurement and assembly evidence rather than a runtime dependency.

### Preserve the authored local frames

The leg hierarchy follows the Processing matrix stack: the coxa print is placed in the hip frame, the femur frame begins 11.6 mm away, and the tibia frame begins 44 mm farther on. Right-hand coxa parts and left-hand tibia/foot parts are mirror-Z readings of the published local geometry; they are produced by `StlNode.adjust()` from the same committed source, not by duplicating an asset. A named 0.05 mm seat gap separates independently printed members at their axial seats.

Alternative bounding-box centring was rejected because it erases the joint origins and can make every coaxiality check pass in the wrong common frame.

### Solve body intent back to eighteen joint ports

The root owns seven drivers. At each instant it forms the body transform, converts each planted or gait-offset foot target into the body frame, applies the firmware's three-link inverse kinematics, and binds `coxa`, `femur`, and `tibia` ports on all six legs. The robot time contributes one gait revolution while `stride` is non-zero; `gait_phase` offsets or manually scrubs that cycle. This preserves access to every joint without publishing an eighteen-slider wiring diagram.

The gait is a geometric tripod demonstration, not a dynamics solver: alternate tripods receive 180-degree phase offsets and a smooth 20 mm lift. The firmware's mutable step scheduler was considered, but reproducing controller loop state would make the browser model depend on historical integration rather than the current machine state.

### Treat builder hardware as envelopes and printed overlap as an inventory

The simulation draws one catalogue-sized EMAX ES08AII servo envelope per joint, using a reusable exact hardware node and authored joint placement. `simulation/seats.py` records the six Coxa/body-bottom attachment pairs that intentionally share material, rather than weakening the global contract with an epsilon. Printed materials retain the source's grey scheme; servo housings, shafts, and electronics use distinct hardware colours.

### Make instructions the executable demo

`Rest`, `Stand`, `Crouch`, `Walk`, `Turn`, and `Present` are duration-bearing instructions declared on the root. A scenario triggers all six, verifies their landing targets, and samples rigid-part interference during each transition. `Walk` and `Turn` route through `Stand` semantics by setting a supported height before introducing stride.

## Risks / Trade-offs

- **[Risk] STL meshes are faceted and their local frames are implicit.** → Keep the probe and bounds record, test the local joint distances from mesh features, and compare transcribed placements to the upstream source.
- **[Risk] Authored joint seats can contain intentional intersections.** → Measure and freeze the exact pair set in `simulation/seats.py`; never use a volume epsilon.
- **[Risk] Symbolic inverse kinematics can receive an unreachable pose.** → Constrain drivers to the firmware's demonstrated envelope and test every instruction plus boundary poses.
- **[Risk] A geometric tripod cycle does not prove walking stability.** → Label the model kinematic, prove planted target geometry, and exclude friction/dynamics claims.
- **[Risk] Twenty-plus STL instances make full motion checks costly.** → Build and mutate on the faceted kernel, reuse artifact identities, sample bounded scenarios, and certify once on the exact command at closeout.

## Findings

- The body top, body bottom, and spacer exports share a body coordinate system even though the README does not state it.
- The print STLs are watertight one-body meshes after normal vertex processing; loading without vertex processing misleadingly reports one disconnected component per triangle.
- The simulator OBJ groups reproduce the Coxa, femur, Tibia, and Sock STL bounds at 1:1000 scale, establishing that its placement matrices apply to the committed print geometry.
- Independent inversion of the two gripper servo occurrences recovers the same ES08AII product frame: a +Y output axis, a 23.6 × 20.8 × 11.6 mm rounded case from X=-17.8..5.8 mm, and output hardware reaching Y=27.65 mm. A 0.05 mm radial seat clearance removes tessellation boundary contact at the tibia socket.
- Reproducing the Processing transform stack requires both 180° X rotations around the right femur's 180° Y reflection. With that omitted the right femurs crossed the chassis and each other; with it restored, the isolated handed leg fixture has no positive-volume interference.
- The complete default machine has exactly six positive-volume contacts: each Coxa print nests into the body bottom at its authored attachment seat. The paired front, middle, and rear volumes are 291.220, 324.302, and 322.132 mm³ respectively; all other rigid pairs are disjoint.

## Findings for the framework

- The documented public API names `StepAssembly` with the STEP adapter, but the installed `solid_node.node` package does not export it. The supported `solid import-step` CLI still inventories the document and was used in a throwaway directory.
- The documented public API imports rotational ports from `solid_node.node`, while the installed package rejects that path and explicitly directs callers to `solid_node.motion.ports`. The simulation follows the installed package's stated public import.
