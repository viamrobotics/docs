---
linkTitle: "Leader-follower"
title: "Drive any arm from a leader arm"
weight: 20
layout: "docs"
type: "docs"
description: "Mirror a leader arm's end-effector pose onto a follower arm of the same or a different model with the teleop module."
capabilities: ["teleop"]
diataxis: how-to
date: "2026-12-02"
---

Guide a small leader arm by hand, and a follower arm copies it: the follower's gripper tracks the leader's tip, scaled up or down and placed where you choose in the follower's workspace.
The examples on this page use an SO-101 leader driving a uFactory xArm6, but you can configure any leader arm and any six-joint follower arm to work with the `viam:teleop` module.

{{< course id="so-101" eyebrow="Have a matched pair of SO-101 arms? Learn to drive one from the other in this free course" >}}

## Prerequisites {#prerequisites}

- `viam-server` 0.132.0 or later.
- A follower arm with six or more joints, configured, with a frame in the frame system. See [Add an arm](/hardware/common-components/add-an-arm/).
  A five-joint follower, such as an SO-101, usually can't reach the poses the leader asks for; see [Pose mirroring versus joint mirroring](/teleop/how-arm-teleop-works/#pose-mirroring-versus-joint-mirroring).
- The follower's gripper, configured with a frame whose parent is the follower arm. See [Edit a frame in the Viam app](/motion-planning/frame-system/overview/#edit-a-frame-in-the-viam-app).
- A leader arm, configured, with **no** frame.
  The teleop pipeline sends commands to every arm in the frame system, so a leader in the frame system fights your hand.
  To configure an SO-101, see [Configure the arm](/tutorials/so-arm101-palletizing/configure-the-arm/).
- The `viam:teleop` module, added to the machine from the [registry](https://app.viam.com/module/viam/teleop).

{{< alert title="Caution" color="caution" >}}
Teleop planning doesn't check obstacles, and a follower larger than its leader travels farther than your hand does.
Keep the follower's workspace clear, keep a hand on the leader for the whole session, and keep the follower's emergency stop within reach.
See [What keeps a session safe](/teleop/how-arm-teleop-works/#what-keeps-a-session-safe).
{{< /alert >}}

## How the mapping works {#how-the-mapping-works}

The `leader-follower` service reads the leader's end-effector pose 60 times a second and turns it into a target pose for the follower:

- `leader_tool_offset_mm` moves the point it reads from the leader's wrist to the leader's tip.
- `scale` multiplies the leader's movement, so a small leader can sweep a large follower's reach.
- `origin_translation_mm` and `origin_orientation` place the leader's base in the follower's world.
- `tool_orientation` turns the result to match the follower's tool, since two arms rarely define "pointing forward" the same way.

The service sends each target to the motion service's teleop pipeline, which plans joint positions for the follower and moves it.
For how the pipeline works, see [How arm teleoperation works](/teleop/how-arm-teleop-works/).

## 1. Add the leader-follower service {#add-the-leader-follower-service}

Add a `generic` service with the model `viam:teleop:leader-follower`, and give it these attributes:

```json {class="line-numbers linkable-line-numbers"}
{
  "leader_arm": "leader-arm",
  "follower_component": "gripper",
  "leader_hold": "manual"
}
```

- `leader_arm` is the leader arm's name.
  It's always the arm, not its gripper; to mirror the leader's tip rather than its wrist, set `leader_tool_offset_mm` in [step 2](#place-the-leader-in-the-followers-world).
- `follower_component` is the frame the follower moves to match the leader's tip.
  Name the follower's gripper, so the gripper's tip, not the arm's flange, tracks the leader.
  Name the arm only when the follower has no gripper in the frame system; its flange then tracks the leader.
- `leader_hold` decides how the service frees the leader for your hand when a session starts.
  `manual` uses the arm's manual mode.
  Use `none` for a leader that's always free to move by hand.

For an SO-101 leader, also set `"manual_mode": {"release_torque": true}` in the leader arm's own attributes, with `devrel:so101-arm` 0.14.0 or later.
Manual mode then turns the leader's motors off, rather than leaving them stiff against your hand.

For a full description of all attributes, see the [`viam:teleop` module README](https://github.com/viam-modules/teleop).

## 2. Place the leader in the follower's world {#place-the-leader-in-the-followers-world}

Add the mapping attributes from [How the mapping works](#how-the-mapping-works).
These values suit an SO-101 driving an xArm6:

```json {class="line-numbers linkable-line-numbers"}
{
  "leader_arm": "leader-arm",
  "follower_component": "gripper",
  "leader_hold": "manual",
  "scale": 2.5,
  "leader_tool_offset_mm": { "x": 0, "y": 0, "z": 100 },
  "tool_orientation": {
    "type": "ov_degrees",
    "value": { "x": 0, "y": 0, "z": 1, "th": -90 }
  },
  "align_on_start": true
}
```

Set `scale` to the follower's reach divided by the leader's.
Set `leader_tool_offset_mm` to the distance from the leader's end-effector frame to its fingertips.

Tune the mapping by starting sessions, as in [step 4](#start-a-session).
With `align_on_start`, each session first drives the leader to where the mapping says the follower is, then releases it, so a wrong mapping shows as a visible difference between the two arms:

- **The leader's tip points a different way from the follower's:** change `tool_orientation`.
- **The leader ends up far from the follower, or at the edge of its reach:** change `origin_translation_mm` so the follower's starting pose maps into the middle of the leader's workspace.
  A good starting value is the follower's home position minus `scale` times the leader's tip position.
  The `status` command reports the gap after alignment as `align_position_error_mm` and `align_orientation_error_deg`.
  To make `start` refuse a gap larger than you want, set `align_max_position_error_mm`.
- **The follower moves too far or too little for your hand:** change `scale`.

A leader with fewer joints than the follower can't always match the follower's pose, so some gap is normal.
The service keeps that gap as a fixed offset for the session.

{{< alert title="Caution" color="caution" >}}
With `align_on_start`, the leader moves under its own power when a session starts.
Keep your hand clear of the leader's joints until it stops moving and the session starts, then take hold of it.
{{< /alert >}}

## 3. Mirror the gripper {#mirror-the-gripper}

To open and close the follower's gripper with the leader's, name both grippers and tell the service how to read one and command the other.
For an SO-101 leader and an xArm gripper, add:

```json {class="line-numbers linkable-line-numbers"}
{
  "leader_gripper": "leader-gripper",
  "follower_gripper": "gripper",
  "leader_gripper_commands": {
    "on_start": [{ "command": "set_torque", "enable": false }]
  },
  "leader_gripper_read_command": { "command": "get_position" },
  "leader_gripper_read_key": "position_percentage",
  "follower_gripper_mode": "command",
  "follower_gripper_command": { "set": "$steps" }
}
```

- `leader_gripper_commands` turns the SO-101 leader's gripper motor off when a session starts, so you can move its trigger.
- `leader_gripper_read_command` and `leader_gripper_read_key` read how far open the leader's gripper is, from 0 to 100.
- `follower_gripper_command` is the DoCommand the service sends to the follower's gripper.
  Use the command the follower gripper's module expects for setting its position, such as `{ "set": <position> }` for an xArm gripper, with a token where the position goes.
  The service replaces the token with the leader's opening each time it changes.

Which token to use, or whether to use one at all, depends on what the follower's gripper accepts:

- **A position in its own units**, such as an xArm gripper's 0 (closed) to 850 (open): use `"$steps"`, and set `gripper_range` to the gripper's fully open value.
  `$steps` is the leader's percentage times `gripper_range`, divided by 100 and rounded.
  `gripper_range` defaults to 850, so with the leader's gripper half open, an xArm gripper receives `{ "set": 425 }`.
- **A percentage from 0 to 100:** use `"$pct"`, the leader's percentage itself.
- **Only open and close commands:** set `follower_gripper_mode` to `open_close`, the default, and leave out `follower_gripper_command`.
  The service opens the follower's gripper when the leader's is more than 60% open, and closes it when the leader's is less than 40% open.
  It won't start with a `follower_gripper_command` unless `follower_gripper_mode` is `command`.

If the follower's gripper closes when the leader's opens, set `"gripper_invert": true`, which flips the leader's percentage before the service uses it.

## 4. Start a session {#start-a-session}

Send the service this DoCommand, for example from the service's card on the **CONTROL** tab:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "start" }
```

With `align_on_start`, the leader moves to match the follower, then goes limp; take hold of it once it stops moving.
Without it, take hold of the leader before you send `start`: nothing moves, and the follower copies the leader's movement from where each arm is now.

To end the session, send:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "stop" }
```

The follower stops where it is, and the leader's motors turn back on, so it holds its position.

## 5. Verify the follower tracks the leader {#verify-the-follower-tracks-the-leader}

Move the leader slowly by a few centimeters, then send:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "status" }
```

The follower moves `scale` times as far as the leader, in the same direction.
In the response, the pair under `pairs` reports `running` as `true`, `sends` rises each time you move the leader and send `status` again, and `errors_total` stays at 0.

## Troubleshooting {#troubleshooting}

{{% expand "The session stops right after start, with zero IK solutions produced" %}}
`stopped_reason` is `pipeline_error`, and `pipeline_error` holds the motion service's error.
The follower can't reach the pose the leader maps to, usually because it has only five joints or because the mapping puts it at the edge of its reach.
Use a follower with six or more joints, or change `origin_translation_mm` and `scale` as in [step 2](#place-the-leader-in-the-followers-world).
{{% /expand %}}

{{% expand "start fails while the motion service reports an error" %}}
The service won't start a session while the teleop pipeline reports an error, such as an arm fault or an emergency stop.
Clear the fault on the follower, then send `start` again.
{{% /expand %}}

{{% expand "The session stops, and stopped_reason is session_lost or max_errors" %}}
`session_lost` means the motion service no longer knows the follower, for example because the machine reconfigured.
`max_errors` means 10 reads or sends in a row failed; `last_error` holds the last one.
Check that both arms are online, then send `start` again.
See [When teleop fails](/teleop/how-arm-teleop-works/#when-teleop-fails).
{{% /expand %}}

{{% expand "The leader stays stiff or limp after the session stops on an error" %}}
When a session stops on its own, the service keeps holding the leader, because your hand may still be on it.
Send `stop` to release it.
{{% /expand %}}

{{% expand "The leader resists your hand" %}}
The leader's motors are still on.
Set `leader_hold` to `manual`; for an SO-101, also set `"manual_mode": {"release_torque": true}` on the leader arm, as in [step 1](#add-the-leader-follower-service).
{{% /expand %}}

{{% expand "The follower lags behind fast movements" %}}
The service limits how fast the follower's target moves, to 250 mm/s and 180°/s by default, whatever `scale` is.
The `status` command counts capped targets in `speed_limited`.
Move the leader more slowly, or raise `max_speed_mm_per_s` and `max_rotation_deg_per_s` if your follower can safely go faster.
{{% /expand %}}

{{% expand "The follower's gripper moves in steps, behind the leader's" %}}
The service sends one gripper command at a time and waits for it to finish before sending the latest opening.
A follower gripper whose command returns only once the jaws arrive, such as the xArm gripper's `set`, therefore updates about once a second.
Open and close the leader's gripper slowly, and pause before you grab.
{{% /expand %}}

{{% expand "status shows a climbing rejected count" %}}
The service throws out leader readings that jump too far, too fast, and counts them in `rejected`.
A count that keeps climbing usually means a loose leader cable or a noisy servo.
{{% /expand %}}

{{% expand "The follower moves in a different direction from the leader" %}}
The leader's base isn't oriented the same way as the follower's in the mapping.
Set `origin_orientation` to the leader base's rotation in the follower's world, then align again as in [step 2](#place-the-leader-in-the-followers-world).
{{% /expand %}}

## Advanced: Drive two followers {#advanced-drive-two-followers}

One service can run several leader-follower pairs, such as two leaders driving two followers.
List them in `pairs`; each entry has a `name` and the attributes it changes, and inherits the rest from the top level:

```json {class="line-numbers linkable-line-numbers"}
{
  "leader_hold": "manual",
  "scale": 2.5,
  "pairs": [
    {
      "name": "right",
      "leader_arm": "right-leader-arm",
      "follower_component": "right-gripper"
    },
    {
      "name": "left",
      "leader_arm": "left-leader-arm",
      "follower_component": "left-gripper",
      "origin_translation_mm": { "x": 0, "y": 1000, "z": 105 }
    }
  ]
}
```

`start`, `stop` and `status` act on every pair, or on one when you add `"pair": "<pair-name>"`.

## What's next {#whats-next}

- [Record demonstrations for training](/teleop/record-demonstrations/): capture what the follower sees and does while you teleoperate it.
- [How arm teleoperation works](/teleop/how-arm-teleop-works/): what the pipeline does with each target, and why a session stops.
- [Drag an arm with a clutch](/teleop/clutch/): move the follower in strokes instead, so its reach isn't tied to the leader's.
- [SO-101: Teleop and Motion Capture](https://www.viam.com/education/so101): mirror one SO-101 onto another joint by joint.
