# leg-joint-stack Specification

## Purpose
TBD: Define the durable purpose of the ZeroBug leg stack after the initial simulation review.

## Requirements

### Requirement: Firmware-sized leg chain
Each leg SHALL place its femur axis 11.6 mm from its coxa axis, its tibia axis another 44 mm from the femur axis, and its foot contact from a 69 mm tibia link, using the values carried by the firmware.

#### Scenario: Default foot targets are solved
- **WHEN** ZeroBug stands at the firmware default 40 mm body height with zero body rotation and zero stride
- **THEN** all six foot contacts land on their firmware nominal XY targets and the floor within 0.5 mm

### Requirement: All leg joints remain bound
Every leg SHALL expose coxa, femur, and tibia rotational ports, and the root SHALL bind all eighteen ports at every simulated instant.

#### Scenario: Machine publishes a driven pose
- **WHEN** the model is built at its default symbolic state
- **THEN** every leg link operation is expressed from a bound whole-robot driver or time expression rather than an unbound joint value

### Requirement: Mirrored legs preserve handed assembly
The three left and three right leg stacks SHALL use the handed Coxa and Tibia/Sock orientations established by the upstream simulator.

#### Scenario: Opposite middle legs stand
- **WHEN** the two middle legs solve the same-height mirrored foot targets
- **THEN** their contact points are mirror images across X=0 within 0.5 mm
