## 1. Project and evidence setup

- [x] 1.1 Add the solid-node manifest, builder profile, simulation package skeleton, and generated-artifact ignores so the root renders its first body part
- [x] 1.2 Add `simulation/tools/probe.py`, run it over every committed print STL, and record processed bounds, volumes, watertightness, body counts, and common-frame conclusions in `docs/measurements.md`
- [x] 1.3 Add a failing source-drift contract for firmware link lengths, hip origins, foot targets, and Processing placement constants, then implement `simulation/layout.py` so it passes

## 2. Body and gripper

- [x] 2.1 Add failing body-stack contracts for the three authored body meshes and their common frame, then import and assemble the top, bottom, and spacer with material colours
- [x] 2.2 Add failing gripper pivot and symmetry contracts, then import the body and two claws and bind one gripper port to equal-and-opposite claw motion
- [x] 2.3 Mutate the left gripper pivot +5 mm in X; the open centre-plane contract failed by 0.313 mm after its tolerance was tightened to the measured symmetry, then the authored pivot was restored and the suite returned green

## 3. Leg joint stack

- [x] 3.1 Add failing contracts for the 11.6 mm coxa-to-femur and 44 mm femur-to-tibia axes, then implement the handed coxa and femur stages
- [x] 3.2 Add failing contracts for the 69 mm tibia/foot reach and mirror-Z handedness, then implement the handed tibia and Sock stage
- [x] 3.3 Add catalogue-shaped EMAX ES08AII servo envelopes at the three authored joint seats and establish the exact intentional-overlap inventory if the upstream seats require it
- [x] 3.4 Mutated the left femur-to-tibia translation +5 mm; the authored tibia-centroid contract failed beyond its 0.02 mm margin, then the 44 mm firmware length was restored and the faceted suite returned green

## 4. Whole robot and motion

- [x] 4.1 Add failing default-stance and mirrored-middle-leg contracts, then assemble all six named legs on the body using firmware hip and foot coordinates
- [x] 4.2 Add failing driver/port contracts, then implement the seven root drivers, body-frame inverse transform, three-link IK, and bindings for all eighteen joint ports
- [x] 4.3 Add failing gait-phase contracts, then implement the time-driven geometric tripod cycle with bounded stroke and foot lift
- [x] 4.4 Add the Rest, Stand, Crouch, Walk, Turn, and Present instructions and a failing-then-passing scenario that proves exact landing targets and samples the rigid-body overlap inventory at every 0.25 s tick
- [x] 4.5 Mutated the root gait phase +20°; the quarter-cycle 20 mm lift contract failed by 0.821 mm beyond its 0.5 mm margin, then the phase expression was restored and the faceted suite returned green

## 5. Delivery evidence

- [x] 5.1 Run the faceted regression for every simulation node file, build the manifest root, and inspect `viewer.json` for the body, gripper, six legs, seven drivers, six instructions, 91 bound expressions, 48 rigid model occurrences, and existing model files
- [x] 5.2 Render and inspect an isometric rest snapshot, a presented pose, and a view along a leg-joint axis with the web renderer; all images remain under `/tmp` and out of Git
- [x] 5.3 Document the exact build, test, controls, instruction demo, ground-up models, limitations, and measured design findings in `README.md`
- [x] 5.4 Run the exact regression for every simulation node file, validate all five OpenSpec records, sync the four delta specs, archive the completed change, and commit the delivered simulation
