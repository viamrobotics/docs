---
linkTitle: "Overview"
title: "Move an arm"
weight: 1
layout: "docs"
type: "docs"
description: "Command an arm to a target pose, along a constrained path, or directly in joint space. Build pick-and-place flows from those primitives."
capabilities: ["motion-planning"]
diataxis: overview
aliases:
  - /motion-planning/pick-and-place/
---

Viam exposes multiple ways to command an arm. Three questions sort them:

1. **What do you know about the destination?** A Cartesian target (a pose
   in space), a region of acceptable poses, an ordered list of goals, or a
   specific joint configuration each point to a different call.
2. **Does the path matter, or only the endpoint?** If you
   need a straight line, a fixed orientation, or any other rule about
   the path itself, you need constraints.
3. **Do you want obstacle avoidance and inverse kinematics (IK) picked for you, or fine
   manual control?** The motion service picks the IK solution and plans
   around obstacles for you; direct joint commands execute exactly the
   angles you send.

| Pattern                                                                          | Input                                                | Obstacle avoidance | Path-shape control | When to pick                                                                                                                                     |
| -------------------------------------------------------------------------------- | ---------------------------------------------------- | ------------------ | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| [Move to a pose](/motion-planning/move-an-arm/move-to-pose/)                     | Cartesian target                                     | Yes                | No                 | You know where the end effector needs to go and want the planner to choose the path.                                                             |
| [Move with constraints](/motion-planning/move-an-arm/move-with-constraints/)     | Cartesian target + rules                             | Yes                | Yes                | The shape of the motion matters (straight-line tool path, level end effector).                                                                   |
| [Relax a goal with a pose cloud](/motion-planning/move-an-arm/pose-clouds/)      | Cartesian target + tolerances                        | Yes                | No                 | Any pose in a region will do, or an exact goal plans slowly or keeps failing.                                                                    |
| [Move through waypoints](/motion-planning/move-an-arm/multiple-waypoints/)       | Ordered list of Cartesian and/or joint goals         | Yes                | Partial            | The arm must pass through specific intermediate goals in one continuous trajectory.                                                              |
| [Move by joint positions](/motion-planning/move-an-arm/move-by-joint-positions/) | Joint angles                                         | No                 | Direct             | You know the joint angles, need predictable motion between known configurations, or want to avoid the planner picking an unexpected IK solution. |
| [Stream joint positions](/motion-planning/move-an-arm/stream-joint-positions/)   | Joint waypoints with times, sent while the arm moves | No                 | Direct             | You are computing the trajectory as the motion runs, from a teleoperation feed or a control loop.                                                |
| [Teleoperate an arm](/teleop/overview/)                                          | Your hand, through a phone or a leader arm           | No                 | Direct             | You want to drive the arm by hand as it moves, to position it, record a motion, or record demonstrations for training.                           |
| [Arm-level Cartesian move](/reference/apis/components/arm/#movetoposition)       | Cartesian target                                     | No                 | No                 | You have a pose and deliberately want the arm's own IK, with no planner, frame system, or obstacle checking.                                     |

For the four constraint types the planner enforces, see
[Configure motion constraints](/motion-planning/move-an-arm/constraints/).

Not every arm accepts the arm-level Cartesian move. An arm's
[`GetProperties`](/reference/apis/components/arm/#getproperties) response
reports `support_cartesian_commands`; when it is false, the arm does not
implement `MoveToPosition`, so move it to a pose through the motion service
instead. The arm's Control card does the same: its end-effector control
locks to **Motion service** mode for these arms.

## Pick and place

Pick-and-place is the point where motion planning, vision, and gripper
control meet. Each service works on its own, but the failure modes that
matter most (the gripper closing on air, a depth estimate that crashes
the arm into the table) only appear when all three run together.

The workflow splits into two stages so each can be developed and debugged
independently:

- **Pick** covers detection, approach, and grasp. The arm moves to a
  pre-grasp pose above the object, descends, closes the gripper on the
  object, and lifts.
- **Place** covers transport and release. The arm moves the grasped
  object to a target location, descends, opens the gripper, and retreats.

Both stages reuse the obstacle definitions and geometry-attachment patterns
from [Obstacles](/motion-planning/obstacles/) and the arm-motion patterns
from the table above.

## How-tos

{{< cards >}}
{{% card link="/motion-planning/move-an-arm/move-to-pose/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/move-with-constraints/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/constraints/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/move-by-joint-positions/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/stream-joint-positions/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/multiple-waypoints/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/pose-clouds/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/pick-an-object/" noimage="true" %}}
{{% card link="/motion-planning/move-an-arm/place-an-object/" noimage="true" %}}
{{< /cards >}}
