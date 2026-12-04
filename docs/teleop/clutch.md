---
linkTitle: "Clutch"
title: "Drag an arm with a clutch"
weight: 30
layout: "docs"
type: "docs"
description: "Move a follower arm in strokes from a leader arm, engaging and releasing it with start and stop commands."
capabilities: ["teleop"]
diataxis: how-to
date: "2026-12-02"
---

Drive a follower arm from a leader arm only while a clutch is engaged.
Nothing moves until you engage; while engaged, the follower copies how far the leader moves; release, move the leader back, and engage again, like lifting a mouse to reposition it.
Strokes let a small leader drive a follower across its whole reach.

## Prerequisites {#prerequisites}

- `viam-server` 0.132.0 or later.
- A follower arm with six or more joints and its gripper, configured with frames, and a leader arm configured with **no** frame.
  These are the same as for a leader-follower setup; see [Drive any arm from a leader arm](/teleop/leader-follower/#prerequisites).
- The `viam:teleop` module, added to the machine from the [registry](https://app.viam.com/module/viam/teleop).
- Something that can send a DoCommand when you press it and another when you release it, such as a foot pedal, a Stream Deck, a pushbutton on a board's GPIO pin, or a button in your own app.
  To try the clutch with no hardware, you can send the commands from the Viam app.

{{< alert title="Caution" color="caution" >}}
Teleop planning doesn't check obstacles.
Keep the follower's workspace clear, and keep its emergency stop within reach.
See [What keeps a session safe](/teleop/how-arm-teleop-works/#what-keeps-a-session-safe).
{{< /alert >}}

## How the clutch works {#how-the-clutch-works}

A `start` command engages the clutch: the service records where the leader and the follower are, and from then on moves the follower by as much as the leader has moved since `start`, multiplied by `scale`.
Nothing moves at `start`, so the two arms never have to line up.
A `stop` command releases the clutch, and the follower stays where it is.

The service frees the leader for your hand as soon as it's configured, and keeps it free between strokes, so you can move it back without moving the follower.
Because the leader has no frame, the service treats the leader's base as if it faces the same way as the world frame, which is usually the follower's base.
Place the leader facing the same way as the follower, or the follower moves in a different direction from your hand.

For how the service maps the leader onto the follower, see [How arm teleoperation works](/teleop/how-arm-teleop-works/#mapping-a-hand-onto-the-follower).

## 1. Add the clutch service {#add-the-clutch-service}

Add a `generic` service with the model `viam:teleop:clutch`, and give it these attributes:

```json {class="line-numbers linkable-line-numbers"}
{
  "leader_arm": "leader-arm",
  "follower_component": "gripper",
  "leader_hold": "manual",
  "rotation_mode": "relative",
  "scale": 2.5,
  "leader_tool_offset_mm": { "x": 0, "y": 0, "z": 100 }
}
```

- `follower_component` is the follower's gripper, so its tip, not the arm's flange, tracks the leader.
- `leader_hold: manual` puts the leader in its manual mode while the service runs.
  For an SO-101 leader, also set `"manual_mode": {"release_torque": true}` on the leader arm, as for [leader-follower](/teleop/leader-follower/#add-the-leader-follower-service).
- `rotation_mode: relative` turns the follower by as much as the leader has turned since `start`.
  The default, `absolute`, points the follower's tool where the leader's points, which turns the follower suddenly at `start` unless the two arms already point the same way.
- `scale` multiplies how far the follower moves for each millimeter the leader moves.
- `leader_tool_offset_mm` moves the point the service reads from the leader's wrist to its tip.

To mirror the gripper too, add the same gripper attributes as for [leader-follower](/teleop/leader-follower/#mirror-the-gripper).
For a full description of all attributes, see the [`viam:teleop` module README](https://github.com/viam-modules/teleop).

{{< alert title="Caution" color="caution" >}}
The leader goes limp as soon as you save this configuration, and stays limp until you remove the service.
Rest it in a pose where it can't fall before you save.
{{< /alert >}}

## 2. Connect a clutch {#connect-a-clutch}

The service doesn't read a clutch itself.
Whatever you use as a clutch sends this DoCommand to the service when you press it:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "start" }
```

and this one when you release it:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "stop" }
```

Set your input to send those two commands, for example through its module's press and release actions, or with an SDK's `do_command` method from your own code.

To try the clutch without hardware, send the commands from the service's DoCommand card on the **CONTROL** tab.
Save each one as a favorite so you can engage and release with two clicks; see [Save commands as favorites](/reference/sdks/docommand/#save-commands-as-favorites).

## 3. Drag the follower {#drag-the-follower}

1. Take hold of the leader and engage the clutch.
1. Move the leader.
   The follower moves `scale` times as far, in the same direction.
1. Release the clutch.
   The follower stops where it is.
1. Move the leader back to a comfortable position.
   The follower doesn't move.
1. Engage again and continue.

## 4. Verify each stroke moves the follower {#verify-each-stroke-moves-the-follower}

Make two strokes, then send:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "status" }
```

In the response, the pair under `pairs` reports `sessions` as 2, one for each time you engaged, and `sends` above 0.
Between strokes, the follower stays still while you move the leader, and `running` is `false`.

## Troubleshooting {#troubleshooting}

{{% expand "The follower turns suddenly when you engage" %}}
`rotation_mode` is `absolute`, the default, so the follower's tool turns to point where the leader's points.
Set `rotation_mode` to `relative`, as in [step 1](#add-the-clutch-service).
{{% /expand %}}

{{% expand "The follower moves in a different direction from the leader" %}}
The leader's base doesn't face the same way as the world frame.
Turn the leader so its base faces the same way as the follower's, then engage again.
{{% /expand %}}

{{% expand `Engaging fails with "the teleop pipeline reports an error"` %}}
The service won't engage while the motion service's teleop pipeline reports an error, such as an arm fault or an emergency stop.
The text after `not starting:` says what's wrong.
Clear the fault on the follower, then engage again.
{{% /expand %}}

{{% expand "Engaging again doesn't re-center the stroke" %}}
Engaging while the clutch is already engaged does nothing: the stroke continues from where it started.
Release the clutch, then engage again to start a new stroke from where the hand is now.
{{% /expand %}}

{{% expand "The clutch releases on its own" %}}
`stopped_reason` says why: `pipeline_error` for an error from the motion service, `session_lost` when the motion service no longer knows the follower, or `max_errors` after 10 failed reads or sends in a row.
The follower stays where it is; fix the cause, then engage again.
See [When teleop fails](/teleop/how-arm-teleop-works/#when-teleop-fails).
{{% /expand %}}

{{% expand "The leader resists your hand" %}}
The leader's motors are still on.
Set `leader_hold` to `manual`; for an SO-101, also set `"manual_mode": {"release_torque": true}` on the leader arm.
{{% /expand %}}

{{% expand "The follower lags behind the leader or skips small movements" %}}
The service smooths the leader's movement over 200 ms, skips movements smaller than both 3 mm and 3°, and caps the follower's speed at 250 mm/s and 180°/s by default.
Lower `smooth_tau_ms`, `pos_deadzone_mm` and `rot_deadzone_deg` for a quicker, twitchier follower, or raise `max_speed_mm_per_s` and `max_rotation_deg_per_s` if your follower can safely go faster.
{{% /expand %}}

## What's next {#whats-next}

- [Record demonstrations for training](/teleop/record-demonstrations/): capture what the follower sees and does while you drag it.
- [How arm teleoperation works](/teleop/how-arm-teleop-works/): what the pipeline does with each target, and why a session stops.
- [Drive any arm from a leader arm](/teleop/leader-follower/): mirror the leader continuously instead, with no clutch.
