## 1. Project and evidence setup

- [ ] 1.1 Add the solid-node manifest, builder profile, simulation package skeleton, and generated-artifact ignores so the root renders its first body part
- [ ] 1.2 Add `simulation/tools/probe.py`, run it over every committed print STL, and record processed bounds, volumes, watertightness, body counts, and common-frame conclusions in `docs/measurements.md`
- [ ] 1.3 Add a failing source-drift contract for firmware link lengths, hip origins, foot targets, and Processing placement constants, then implement `simulation/layout.py` so it passes

## 2. Body and gripper

- [ ] 2.1 Add failing body-stack contracts for the three authored body meshes and their common frame, then import and assemble the top, bottom, and spacer with material colours
- [ ] 2.2 Add failing gripper pivot and symmetry contracts, then import the body and two claws and bind one gripper port to equal-and-opposite claw motion
- [ ] 2.3 Mutate one gripper pivot in node code, confirm the symmetry/attachment contracts fail, restore it, and record the mutation result

## 3. Leg joint stack

- [ ] 3.1 Add failing contracts for the 11.6 mm coxa-to-femur and 44 mm femur-to-tibia axes, then implement the handed coxa and femur stages
- [ ] 3.2 Add failing contracts for the 69 mm tibia/foot reach and mirror-Z handedness, then implement the handed tibia and Sock stage
- [ ] 3.3 Add catalogue-shaped EMAX ES08AII servo envelopes at the three authored joint seats and establish the exact intentional-overlap inventory if the upstream seats require it
- [ ] 3.4 Mutate one link translation in node code beyond its measured margin, confirm the joint-stack contract fails, restore it, and record the mutation result

## 4. Whole robot and motion

- [ ] 4.1 Add failing default-stance and mirrored-middle-leg contracts, then assemble all six named legs on the body using firmware hip and foot coordinates
- [ ] 4.2 Add failing driver/port contracts, then implement the seven root drivers, body-frame inverse transform, three-link IK, and bindings for all eighteen joint ports
- [ ] 4.3 Add failing gait-phase contracts, then implement the time-driven geometric tripod cycle with bounded stroke and foot lift
- [ ] 4.4 Add the Rest, Stand, Crouch, Walk, Turn, and Present instructions and a failing-then-passing scenario that proves exact landing targets and samples the rigid-body overlap inventory
- [ ] 4.5 Mutate one root joint binding or tripod phase in node code, confirm its specific motion contract fails, restore it, and record the mutation result

## 5. Delivery evidence

- [ ] 5.1 Run the faceted regression for every simulation node file, build the manifest root, and inspect `viewer.json` for the body, gripper, six legs, seven drivers, six instructions, bound operations, and existing model files
- [ ] 5.2 Render and inspect an isometric rest snapshot, a presented pose, and a view along a leg-joint axis; keep all generated images out of Git
- [ ] 5.3 Document the exact build, test, controls, instruction demo, ground-up models, limitations, and measured design findings in `README.md`
- [ ] 5.4 Run the exact regression for every simulation node file, validate the change, complete all tasks, sync the four delta specs, archive the change, and commit the delivered simulation
