# Simulation measurements

These are readings of the committed ZeroBug assets, not replacement design dimensions. Re-run them from the repository root with:

```sh
PYTHONPATH="$PWD" ../../../.venv/bin/python -m simulation.tools.probe
```

The probe loads each STL with normal vertex processing. Loading with `process=False` preserves repeated triangle vertices and misleadingly reports thousands of disconnected triangle bodies; no repair is performed here.

| STL | minimum mm | maximum mm | volume mm³ | watertight | bodies |
| --- | --- | --- | ---: | :---: | ---: |
| Body Bot.stl | (-46.000, -75.500, -48.000) | (46.000, 66.794, -38.000) | 30241.895 | yes | 1 |
| Body Top.stl | (-46.000, -75.500, -0.000) | (46.000, 66.794, 3.600) | 29144.297 | yes | 1 |
| Coxa.stl | (-23.750, -21.200, -11.000) | (11.750, 6.300, 15.400) | 3169.066 | yes | 1 |
| Sock.stl | (-12.264, 11.188, -68.919) | (2.919, 19.082, -45.000) | 453.136 | yes | 1 |
| Spacer.stl | (-23.996, -56.495, -41.000) | (23.996, 37.000, 0.000) | 12235.030 | yes | 1 |
| Tibia.stl | (-15.684, 9.100, -67.919) | (5.800, 21.048, 27.167) | 6936.013 | yes | 1 |
| femur.stl | (-0.000, -56.000, -12.500) | (4.400, 12.000, 12.000) | 3584.180 | yes | 1 |
| gripper_body.stl | (-19.880, -18.459, -13.661) | (12.120, -2.259, 4.239) | 2894.177 | yes | 1 |
| gripper_clawL.stl | (-4.780, -44.459, -17.661) | (10.112, -5.560, -13.661) | 1158.061 | yes | 1 |
| gripper_clawR.stl | (-18.872, -44.459, -17.661) | (-4.012, -5.564, -13.661) | 1176.773 | yes | 1 |

## Frame conclusions

- `Body Top.stl`, `Body Bot.stl`, and `Spacer.stl` share X/Y symmetry and complementary Z stations in the body CAD frame; they are assembled without recentering.
- The two claws and `gripper_body.stl` share the gripper CAD frame; their paired tip extents and common Z band establish the central closing plane.
- The Processing simulator's embedded OBJ groups match the processed STL bounds at its documented 1:1000 scale: Coxa `(-23.750..11.750, -21.200..6.300, -11.000..15.400)`, femur `(0.000..4.400, -55.940..11.940, -12.500..11.857)`, Tibia `(-15.663..5.800, 9.100..21.046, -67.919..27.148)`, and Sock `(-12.255..2.921, 11.187..19.082, -68.918..-45.000)` mm.
- `CoxaM.obj` is the Coxa print mirrored in Z, while `TibiaM.obj` and its Sock group are the Tibia and foot mirrored in Z. The simulation derives those handed variants from the same committed STL with a mirror transform.
- The STEP root places all six coxa axes 29.15 mm below the body CAD origin; the firmware places those axes at its 40 mm default body height. The body CAD origin is therefore `height + 29.15` above the floor.
