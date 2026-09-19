# ZeroBug - DIY Hexapod Robot

## Foundry licensing

The upstream design and firmware retain GPLv3. Original Foundry simulation
software is AGPL-3.0-or-later, with GPL-derived files retaining GPLv3.
See [CREDITS](CREDITS), [NOTICE](NOTICE) and
[simulation/README.md](simulation/README.md) for the file-level scope and texts.

Zerobug is a 3D-printed micro-servo hexapod robot powered by a Raspberry Pi Zero and a STM32F103. The Pi Zero is in charge of the input methods and front end, making the robot controllable via mouse, keyboard, multitouch or simply a Bluetooth Gamepad. To get the robot walking, the STM32 handles leg locomotion, inverse kinematics and controls its 18 servos.

![](ZeroBug.JPG)

![](walking.gif)

UPDATE 20.11.2021: Added support for video streaming with via the camera connector:
 - update the index-html file and copy "start_stream.sh" to the same directory on the desktop
 - install mjpg-streamer (e.g. using this guide: https://www.okdo.com/project/pc-webcam-with-raspberry-pi/?ok_ts=1635608250445)
 - add the following line to the /etc/rc.local file (before exit 0):
```
bash /home/pi/Desktop/hexapod/start_stream.sh
```

## Kinematic simulation

The `simulation/` package adds a machinome machine model around the original
print files. It imports the body, gripper, Coxa, femur, Tibia, and Sock STLs as
they are; the upstream geometry and firmware remain unchanged.

From this repository in the Machinome Studio development workspace:

```sh
PYTHONPATH="$PWD" ../../../.venv/bin/machinome build
PYTHONPATH="$PWD" ../../../.venv/bin/machinome develop --web
```

The browser model exposes seven whole-robot controls rather than eighteen
servo sliders:

| Control | Range | Meaning |
| --- | ---: | --- |
| `height` | 25–55 mm | coxa-axis height above the floor |
| `roll` | -12–12° | chassis rotation about X |
| `pitch` | -12–12° | chassis rotation about Y |
| `yaw` | -18–18° | chassis rotation about Z |
| `stride` | 0–20 mm | tripod gait fore/aft amplitude |
| `gait_phase` | 0–360° | gait cycle offset/scrubber |
| `grip` | 0–58° | equal-and-opposite claw opening |

`Rest`, `Stand`, `Crouch`, `Walk`, `Turn`, and `Present` provide a short
button-driven demo. The six legs retain three bound rotational ports each;
the root solves those eighteen values from the controls, firmware dimensions,
and planted or gait-offset foot targets.

### Verification

The fast loop uses the faceted kernel, while the final command certifies the
same contracts with the exact kernel wherever exact geometry is available:

```sh
PYTHONPATH="$PWD" ../../../.venv/bin/machinome test --faceted simulation/body.py
PYTHONPATH="$PWD" ../../../.venv/bin/machinome test --faceted simulation/gripper.py
PYTHONPATH="$PWD" ../../../.venv/bin/machinome test --faceted simulation/leg.py
PYTHONPATH="$PWD" ../../../.venv/bin/machinome test --faceted simulation/zerobug.py
PYTHONPATH="$PWD" ../../../.venv/bin/pytest -q simulation/test_layout.py
PYTHONPATH="$PWD" ../../../.venv/bin/machinome test --exact simulation/zerobug.py
```

`docs/measurements.md` records the reproducible STL probe. The default stance
lands all six feet on the firmware targets within 0.5 mm. The motion scenario
samples every 0.25 seconds through all six instructions and permits only the
six named Coxa/body-bottom attachment contacts; it uses no overlap epsilon.

### Ground-up and omitted details

The only ground-up geometry is a reusable EMAX ES08AII envelope at each leg
joint. Its product frame and principal dimensions were recovered from two
independent occurrences in the upstream visualizer assets, then reduced to a
rounded case, shaft, and horn envelope with a named 0.05 mm seat clearance.

This is a kinematic visualization, not a dynamics or safety model. It omits
fasteners, wires, PCB detail, servo torque, friction, flexible parts, collision
avoidance outside the demonstrated control presets, load capacity, and gait
stability. The complete STEP assembly remains evidence rather than a runtime
dependency because its repeated generic product names do not offer stable part
selectors. Generated builds and snapshots are ignored by Git.
