---
linkTitle: "Default control interface"
title: "Default control interface"
weight: 25
layout: "docs"
type: "docs"
description: "Use the CONTROL tab or the Viam mobile app to remotely test and operate your machines."
capabilities: ["teleop", "mobile-app"]
diataxis: reference
aliases:
  - /manage/troubleshoot/teleoperate/default-interface/
  - /fleet/control/
  - /manage/app-usage/
  - /monitor/teleoperate/
---

The CONTROL tab provides a ready-made interface for testing and operating any configured machine. Every component and service on the machine gets a control card with relevant controls and readouts. No code required.

For a purpose-built operator interface with only the widgets you need, see [Teleop workspaces](/monitor/teleop-workspaces/). For a fully custom app with SDK access, see [Build apps](/build-apps/).

## Web UI

Navigate to your machine's page in the Viam app and click the **CONTROL** tab.

Each configured component and service appears as a card. What you can do depends on the resource type:

| Resource type      | What you can do                                                                                                                             |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Arm                | Move joints, set joint positions, read current positions                                                                                    |
| Base               | Drive with an arrow pad, set speed with a power slider                                                                                      |
| Board              | Read and write GPIO pins, ADC/DAC values                                                                                                    |
| Button             | View button state, simulate press                                                                                                           |
| Camera             | View live feed, capture frames                                                                                                              |
| Encoder            | Read position and ticks                                                                                                                     |
| Gantry             | Move axes, read positions                                                                                                                   |
| Gripper            | Open, close, stop, and set the percent open on grippers that support it                                                                     |
| Input controller   | View button and axis states                                                                                                                 |
| Motor              | Set power, set RPM, go to position, read position                                                                                           |
| Movement sensor    | Read position, orientation, compass heading, angular and linear velocity, linear acceleration, and accuracy (whichever the sensor supports) |
| Power sensor       | Read voltage, current, power, battery percent                                                                                               |
| Sensor             | Read current values                                                                                                                         |
| Servo              | Set angle, read current angle                                                                                                               |
| Switch             | Toggle position                                                                                                                             |
| Generic component  | Send custom commands (DoCommand)                                                                                                            |
| Chat model service | Chat with a model, list the available models, load and unload LoRA adapters                                                                 |
| Discovery service  | View discovery results                                                                                                                      |
| ML model service   | Run inference                                                                                                                               |
| Navigation service | Send custom commands (DoCommand), get status                                                                                                |
| SLAM service       | View map and pose                                                                                                                           |
| Vision service     | Run detections and classifications on camera feeds                                                                                          |
| Generic service    | Send custom commands (DoCommand)                                                                                                            |

A card also has a **Move** section when its component's frame can be moved by the motion service: the component has joints, or it is attached to a frame that does, such as a gripper or camera mounted on an arm.
The section starts with a link, **Use the 3D scene to visualize and preview movement before executing**, that opens the [3D scene](/visualization/3d-scene/) with the component selected.
Below it, the section moves the component with the [motion service](/reference/apis/services/motion/)'s `Move`:

- **Motion service**: the motion service to use. This selector appears only when the machine has more than one, counting the default `builtin` service. It defaults to a motion service you configured rather than `builtin`.
- **Component**: the frame to move. It starts on the component whose card you opened.
- **Destination frame**: the reference frame the destination pose is expressed in. The default is `world`, and choosing another component sets it back to `world`.
- **Destination pose**: the target pose, with translations in millimeters. It starts as the component's current pose in the destination frame.
- **World state** and **Constraints**: optional JSON that the section passes to `Move`.

Click **Execute** to call `Move` with these values.
`Move` blocks until the motion completes. To interrupt it, stop the component that's moving: for a gripper or camera mounted on an arm, stop the arm.

You can switch between machine parts directly from the CONTROL tab using the part selector at the top.

### Stop all resources

The **Stop** button at the top of the CONTROL tab calls the machine API's [`StopAll`](/reference/apis/robot/#stopall) on the selected part.
The button is available while the page is connected to the machine.
It is not an emergency stop: it asks each resource to stop, and how a resource responds depends on its implementation.

`StopAll` does two things on the part:

1. It cancels every operation in progress.
   Each API call that `viam-server` is handling is an operation, including a `DoCommand` call that hasn't returned yet and a motion service `Move`.
2. It calls `Stop` on every resource that can stop, such as arms, bases, motors, and grippers.

Canceling an operation cancels the context of its call.
A `DoCommand` handler, including one in a module, ends early only if it checks that context and returns when it is canceled.
A handler that ignores its context runs to completion.
To cancel one operation instead of all of them, list operations with `GetOperations` and cancel one with `CancelOperation`, for example [from the CLI](/cli/drive-a-machine/).

### Code sandbox

The CONTROL tab includes a code sandbox for TypeScript, Python, and Go programs.
Click **Sandbox** in the sidebar under **Code** to open it, and pick a language with the toggle in the editor header.

The sandbox editor is pre-filled with a starter program based on the machine's configured resources.
You can edit the code, run it, and see output in the console below the editor.
You do not need to supply an API key or address:

- **TypeScript** programs run in your browser, against your live machine using the page's existing connection.
- **Python** and **Go** programs run in a cloud sandbox. The sandbox starts automatically when you open the code sandbox with Python or Go selected (Python is the default) or switch to either language. You can edit while it starts, and **Run** is available once it connects. The sandbox provides code checking and runs your program with a temporary API key for this machine, which Viam revokes when the run ends.

A TypeScript program can import only `@viamrobotics/sdk`.
Any other import, including other `@viamrobotics/` packages, stops the run with an error that names the import.

A Python or Go program reads its machine's connection details from environment variables, which the starter program uses so that no key appears in the code:

- `VIAM_API_KEY` and `VIAM_API_KEY_ID`: the temporary API key for this run
- `VIAM_MACHINE_ADDRESS`: the machine's address
- `VIAM_PART_ID`: the machine part's ID

A cloud sandbox disconnects after 5 minutes of inactivity, and after 3 hours in any case.
Your code stays in the editor; click **Reconnect** to start a new sandbox.

Use the sandbox to:

- Test SDK calls interactively before writing a full application
- Experiment with component and service methods on a live machine
- Prototype a sequence of commands without setting up a local development environment

Programs are not persisted.
Navigating away from the sandbox discards your code.
Use the download button to save your program as a file before leaving.

## Viam mobile app

[Install the app, sign in, and find a machine](/monitor/mobile-app/).
On **Control**, expand a resource card to see its readings and controls.

| Card             | What you can do                                                                                                                                                                                                       |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Camera or sensor | Watch the live feed or refresh sensor readings. **Latest Capture** shows the most recent cloud record (version 1.30.0 or later).                                                                                      |
| Data manager     | Tap **Sync** to [request a sync and check the result](/data/capture-sync/capture-and-sync-data/#verify-sync-on-your-phone) (version 1.30.0 or later).                                                                 |
| Motor            | Adjust speed and direction from the [motor card](/tutorials/control/control-motor/#option-2-control-from-the-mobile-app).                                                                                             |
| Gripper          | Open or close the gripper. **Percent open** (version 1.33.0 or later) appears only if the [gripper supports it](/hardware/common-components/add-a-gripper/).                                                          |
| Arm              | [Set joint positions or a pose](#move-an-arm-from-its-card), or [use your phone or hands](/teleop/phone/) to move the arm. Hand control requires version 1.33.0 or later and an iPhone with a TrueDepth front camera. |

For resources that support `DoCommand`, you can [save commands as favorites](/reference/sdks/docommand/#save-commands-as-favorites).

### Check a live reading

1. Open the machine and check that a green dot appears next to its name.
1. Open **Control** and expand the camera or sensor card.
   For a camera, look for movement in the live feed.
   For a sensor, check **GetReadings** and watch **Updated at** advance, or tap the refresh icon to request another reading.

In version 1.30.0 and later, **Latest Capture** shows the last reading or image synced to the cloud, not a live one.
Check its timestamp before using it to diagnose a problem.
See [Verify sync on your phone](/data/capture-sync/capture-and-sync-data/#verify-sync-on-your-phone).

### Choose a layout

Tap the grid icon next to search to open **Layout**.
Tap **Add saved layout**, choose a layout from your organization, then tap **Apply**.
This changes your view of this part. Organization owners can create shared layouts with **+** and edit them from the saved layout's menu.
Edits to a shared layout affect everyone who uses it.

If a card is missing, clear the search and resource filters and expand any collapsed folders.
A layout can hide a card or omit a resource added later.
Tap **Reset** in **Layout** to return to the default view.
To customize your view, drag cards to reorder them, use the eye icon to hide or show cards, then tap **Apply**.
If a saved layout is selected, first tap **...** next to its name and tap **Remove**.

### Move an arm from its card

In version 1.28.0 and later, expand the arm's card on **Control**.
Keep the area around the arm clear.
To stop the arm while it's moving, tap **STOP** on its card.

- **Joint Positions** tab: fine and coarse step buttons move each joint 1 or 10 degrees.
- **Pose Values** tab: with **Live** on, an arrow pad moves the arm in X, Y, and Z. With **Live** off, X, Y, and Z have fine and coarse step buttons of 1 or 10 mm. The orientation values have step buttons of 0.01 or 0.1 in both modes.
- **Live** is on by default and moves the arm with each step. Turn it off to set several values, then tap **Execute** to move the arm.
- In the `world` frame, pose moves go through the machine's motion service. A **Motion service** picker appears when the machine has more than one. In the `local` frame, the arm moves itself.
- For an arm that supports manual mode, a **Manual** switch on the card turns manual mode on and off (Viam mobile app 1.29.0 or later).

For tasks outside **Control**, see [machine status and favorites](/monitor/monitor/), [logs and configuration](/monitor/troubleshoot/#investigate-a-problem-on-your-phone), and [images and datasets](/data/mobile-images/).
