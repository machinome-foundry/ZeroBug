# robot-poses Specification

## Purpose
TBD: Define the durable purpose of ZeroBug poses and controls after the initial simulation review.

## Requirements

### Requirement: Intent-sized control surface
The root SHALL expose exactly seven maker-facing drivers named `height`, `roll`, `pitch`, `yaw`, `stride`, `gait_phase`, and `grip`; it MUST NOT expose one driver per servo.

#### Scenario: Maker opens the robot controls
- **WHEN** the built document is inspected
- **THEN** its driver table contains the seven named root drivers with their declared ranges and units

### Requirement: Repeatable robot instructions
The root SHALL provide `Rest`, `Stand`, `Crouch`, `Walk`, `Turn`, and `Present` instructions with finite durations and exact landing targets.

#### Scenario: Demo sequence completes
- **WHEN** the six instructions are triggered in order
- **THEN** each move lands exactly on its declared target before the next move begins

### Requirement: Geometric tripod gait
When stride is non-zero, the two three-leg groups SHALL move with a 180-degree phase separation, a bounded fore-aft stroke, and a bounded foot lift while the viewer time advances.

#### Scenario: One gait revolution
- **WHEN** the robot is sampled through one full gait period
- **THEN** each foot returns to its starting target and the alternate tripod is half a cycle out of phase

### Requirement: Poses remain mechanically admissible
All named instructions SHALL remain within inverse-kinematic reach and SHALL preserve the recorded rigid-body interference inventory throughout their transitions.

#### Scenario: Full demo remains admissible
- **WHEN** the scenario samples every instruction transition at its declared duration
- **THEN** no joint becomes unreachable and no unrecorded rigid-body overlap appears
