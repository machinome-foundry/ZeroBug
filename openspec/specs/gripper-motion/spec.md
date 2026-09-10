# gripper-motion Specification

## Purpose
TBD: Define the durable purpose of ZeroBug gripper motion after the initial simulation review.

## Requirements

### Requirement: Symmetric gripper control
One `grip` driver SHALL rotate the left and right committed claw meshes by equal magnitudes in opposite directions about their measured pivots.

#### Scenario: Gripper presents open
- **WHEN** the `Present` instruction reaches its grip target
- **THEN** the two claw tips are farther apart than at rest and remain mirror-related about the gripper centre plane within 0.5 mm

### Requirement: Gripper remains attached to the body
The gripper body and both claw pivots SHALL follow the chassis body transform through every stance and gait pose.

#### Scenario: Body pose changes
- **WHEN** body height, roll, pitch, or yaw changes
- **THEN** the gripper pivot-to-chassis distances remain constant within 0.02 mm
