---
title: "Phase 2: Configure the cell"
linkTitle: "2. Configure the cell"
type: "docs"
layout: "docs"
date: "2026-12-02"
slug: "configure-the-cell"
weight: 20
description: "Set up the physical cell, add the config that defines every resource, edit your per-cell values, and teleoperate the xArm6 with the SO-ARM101 leader."
workshop: "xarm-act-stacking"
toc_hide: true
phase: 2
phase_total: 7
time_estimate: "75 minutes"
prev: "/tutorials/xarm-act-stacking/platform-mental-model/"
next: "/tutorials/xarm-act-stacking/record-demonstrations/"
capabilities:
  [
    "hw-arm",
    "hw-camera",
    "frame-system",
    "motion-planning",
    "teleop",
    "machine-config",
    "docs",
  ]
diataxis: workshop
draft: true
---

In this phase you build the cell and get the leader steering the follower. You set up the hardware, paste in one config that defines every resource, then review each resource and edit the values that depend on your setup. The phase ends when moving the leader moves the xArm6.

## Set up the cell {#set-up-the-cell}

Clear a work area on the table in front of the xArm6. Mount the RealSense camera on the xArm6 wrist.

Mount the scene webcam to the side of the stacking area, about 90 degrees from the direction the xArm reaches, raised and angled down at 30 to 45 degrees. Where you put it decides what the policy can see:

- **Not in front of the arm.** A camera facing the xArm's base sees the forearm and wrist cover the stack at the moment of release, which is exactly when the policy needs to see whether the blocks line up.
- **From the side,** the arm enters the frame from one edge and the stack stays visible under the gripper. The angle also shows height, so the camera sees the red block sitting on the green one.
- **Raised and angled down,** the frame shows mostly table rather than the room behind it, and the gripper stays in view while it lifts and carries the block. People and objects moving in the background are noise the policy has to learn to ignore.

Place the blocks at the farthest corners of where you'll scatter them and check they stay in frame. Then lock the mount. The policy learns this exact viewpoint, so don't move the camera between recording and deployment.

{{<imgproc src="/tutorials/xarm-act-stacking/cell-layout.jpg" resize="1200x" declaredimensions=true alt="The workshop cell: the xArm6 at the edge of a white table with the red and green blocks in front of it, the scene webcam on a clamped stand to the side, the SO-ARM101 leader arm on the near corner, and a laptop running the capture-control webapp." class="imgzoom">}}

Place the leader arm where you can reach it comfortably and where it can't hit the follower's workspace. Where you put it matters in **Edit the teleop mapping**, when you describe its position to the teleop service.

## Add the cell config {#add-the-cell-config}

The companion repo's `config/cell.json` holds every resource in this phase, so you don't add them one by one. You paste it into your machine config, then edit the values that differ per cell.

1. Open your machine's **CONFIGURE** tab and switch to **JSON** mode.
2. Replace the contents with `config/cell.json` from the [companion repo](https://github.com/viam-devrel/xarm-act-stacking).
3. Save.

Pasting replaces the machine's whole config, so start from a new machine, or copy anything you want to keep first.

{{<imgproc src="/tutorials/xarm-act-stacking/cell-config.png" resize="1200x" declaredimensions=true alt="The machine's CONFIGURE tab after pasting cell.json, listing xarm, xarm-gripper, wrist-cam, scene-cam, leader-arm, leader-gripper, follower-home, leader-home, teleop, and the other resources." class="imgzoom">}}

The resource names in `cell.json` are the names every later phase uses, so don't rename them. Edit only the values that differ per cell, in each resource's card or in JSON mode:

- The xArm `host` IP address.
- The leader's serial `port`.
- The webcam's `video_path`.
- The table obstacle's size and pose.
- The teleop mapping.

Each step below shows the part of the resource you review. Change only the values the step names.

## Review the follower: xArm6 and gripper {#review-the-follower-xarm6-and-gripper}

The xArm6 is the follower. The `viam:ufactory` module provides both the arm and the gripper. The gripper's `arm` attribute makes the arm a dependency of the gripper, because the gripper shares the arm's connection.

Edit the `host` on `xarm` to your arm's IP address:

```json
{
  "host": "192.168.1.100"
}
```

The gripper config points at the arm:

```json
{
  "arm": "xarm"
}
```

The gripper also has a frame with `parent: "xarm"`, 105 mm out from the flange and turned 180 degrees, with a box geometry around the jaws so the motion planner keeps them clear of the table. The frame matters because teleop drives the gripper frame (`follower_component`), so the gripper's tool center point, not the arm's flange, tracks the leader. For the general concept, see [Arm and end effector frames](/motion-planning/frame-system/end-effector-frames/).

Open the **CONTROL** tab and find the `xarm` test card. Press **Current position** under **MoveToPosition** to fill the pose values. Then jog a joint a small amount with the **+** and **-** buttons.

{{< alert title="The arm is about to move" color="caution" >}}
Clear the workspace and keep the e-stop within reach. Change one joint by a small amount at a time.
{{< /alert >}}

{{< checkpoint >}}
Pressing **Current position** fills the pose values, and jogging a joint moves the physical xArm6. If nothing moves, confirm `host` is correct and check the **LOGS** tab for a connection error.
{{< /checkpoint >}}

## Review the cameras {#review-the-cameras}

You have two cameras. Edit the webcam's `video_path` to match your machine.

`wrist-cam` is the RealSense, configured for color only. That way `GetImages` returns no depth image, and training sees exactly two image features: `wrist-cam` and `scene-cam`. Both cameras run at 640 by 480, which is plenty for the policy and keeps every frame small.

```json
{
  "sensors": ["color"],
  "width_px": 640,
  "height_px": 480
}
```

Plug the RealSense into a USB 3 port with a USB 3 cable. Over USB 2, it can stall and return stale frames or none at all.

{{<imgproc src="/tutorials/xarm-act-stacking/wrist-camera-mount.jpg" resize="1200x" declaredimensions=true alt="The RealSense mounted on the xArm6's wrist above the gripper, looking down at the red and green blocks on the table." class="imgzoom">}}

`scene-cam` is a USB webcam. Set its device path:

```json
{
  "video_path": "<your-webcam-video-path>"
}
```

To find the webcam's path or ID, see [Using `video_path`](/reference/components/camera/webcam/#using-video_path). An ID is more consistent than a path.

Open the **CONTROL** tab and check each camera card. With the arm at home, the views should look like this: the wrist camera looks straight down at the work area, and the scene camera sees the blocks from the side, with the arm entering from one edge.

{{<imgproc src="/tutorials/xarm-act-stacking/camera-views.jpg" resize="1296x" declaredimensions=true alt="Two 640 by 480 camera frames. Left, the wrist-cam view straight down at the green and red blocks, with the gripper fingertips at the bottom edge. Right, the scene-cam view from the side, with the arm base at the left and both blocks on the table." class="imgzoom">}}

{{< checkpoint >}}
Both `wrist-cam` and `scene-cam` show a live color image. The `wrist-cam` card shows color only. If a card is blank, check the **LOGS** tab for a camera error and confirm the `video_path`.
{{< /checkpoint >}}

## Edit the leader: SO-ARM101 arm and gripper {#edit-the-leader-so-arm101-arm-and-gripper}

The config adds `leader-arm` and `leader-gripper`. The leader is a hand-guided SO-ARM101. You only need to edit its serial `port`.

To find the port, add the SO-ARM101 module's discovery service the way [Phase 2 of the SO-ARM101 palletizing tutorial](/tutorials/so-arm101-palletizing/configure-the-arm/) describes. Its **TEST** panel returns a suggested arm config with the detected `port` filled in. Copy the `port` value into `leader-arm`'s `port`. Don't add the components the discovery service suggests, because your config already has them.

```json
{
  "port": "/dev/ttyUSB0"
}
```

The leader gripper is the SO-ARM101's sixth servo on the same serial bus, so its config points at the arm:

```json
{
  "arm": "leader-arm"
}
```

You need both because teleop's `leader_gripper` and `follower_gripper` mirror the jaw. Closing the leader's jaw closes the xArm gripper.

## Edit the table obstacle {#edit-the-table-obstacle}

The builtin motion service plans every teleop step and checks it for collisions. The config includes the table as a box obstacle, so the follower never plans through it.

Measure your table, then edit the obstacle's size and pose. The geometry origin is the center of the box, so for a 40 mm thick table whose top is at world z = 0, translate the frame to z = -20.

```json
{
  "geometries": [{ "type": "box", "x": 1800, "y": 1100, "z": 40 }]
}
```

```json
{
  "parent": "world",
  "translation": { "x": 500, "y": 0, "z": -20 },
  "orientation": {
    "type": "ov_degrees",
    "value": { "x": 0, "y": 0, "z": 1, "th": 0 }
  }
}
```

These values are an example. Use your own measurements. For the full config shape, see [Configure workspace obstacles](/motion-planning/obstacles/configure-workspace-obstacles/).

## Review the teleop service {#review-the-teleop-service}

The `teleop` service reads the leader's tool pose, maps it into the follower's frame, and hands it to the motion service, which plans the xArm's joints. It's the `viam:teleop` module's `viam:teleop:leader-follower` model, a generic service. Review its config:

```json
{
  "leader_arm": "leader-arm",
  "leader_gripper": "leader-gripper",
  "follower_component": "xarm-gripper",
  "follower_gripper": "xarm-gripper",
  "leader_tool_offset_mm": { "x": 0, "y": 0, "z": 100 },
  "tool_orientation": {
    "type": "ov_degrees",
    "value": { "x": 0, "y": 0, "z": 1, "th": -90 }
  },
  "leader_hold": "manual",
  "leader_gripper_commands": {
    "on_start": [{ "command": "set_torque", "enable": false }]
  },
  "leader_gripper_read_command": { "command": "get_position" },
  "leader_gripper_read_key": "position_percentage",
  "follower_gripper_mode": "command",
  "follower_gripper_command": { "set": "$steps" },
  "gripper_range": 850,
  "gripper_invert": false
}
```

`follower_component` is the frame the motion service positions, so it's the gripper. `follower_gripper` is the gripper that mirrors the leader's jaw. Both point to `xarm-gripper`.

`leader_tool_offset_mm` moves the mirrored point out to the tip of the stock SO-ARM101 leader handle. Without it, leader rotations pivot the follower off its tip.

`tool_orientation` is a fixed rotation that reconciles the two arms' tool conventions. The SO-ARM101's tool frame sits a quarter turn from the xArm gripper's, so without it the xArm's gripper is turned 90 degrees from the leader's.

`leader_hold: "manual"` puts the leader in manual mode while teleop runs, so you can move it by hand. The `set_torque` command frees the leader's gripper trigger at the same time.

The gripper attributes mirror the jaw proportionally:

- Every tick, the service sends `leader_gripper_read_command` to the leader gripper and reads its opening, from 0 to 100, at `leader_gripper_read_key`.
- `follower_gripper_mode: "command"` sends `follower_gripper_command` to the xArm gripper, with `$steps` replaced by the opening scaled to `gripper_range`. The xArm gripper's range is 0 to 850.
- Without `"command"` mode, the default `open_close` mode only opens or closes the follower, at 60 and 40 percent. Proportional mirroring gives the policy a smoother gripper signal to learn from.
- If squeezing the leader's trigger opens the xArm gripper instead of closing it, set `gripper_invert` to `true`.

The service caps how fast the follower moves, at 250 mm per second and 180 degrees per second by default (`max_speed_mm_per_s` and `max_rotation_deg_per_s`). You can't turn the caps off. If you move the leader faster, the xArm lags behind it.

## Edit the teleop mapping {#edit-the-teleop-mapping}

`gripper_invert` and `leader_tool_offset_mm` are already set in the previous step. Three attributes place the leader relative to the xArm. They depend on where you put the leader in **Set up the cell**.

- `scale` multiplies the leader's translation about its base, so a desktop arm can span the follower's larger workspace. The default is `1`.
- `origin_translation_mm` is the position of the leader's base in the follower's world frame, in millimeters, as `{x, y, z}`.
- `origin_orientation` is the orientation of the leader's base in the follower's world frame, in the same syntax as a frame's `orientation` (for example `ov_degrees`).

```json
{
  "scale": 2.5,
  "origin_translation_mm": { "x": 0, "y": 0, "z": 0 },
  "origin_orientation": {
    "type": "ov_degrees",
    "value": { "x": 0, "y": 0, "z": 1, "th": 0 }
  }
}
```

`cell.json` sets `align_on_start` to `true`, so you can tune these:

```json
{
  "align_on_start": true
}
```

On `start`, the leader drives itself to match the follower's pose. If the mapping is wrong, you see the offset as a visible mismatch between the two arms. Without `align_on_start`, nothing moves on `start`: the service absorbs any offset between the arms, which hides a wrong mapping. For every attribute and its default, see the [teleop module's documentation](https://github.com/viam-modules/teleop#model-viamteleopleader-follower).

Tune in a short loop:

1. Send `start`.
2. Move the leader along one axis.
3. Compare the directions of the leader and the xArm.
4. If the arms are offset, adjust `origin_translation_mm`. The SO-ARM101 can't reach every pose the xArm can, so pick an origin that puts the xArm's home pose in the middle of the leader's reach: `origin_translation_mm` is the xArm's home position minus `scale` times the leader's tip position.
5. If an axis is reversed or swapped, fix the sign or rotation in `origin_orientation`. If the arm covers too much or too little distance, adjust `scale`.
6. Send `stop`, save, and repeat.

## Review the home poses {#review-the-home-poses}

The config adds two `erh:vmodutils:arm-position-saver` switches, `follower-home` and `leader-home`. Don't create them. Move each arm to a safe home pose, then save that pose to its switch.

To save a pose, open the **CONTROL** tab and jog the arm to its home pose. Then find the switch's card and set it to position 1 ("update config") to save the pose. Set it to position 2 ("go to") to confirm the arm returns there. Position 0 is the idle state. Save with position 1 before you use position 2. For more on the switch, see [Phase 3 of the pick-and-place tutorial](/tutorials/pick-and-place/static-positions/).

In [Phase 3](/tutorials/xarm-act-stacking/record-demonstrations/), the **H** key in the capture-control webapp stops teleop and moves each arm to its saved pose between episodes.

{{< checkpoint >}}
Open the `teleop` service's DoCommand test panel and send `{"command": "start"}`. Move the leader. The xArm moves in the same direction. Close the leader's jaw and the xArm gripper closes. Then send `{"command": "stop"}`. If the directions are wrong, return to the tuning loop.
{{< /checkpoint >}}

## If it doesn't move {#if-it-doesnt-move}

Send `{"command": "status"}` to the `teleop` service. The response has a top-level `running` and one entry under `pairs` for each leader and follower pair. Without a `pairs` attribute, your one pair is named `main`. These fields of `pairs.main` matter:

- `stopped_reason` says why the last session ended: `stopped`, `session_lost`, `pipeline_error`, or `max_errors`. Start here.
- `pipeline_error` is the motion service's error, for example a planner failure or a target that collides with the table. Any pipeline error ends the session, and `start` refuses until it clears.
- `last_error` is the most recent error in the teleop loop itself, such as a failed leader read.
- `rejected` counts leader readings thrown out as outliers because they jumped too far, too fast. A climbing count usually means a loose leader cable or a noisy servo.
- `speed_limited` counts ticks where the speed caps held the xArm back. It climbs when you move the leader quickly, which is expected.
- `align_position_error_mm` is how far the leader ended up from the follower's mapped pose after `align_on_start`. A large value means the mapping or the leader's reach is off. To make `start` refuse a large gap, set `align_max_position_error_mm`.

{{< workshop-nav >}}
