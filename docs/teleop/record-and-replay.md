---
linkTitle: "Record and replay"
title: "Record and replay arm motions"
weight: 40
layout: "docs"
type: "docs"
description: "Record an arm's motion while you teleoperate it, then replay it on command and return to a home pose."
capabilities: ["teleop"]
diataxis: how-to
date: "2026-12-02"
---

Show an arm a motion once by teleoperating it, then have it repeat that motion on command, starting from and returning to a home pose you choose.

## Prerequisites {#prerequisites}

- A working teleop setup for the arm, such as [a leader arm](/teleop/leader-follower/) or [a clutch](/teleop/clutch/).
  Any way of moving the arm works, since the recorder reads the arm's joint positions, not the teleop service.
- The `devrel:arm-recorder` module, 0.4.0 or later, and the `erh:vmodutils` module, added to the machine from the registry.

{{< alert title="Caution" color="caution" >}}
Playback moves the arm without a hand on any controls, and it doesn't check obstacles.
Keep the arm's workspace clear, and keep its emergency stop within reach.
{{< /alert >}}

## How replay works {#how-replay-works}

The recorder samples the arm's joint positions 10 times a second while you record, and saves them as a named session on the machine.
When you play a session, the recorder first moves the arm to the session's first position, then moves it through the rest in one smooth motion, and finally sends it to your home pose.
The velocity and acceleration limits you set apply to the first move and the recorded motion, and the first move can sweep across the workspace from wherever the arm was left.
The return home runs at the home switch's own speed.
Because playback runs at those limits, it takes a different time from the recording.

## 1. Save a home pose {#save-a-home-pose}

A home pose is a fixed position that every recording starts from and every playback returns to.

1. Add a `switch` component with the model `erh:vmodutils:arm-position-saver`, named `home-pose`, with these attributes:

   ```json {class="line-numbers linkable-line-numbers"}
   {
     "arm": "arm"
   }
   ```

1. Move the arm to its home pose, for example by teleoperating it.
1. Set the `home-pose` switch to position `1` from its card on the **CONTROL** tab.
   The switch saves the arm's joint positions into its own configuration as `joints`.

To send the arm home at any time, set the switch to position `2`.
For the switch's other attributes, see the [`erh:vmodutils` module](https://github.com/erh/vmodutils#model-erhvmodutilsarm-position-saver).

## 2. Add the recorder {#add-the-recorder}

Add a `sensor` component with the model `devrel:arm-recorder:recorder`, named `recorder`, with these attributes:

```json {class="line-numbers linkable-line-numbers"}
{
  "arm": "arm",
  "home_pose": "home-pose",
  "max_velocity_rads_per_sec": 0.5,
  "max_acceleration_rads_per_sec": 1.0
}
```

- `arm` is the arm to record and replay: the follower, if you teleoperate it from a leader arm.
- `home_pose` is the switch from step 1; the arm returns there after each playback.
- `max_velocity_rads_per_sec` and `max_acceleration_rads_per_sec` limit every joint during playback, but not on the return home.
  Without them, the arm moves at its driver's default speed.
  Start slow, and raise them once playback looks right.

To record and replay a gripper too, add two more attributes:

```json {class="line-numbers linkable-line-numbers"}
{
  "gripper": "gripper",
  "gripper_position_key": "position_percentage"
}
```

- `gripper` is the gripper to record and replay along with the arm.
- `gripper_position_key` is the key that holds the gripper's position, both in its reply to `{"command": "get_position"}` and in the `{"command": "set_position"}` command.
  For an SO-101 gripper, it's `position_percentage`.

The gripper's module must support both DoCommands.
An SO-101 gripper does; an xArm gripper doesn't.

For a full description of all attributes, see the [`devrel:arm-recorder:recorder` model documentation](https://github.com/viam-devrel/arm-recorder/blob/main/devrel_arm-recorder_recorder.md).

## 3. Record a motion {#record-a-motion}

1. Send the arm home by setting the `home-pose` switch to position `2`.
1. Start teleoperating the arm.
1. Send the recorder this DoCommand, with a name for the motion:

   ```json {class="line-numbers linkable-line-numbers"}
   { "command": "start_recording", "session": "wave" }
   ```

1. Teleoperate the arm through the motion.
1. Send:

   ```json {class="line-numbers linkable-line-numbers"}
   { "command": "stop_recording" }
   ```

   The response reports the number of positions saved as `frame_count`.

1. Stop teleoperating, so that the teleop service no longer moves the arm.

## 4. Test playback {#test-playback}

Send:

```json {class="line-numbers linkable-line-numbers"}
{ "command": "play", "session": "wave" }
```

The arm moves to where the recording started, repeats the motion, and returns to the home pose.
While it plays, the recorder's readings on the **CONTROL** tab report `state` as `playing`; when the arm is home, `state` is `idle` again, with no `last_error`.

## Play a recording from code {#play-a-recording-from-code}

`play` is an ordinary DoCommand, so a script, an app, or another module can send it to the recorder with any SDK.
See [Use DoCommand in SDK code](/reference/sdks/docommand/#use-docommand-in-sdk-code).

The `devrel:arm-recorder` module also has a `reactor` service that plays a recording when a vision service detects an object.
See the [`devrel:arm-recorder:reactor` model](https://github.com/viam-devrel/arm-recorder/blob/main/devrel_arm-recorder_reactor.md).

## Manage recordings {#manage-recordings}

- **Stop a playback:** send `{ "command": "stop_playback" }`.
  The arm stops where it is and doesn't return home.
- **List recordings:** send `{ "command": "list_sessions" }`.
- **Delete a recording:** send `{ "command": "delete_session", "session": "wave" }`.
- **Find a recording's file:** each recording is a JSON file on the machine, `$VIAM_MODULE_DATA/<session>.json`, with its joint positions and any gripper positions.
  Copy it from there to back it up.

## Troubleshooting {#troubleshooting}

{{% expand "The arm sweeps fast to the start of the recording" %}}
The first move of a playback goes straight from wherever the arm is to the recording's first position, and without velocity limits it runs at the arm driver's default speed.
Set `max_velocity_rads_per_sec` and `max_acceleration_rads_per_sec`, and send the arm home before you play.
{{% /expand %}}

{{% expand "The arm stops partway and doesn't return home" %}}
The playback was stopped or failed.
A failed playback halts the arm and reports why in the recorder's `last_error` reading.
Fix the cause, send the arm home, and play again.
{{% /expand %}}

{{% expand "Playback fails because the recorder is busy" %}}
The recorder runs one recording or playback at a time, and it counts the return to the home pose as part of the playback.
Wait until `state` is `idle`, or send `stop_recording` if a recording is still running.
{{% /expand %}}

{{% expand "Playback cuts corners compared with the recording" %}}
The arm blends through the recorded positions, so it can take a shorter path between positions that are far apart.
Raise `playback_interpolation_steps`, which adds positions between each pair of recorded ones.
{{% /expand %}}

{{% expand "Playback fails because the session has gripper data" %}}
The session was recorded with a gripper, but the recorder has no `gripper` configured now.
Add the gripper back to the recorder's configuration, then play again.
{{% /expand %}}

## What's next {#whats-next}

- [Record demonstrations for training](/teleop/record-demonstrations/): record camera images and arm data while you teleoperate, to train a policy instead of replaying one motion.
- [How arm teleoperation works](/teleop/how-arm-teleop-works/): what moves the arm while you record.
- [Move an arm in the 3D scene](/visualization/3d-scene/move-mode/): set poses by dragging the arm in the Viam app instead.
