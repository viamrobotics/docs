---
linkTitle: "Record demonstrations"
title: "Record demonstrations for training"
weight: 50
layout: "docs"
type: "docs"
description: "Record teleoperated demonstrations as task-tagged sequences with the recording web app, then review which to keep."
capabilities: ["teleop", "data-capture"]
diataxis: how-to
date: "2026-12-02"
---

Teleoperate an arm through a task again and again, and record each attempt as an episode: one sequence of camera images and arm data, tagged with the task.
Then review the episodes and keep the good ones, ready to add to a dataset and train a policy.

{{< alert title="Why record demonstrations" color="note" >}}
A robot policy is an ML model that drives an arm through a task from what its cameras see, such as a vision-language-action (VLA) model.
It learns by imitation: from many demonstrations of the task, it learns how the arm should move for each camera view, so that once deployed it does the task without you.
To learn more, see [Types of models](/train/overview/#types-of-models) and [After teleop](/teleop/overview/#after-teleop).
{{< /alert >}}

## Prerequisites {#prerequisites}

- Working teleop for the arm, from [a leader arm](/teleop/leader-follower/), [a clutch](/teleop/clutch/), or the SO-101 module's joint mirroring.
  The recording app drives teleop through the teleop service's `start`, `stop` and `status` commands.
- Cameras that see the task, configured on the machine.
- A capture control sensor and the data management service set up to use it.
  See [Capture data on demand](/data/capture-sync/capture-on-demand/).
- An `erh:vmodutils:arm-position-saver` switch for each arm, holding its home pose, such as `leader-home` and `follower-home`.
  See [Save a home pose](/teleop/record-and-replay/#save-a-home-pose).

## How recording works {#how-recording-works}

The recording app runs in your browser and connects to the machine.
When you start an episode, it tells the capture control sensor to start capture at the session's FPS; when the episode ends, it stops capture.
The data management service saves each episode as one sequence, tagged `task:<task>`, `session:<session-id>` and `fps:<fps>`.
Nothing is captured between episodes, so you can reset the scene without recording it.
For how sequences work, see [Sequences](/data/sequences/).

### What the app finds on your machine {#what-the-app-finds-on-your-machine}

The app doesn't talk to arms directly, so it works with any arm and any number of cameras.
It looks for:

- **A teleop service:** a generic service that answers a `status` command with `running`, such as a `viam:teleop` service.
  **T** needs exactly one, so to teleoperate two arms, drive both from one service, as in [Drive two followers](/teleop/leader-follower/#advanced-drive-two-followers).
- **Home pose savers:** switches whose positions are named `idle`, `update config` and `go to`, such as `erh:vmodutils:arm-position-saver` switches.
- **Capture control sensors:** the app shows a camera feed for each camera in the chosen sensor's `resources`.

The app saves the home set, tasks and session settings in your browser, so another browser or computer starts without them.

## 1. Choose what each episode captures {#choose-what-each-episode-captures}

List what to record in the capture control sensor's `resources`.
Record the follower, not the leader: a trained policy drives the follower, and it only sees the follower's joints and cameras.

```json {class="line-numbers linkable-line-numbers"}
{
  "resources": [
    { "resource_name": "arm", "method": "JointPositions" },
    { "resource_name": "gripper", "method": "DoCommand" },
    { "resource_name": "cam", "method": "GetImages" },
    { "resource_name": "overview-cam", "method": "GetImages" }
  ]
}
```

- `JointPositions` records the follower arm's joints.
- `DoCommand` records the follower gripper's opening.
  It needs the gripper module's own command for reading the position, such as `{"get": true}` for an xArm gripper or `{"command": "get_position"}` for an SO-101 gripper; check your gripper module's documentation for its command.
  Set that command as the input in the gripper's own data capture configuration, with `disabled: true`.
  See [Capture a configured method only while recording](/data/capture-sync/capture-on-demand/#capture-a-configured-method-only-while-recording).
- `GetImages` records each camera.

Leave each resource's own data capture off, so it captures only during episodes, and every resource captures at the same rate, the session's FPS.
Don't set the sensor's `default_capture_frequency_hz`: a nonzero value captures between episodes too.
For the sensor's other attributes, see [Add the `capture-control` sensor](/data/capture-sync/capture-on-demand/#add-the-sensor).

## 2. Open the recording app {#open-the-recording-app}

Open the [capture control web app](https://capture-control-webapp_viam-labs.viamapplications.com) and choose your machine.

To serve the app from the machine instead, add the `viam-labs:capture-control-webapp` module and a `generic` service with the model `viam-labs:capture-control:webapp`, then open `http://<machine-ip>:8888`.
Either way, the machine and your browser need internet access.

## 3. Set up the session {#set-up-the-session}

In the app, choose the home set (the arm-position-saver switches that **H** sends home) and your capture control sensor as the **Controller**.
Then set the session's FPS, number of episodes, episode length and reset time, and add a task for each thing you'll demonstrate, such as "put the block in the box".
Leave FPS at its default, 10, and use the same FPS for every session you'll train on together: training rejects sequences recorded at mixed rates.

Each episode's task becomes its instruction in the dataset.
An ACT policy ignores the instruction and learns one behavior from every episode, so record one task per dataset for ACT.
A language-conditioned policy such as SmolVLA follows the instruction, so one dataset can hold several tasks.

## 4. Record episodes {#record-episodes}

Before you start a session, practice the task a few times with teleop on, so your first episodes are as good as your last.

1. Press **H** to send the arms home.
   **H** also turns teleop off, and leaves it off.
1. Take hold of the leader, then press **T** to turn teleop on.
1. Press the number of the task you're about to demonstrate.
1. Press **Enter** to start the session.
   Recording of the first episode starts at once.
1. Demonstrate the task, then press **Space** to end the episode.
   With an episode length set, the episode also ends on its own.
1. Reset the scene and return the arms to the starting pose.
   The next episode starts when the reset time runs out, or when you press **Space**.
   While teleop is off, the app waits for **Space**.
1. Repeat until the session has recorded all its episodes, or press **Esc** to stop it early.

Make each demonstration look like the others: start from the same pose, move at a steady pace, and end every episode with the task done.
A policy learns from what it sees, so hesitations and failed attempts teach it to hesitate and fail.
If a demonstration goes wrong, finish the episode and discard it in review.

Vary where the objects start, spread about evenly across the work area: the center, left, right, near the arm's base, and far from it.
A policy does worst where its demonstrations were thinnest.
Keep people and extra objects out of the cameras' view.

Pressing **T** during an episode turns teleop off and ends the episode.

## 5. Review episodes {#review-episodes}

When the session ends, open **Review session**, and press **K** to keep or **D** to discard each episode as it plays.
The app tags each episode's sequence `review:keep` or `review:discard`, and deletes nothing.

Discard an episode if the task failed, the arm paused for a long time, the gripper grasped again, the arm left a camera's view, or the app marked the episode partial.
When in doubt, discard it; you can always record more.
For reviewing earlier sessions, see [Reviewing episodes](https://github.com/viam-labs/capture-control-webapp#reviewing-episodes) in the app's README.

## 6. Verify the kept episodes {#verify-the-kept-episodes}

On the **DATA** tab, click **SEQUENCES** and filter by the tag `review:keep`.
Each episode you kept is listed as a sequence, with the arm, gripper and camera resources you chose in step 1.
See [View sequences](/data/sequences/#view-sequences).

## Troubleshooting {#troubleshooting}

{{% expand "T is disabled, with No devrel:so101:teleop service found or teleop services found; T needs exactly one" %}}
The app uses a teleop service only when it finds exactly one generic service that answers a `status` command with `running`.
With none, check that the teleop service is configured and running.
With more than one, remove the others, or record without **T** and **H** by turning teleop on and off yourself.
{{% /expand %}}

{{% expand "Teleop stopped itself, with an error banner" %}}
The teleop service stopped during an episode and reported why.
Press **Space** to end the episode, fix the cause, and discard the episode in review.
For teleop errors, see [When teleop fails](/teleop/how-arm-teleop-works/#when-teleop-fails).
{{% /expand %}}

{{% expand "Keep and Discard are unavailable" %}}
The episode's frames are still syncing.
The buttons unlock once the frames catch up, or after 15 seconds with no new frames, when the app marks the episode partial.
{{% /expand %}}

{{% expand "Gripper capture fails with DoCommand missing payload" %}}
The gripper has no `DoCommand` data capture configured, so there's no input to send.
Configure it with `disabled: true`, as in [step 1](#choose-what-each-episode-captures).
{{% /expand %}}

{{% expand "An episode ended early or split into two sequences" %}}
The capture control sensor failed while you were recording.
Check the **LOGS** tab for warnings about the capture control sensor, and discard the episode in review.
{{% /expand %}}

## What's next {#whats-next}

- [Add sequences to a dataset](/data/sequences/#add-sequences-to-a-dataset): turn the kept episodes into training data.
- [Create a dataset](/train/create-a-dataset/): build and prepare a dataset for training.
- [SO-101: Training a VLA Policy](https://www.viam.com/education/vla-training): record demonstrations, train a policy, and run it on an SO-101.
