---
linkTitle: "Overview"
title: "Teleoperate machines"
weight: 1
layout: "docs"
type: "docs"
description: "Choose how to drive an arm or base by hand: from the Viam app, your phone, a leader arm, or a clutch."
capabilities: ["teleop"]
diataxis: overview
date: "2026-12-01"
---

Viam gives you several ways to move a machine by hand.
Find your goal and input device in the table, then follow the page it points to.

## Choose a teleop method {#choose-a-teleop-method}

| Goal                                                                         | What you move      | Input                     | Where to start                                              |
| ---------------------------------------------------------------------------- | ------------------ | ------------------------- | ----------------------------------------------------------- |
| Test or debug any component from a browser                                   | Any component      | Viam app controls         | [Default control interface](/monitor/default-interface/)    |
| Give an operator a focused view with only the controls a task needs          | Any component      | TELEOP tab widgets        | [Teleop workspaces](/monitor/teleop-workspaces/)            |
| Drive a wheeled base                                                         | A base             | Gamepad or joystick       | [Drive a rover with a gamepad](/tutorials/control/gamepad/) |
| Move an arm without a laptop or a second arm                                 | An arm and gripper | Your phone                | [Teleoperate an arm with your phone](/teleop/phone/)        |
| Guide an arm by hand from a second arm, of the same model or a different one | An arm and gripper | A leader arm              | [Drive any arm from a leader arm](/teleop/leader-follower/) |
| Move an arm in strokes, repositioning your hand between them                 | An arm and gripper | A leader arm and a clutch | [Drag an arm with a clutch](/teleop/clutch/)                |

Teleop workspaces are a different feature with a similar name.
They're dashboards of widgets on the **FLEET** page's **TELEOP** tab, not a way to mirror your hand's motion onto an arm.

## Leader arms {#leader-arms}

With the `viam:teleop` module, you can guide one arm by hand and have another arm follow.
The module maps the leader arm's tool pose onto the follower through the motion service, so the two arms don't have to be the same model, and it caps how fast the follower moves.
To set it up, see [Drive any arm from a leader arm](/teleop/leader-follower/).
For how the mapping, planning and speed caps work, see [How arm teleoperation works](/teleop/how-arm-teleop-works/).

Some arm models can be paired with a leader arm built to match them.
The SO-101 module's own teleop service copies the leader's joint angles straight onto an identical SO-101 follower, with no pose mapping or planning in between.
It responds faster and needs less setup, but it works only for that matched pair.
Pose mirroring usually can't drive a follower with fewer than six joints, such as the SO-101: the motion service fails to find joint positions that reach the leader's pose.
For a matched pair like that, mirror joint positions instead.
To learn more, see [Pose mirroring versus joint mirroring](/teleop/how-arm-teleop-works/#pose-mirroring-versus-joint-mirroring).
To set it up, see the [`devrel:so101-arm` module](https://app.viam.com/module/devrel/so101-arm) or the [SO-101: Teleop and Motion Capture](https://www.viam.com/education/so101) course.

## After teleop {#after-teleop}

Teleop is often the first step in teaching an arm a task:

- **Teleoperate:** drive the follower through the task by hand.
- **Record:** capture the motion to [replay it](/teleop/record-and-replay/), or [record demonstrations](/teleop/record-demonstrations/) as sequences of camera images and joint positions.
- **Curate:** review the recordings and add the good ones to a dataset. See [Sequences](/data/sequences/).
- **Train:** train a policy on the dataset. See [Train ML models](/train/overview/).
- **Deploy:** run the trained policy on the machine, which then does the task without you.

## Learn by doing {#learn-by-doing}

{{< course id="so-101" eyebrow="Want to try leader-arm teleop on real hardware?" >}}
