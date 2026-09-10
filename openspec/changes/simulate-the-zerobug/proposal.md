## Why

ZeroBug publishes printable parts, a STEP assembly, firmware kinematics, and an older Processing visualizer, but none of those sources provides a testable machine assembly that a maker can build, drive, and inspect in the browser. The requested scope is verbatim: **“simulate Robots/ZeroBug”**; this change turns the whole hexapod mechanism into a solid-node machine without altering its upstream design files.

## What Changes

- Add a GPL-3.0 `simulation/` package that imports the published body, leg, foot, and gripper print meshes and supplies catalogue-shaped micro-servos as builder hardware.
- Assemble the body, six three-joint legs, planted feet, and front gripper from dimensions and coordinate conventions already carried by the firmware and Processing simulator.
- Expose an intent-sized control surface for body height, roll, pitch, yaw, stride, gait phase, and gripper opening rather than eighteen servo sliders.
- Add a small robot demo with Rest, Stand, Crouch, Walk, Turn, and Present instructions.
- Add mechanical contracts for the body stack, leg joint stack, planted stance, gripper symmetry, source drift, printed-solid integrity, and motion interference.
- Document how to build, test, drive, and inspect the simulation, including measured findings about the upstream assets.

## Capabilities

### New Capabilities

- `robot-assembly`: The body prints, six legs, bought servo envelopes, and front gripper form one inspectable ZeroBug machine in the published coordinate frame.
- `leg-joint-stack`: Every leg follows the firmware's coxa, femur, and tibia geometry through bound joint ports while keeping its foot target reachable.
- `robot-poses`: Makers drive ZeroBug by stance and gait intent and can trigger a compact set of repeatable whole-robot poses.
- `gripper-motion`: The two front claws open and close symmetrically through one meaningful control.

### Modified Capabilities

None.

## Impact

- Adds `pyproject.toml`, `simulation/`, project-owned OpenSpec records, and simulation usage/findings in `README.md`.
- Adds a solid-node development dependency while keeping every existing STL, STEP, firmware, EAGLE, image, and Processing source untouched.
- Uses the committed GPL-3.0 design assets in place; generated builds, snapshots, caches, and probe output remain ignored.
- Detailed PCB components, wiring, battery deformation, servo torque, ground friction, and dynamics are outside the geometric/kinematic simulation contract.
