# robot-assembly Specification

## Purpose
TBD: Define the durable purpose of the ZeroBug assembly after the initial simulation review.

## Requirements

### Requirement: Complete mechanical assembly
The simulation SHALL publish one ZeroBug machine containing the authored body top, body bottom, spacer, six Coxa prints, six femur prints, six Tibia prints, six Sock feet, the front gripper body and claws, and one builder-supplied micro-servo envelope at each leg joint.

#### Scenario: Maker builds the default machine
- **WHEN** a maker runs `machinome build` with the default model
- **THEN** the published tree contains the body, gripper, and six named legs with all required rigid parts

### Requirement: Upstream geometry remains authoritative
The simulation MUST import committed print geometry without editing it and MUST detect changes to every transcribed firmware layout value.

#### Scenario: A firmware layout value drifts
- **WHEN** a hip origin, nominal foot target, or link length differs from the value transcribed by the simulation
- **THEN** the source-drift contract fails and identifies the differing value

### Requirement: Assembly integrity is explicit
Every published printed solid SHALL remain one connected body, and the machine SHALL either have no rigid-body interference or match a measured, named inventory of upstream seat overlaps exactly.

#### Scenario: A new overlap appears
- **WHEN** a rigid part is displaced so a previously clear pair shares positive volume
- **THEN** the assembly-integrity contract fails
