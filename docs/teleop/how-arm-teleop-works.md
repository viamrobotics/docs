---
linkTitle: "How arm teleop works"
title: "How arm teleoperation works"
weight: 5
layout: "docs"
type: "docs"
description: "How the motion service's teleop pipeline and joint mirroring move a follower arm, and what limits and stops a session."
capabilities: ["teleop", "motion-planning"]
diataxis: explanation
date: "2026-12-01"
---

Arm teleoperation turns a hand's motion into a follower arm's motion.
The hand is your phone, a leader arm you guide, or another tracked device.
Viam connects the two in one of two ways: through the motion service, which plans the follower's joints from a target pose, or straight to the follower's joints, copying a matching leader's joint angles.

Which one your setup uses explains most of what you see.
It decides whether the follower lags, how fast it can move, whether it avoids obstacles, and what makes a session stop.

## The motion service's teleop pipeline {#the-motion-services-teleop-pipeline}

The Viam mobile app's arm controller and the `viam:teleop` module both drive the follower through the motion service.
They call four DoCommands on the builtin motion service: `teleop_start`, `teleop_move`, `teleop_stop` and `teleop_status`.

<img src="/teleop-pipeline.svg" alt="The teleop pipeline: a hand source (a phone, a leader arm, or a pose tracker) passes through a mapping of scale, offsets and rotation mode that produces a target pose. Inside the motion service, teleop_move stores only the latest target, the planner solves inverse kinematics from the last plan to that target and checks only self-collision, and the executor smooths the joint positions and sends them to the follower arm. teleop_status reports the pipeline's state, timings and last error back to whatever is doing the mapping." style="width:100%;max-width:720px;height:auto;display:block">

A session starts from the follower's current pose, so nothing moves until you move the leader or your phone.
Each `teleop_move` only stores the newest target pose and returns at once.
A planner runs in the background: when a new target arrives, it solves for joint positions that reach it, starting from where the last plan ended.
An executor sends each planned trajectory to the arm.

Because `teleop_move` only stores a pose, the hand never waits for the arm.
Targets that arrive while the planner is busy replace each other, and only the latest is planned.
The pipeline trades completeness for latency: it follows where your hand is now, not every point it passed through.

Before sending joint positions, the executor smooths each joint with a moving average, set by the motion service's `teleop_smooth_alpha` attribute (default 0.5).
Lower values smooth more and add lag.
By default the executor sends each batch without the arm's own interpolation and without waiting for the move to finish, for the lowest latency; `teleop_interpolate_override` switches to the arm's interpolation.
See the [motion service configuration](/motion-planning/reference/motion-service/#configuration-attributes).

If sending to the arm fails, the executor stops the arm and restarts planning from the arm's actual joint positions.
The failure is reported in `teleop_status`, but the session keeps running.

## What the planner checks {#what-the-planner-checks}

The teleop planner checks the arms in the frame system for collisions with themselves and with each other.
When the `viam:teleop` module drives two arms from one motion service, they're planned together, so one can't be planned into the other.

It doesn't check world obstacles or the motion constraints a `Move` request can carry.
The planner runs again for every new target, many times a second, so it leaves those checks out to keep planning fast enough to follow a hand.
A table or wall you add as an obstacle doesn't stop a teleoperated follower.

The cable twist constraint is the exception: it applies to teleop planning when the request's `extra` sets `cable_constraint`.
See [Cable twist constraint](/motion-planning/reference/motion-service/#cable-twist-constraint).

Teleop sends commands to every arm in the frame system, so leave the leader arm out of the frame system.

## Mapping a hand onto the follower {#mapping-a-hand-onto-the-follower}

The pipeline needs a target pose for the follower, so something has to turn the hand's pose into one.
The `viam:teleop` module does that with a mapping you configure: a scale, so a small leader can sweep a large follower's reach; where the leader's base sits in the follower's world; the offset from the leader's wrist to its tip, so the tip is what the follower copies; and whether orientation carries over as a turn since the session started or as an absolute direction.
To set it up, see [Place the leader in the follower's world](/teleop/leader-follower/#place-the-leader-in-the-followers-world).

The two models use the mapping differently.
`leader-follower` maps the leader's pose onto the follower for the whole session.
`clutch` maps only the change in the hand's pose since you engaged it, so you can let go, move your hand back, and engage again, like lifting a mouse.

For every mapping attribute, see the [`viam:teleop` module README](https://github.com/viam-modules/teleop).
The Viam mobile app's arm controller works like `clutch`: while you hold its control button, it moves the follower by how far your phone has moved and turned since you pressed, multiplied by a movement scale you set in the app.
In hand mode, a pinch takes the place of the button, and your hand's movement takes the place of the phone's.

## Joint mirroring {#joint-mirroring}

The SO-101 module's teleop service skips the motion service.
It reads the leader's joint positions and sends them to the follower as joint positions, 100 times a second by default.
There's no target pose, no inverse kinematics and no planning.

This works only when the leader and follower are the same arm, joint for joint.
It's also the lowest-latency option, and it's what [Viam Education's SO-101 courses](https://www.viam.com/education) use.

When a session starts, the follower may be far from the leader.
The service first moves the follower with the arm's own speed-limited moves.
Once every joint is within 5° of the leader, it switches to streamed setpoints, which have no speed limit.
Five degrees is close enough that the switch happens at a speed your hand is already moving at, rather than as a jump.

## Pose mirroring versus joint mirroring {#pose-mirroring-versus-joint-mirroring}

A leader arm with five joints can't copy its joint angles onto a follower with six.
Even arms with the same number of joints differ in link lengths and joint layout, so the same angles put their tools in different places.
Mapping the tool's pose and solving for the follower's joints is what lets one arm drive another.

|             | Joint mirroring                       | Pose mirroring                                                                                                                                                                                                              |
| ----------- | ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Used by     | `devrel:so101:teleop`                 | `viam:teleop`, the Viam mobile app's arm controller                                                                                                                                                                         |
| Arms        | Identical leader and follower         | Any leader or hand onto a six-joint follower with a frame                                                                                                                                                                   |
| Path        | Straight to the follower's joints     | Motion service planning                                                                                                                                                                                                     |
| Speed limit | None once streaming                   | 250 mm/s and 180°/s in `viam:teleop`                                                                                                                                                                                        |
| Latency     | Lowest                                | Planning adds some                                                                                                                                                                                                          |
| Stops when  | 10 consecutive errors, or you stop it | `viam:teleop`: see [When teleop fails](#when-teleop-fails). Mobile app: when you let go, lose AR tracking, or leave the app; in hand mode, when you open your pinch, your hand leaves the camera's view, or the phone moves |

Pose mirroring needs a follower with six or more joints.
A five-joint follower such as the SO-101 can reach a point from only a few orientations, so most poses a leader or hand produces have no inverse kinematics solution, and the session stops with a `zero IK solutions produced` error.
To drive an SO-101 from an SO-101 leader, use joint mirroring with `devrel:so101:teleop`.

## What keeps a session safe {#what-keeps-a-session-safe}

**The leader is released, so you hold it.**
For a leader to be moved by hand, its motors have to stop holding it.
The SO-101 service turns the leader's torque off when a session starts and back on when it ends.
The `viam:teleop` module does the same through `leader_hold`: `manual` puts the leader in the arm's manual mode, `custom` sends commands you configure, and `none`, the default, leaves the leader alone.
A released leader falls if nobody is holding it, and the follower follows it down.
With joint mirroring, the follower copies the fall with no speed limit.
With `viam:teleop`, the follower travels `scale` times as far as the leader falls, at up to the module's speed caps, and because teleop planning doesn't check obstacles, it doesn't stop for a table or anything else in its path.

{{< alert title="Hold the leader before you start" color="caution" >}}
Take hold of the leader before you start a session, and keep a hand on it until you stop the session.
A follower that's larger than its leader, such as an xArm6 driven by an SO-101, can travel much farther than the leader falls.
{{< /alert >}}

**`viam:teleop` caps the follower's speed.**
However fast your hand moves and whatever the `scale`, the module moves the follower's target no faster than 250 mm/s and 180°/s by default.
You can change the caps but not turn them off.
The defaults keep the planner's lag and overshoot well below speeds at which some arms fault: the uFactory xArm faults above 1000 mm/s in servo mode.

**`viam:teleop` stops on any pipeline error.**
The module reads `teleop_status` five times a second.
If the pipeline reports any error, such as a planning failure, an arm fault or an emergency stop, the module ends the session and removes the follower from the pipeline at once.
Some arm drivers clear their own faults, and removing the follower keeps such an arm from resuming toward an old target.
It refuses to start again while the pipeline still reports an error.

## When teleop fails {#when-teleop-fails}

A `viam:teleop` session ends when the motion service's pipeline reports an error, when the motion service no longer knows the follower (for example, after it's reconfigured), when 10 reads or sends in a row fail, when a tracked hand loses tracking in the clutch model, or when you send `stop`.
The module's `status` command reports which in `stopped_reason`; for each value, see the [`viam:teleop` module README](https://github.com/viam-modules/teleop).

The SO-101 service stops after 10 consecutive errors and reports the last one in `last_error` from its `status` command.

## What's next {#whats-next}

- [Drive any arm from a leader arm](/teleop/leader-follower/): set up pose mirroring with the `viam:teleop` module.
- [Teleoperate an arm with your phone](/teleop/phone/): drive an arm with the Viam mobile app's arm controller.
- [Teleoperate machines](/teleop/overview/): choose a teleop method for your hardware.
- [Motion service configuration](/motion-planning/reference/motion-service/#configuration-attributes): `teleop_smooth_alpha`, `teleop_interpolate_override` and the cable twist constraint.
- [SO-101: Teleop and Motion Capture](https://www.viam.com/education/so101): drive an SO-101 follower with a leader arm, step by step.
