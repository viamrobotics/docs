---
linkTitle: "Viam mobile app"
title: "Teleoperate an arm with your phone"
weight: 35
layout: "docs"
type: "docs"
description: "Move an arm and its gripper by moving your phone, with the Viam mobile app's arm controller."
capabilities: ["teleop", "mobile-app"]
diataxis: how-to
date: "2026-12-02"
---

Use the Viam mobile app's arm controller to move an arm by moving your phone.
While you hold the control area, the arm follows your phone's movement and turning; let go and it stops.
If the arm has a gripper, you can open and close it from the same screen.

## Prerequisites {#prerequisites}

- The Viam mobile app 1.30.0 or later, from the [App Store](https://apps.apple.com/vn/app/viam-robotics/id6451424162) or [Google Play](https://play.google.com/store/apps/details?id=com.viam.viammobile&hl=en&gl=US).
- A phone that supports AR tracking: ARKit on iOS, or ARCore on Android.
- A machine with a configured arm. See [Add an arm](/hardware/common-components/add-an-arm/).
- The arm, or its gripper, in the frame system. The app moves the gripper if it has a frame, and otherwise the arm. See [Edit a frame in the Viam app](/motion-planning/frame-system/overview/#edit-a-frame-in-the-viam-app).

{{< alert title="Caution" color="caution" >}}
Teleop planning checks the arm against itself, but not against obstacles such as a table or wall.
Keep the arm's surroundings clear, and start with small, slow movements.
See [What the planner checks](/teleop/how-arm-teleop-works/#what-the-planner-checks).
{{< /alert >}}

## 1. Open the arm controller {#open-the-arm-controller}

1. In the Viam mobile app, open the machine.
1. Point the top of your phone along the arm's X axis, as in [step 2](#face-the-arms-x-axis), then tap **...**, then **Arm controller**.
1. If the machine has more than one arm or gripper, choose the arm on **Select Arm** and the gripper on **Select Gripper**, or **Arm only (no gripper)**.
1. Allow camera access when the app asks.
   The app uses the camera to track how your phone moves.

The status at the top of the screen reads **Initializing**.

{{< alert title="Caution" color="caution" >}}
When you choose a gripper, the app moves that gripper, not the arm you chose, and falls back to the arm only if the gripper has no frame.
**Select Gripper** lists every gripper on the machine, including grippers on other arms, so if you choose one mounted on a different arm, that other arm moves.
Choose the gripper mounted on the arm you chose.
{{< /alert >}}

## 2. Face the arm's X axis {#face-the-arms-x-axis}

The arm controller sets its directions when it opens: the direction your phone faces then becomes the arm's forward (X), with left as Y and up as Z.
Open it while pointing the top of your phone along the arm's X axis.
After that, how you hold the phone doesn't matter; the arm moves and turns by as much as the phone does, along those directions.
If the arm moves in the wrong direction, close the arm controller, face the arm's X axis, and open it again.
Tap the help icon on the arm controller for a reminder.

Move your phone slowly until the status reads **Ready** and the control area reads **HOLD TO CONTROL**.

## 3. Drive the arm {#drive-the-arm}

1. Press and hold the control area.
   The status changes to **Controlling**.
1. Move and turn your phone slowly.
   The arm moves by as much as your phone has moved and turned since you pressed.
1. Let go to stop.
   The arm stops where it is.

To move the arm farther than you can reach in one hold, let go, move your phone back, and press again.
Each new hold starts from where the arm is.

## 4. Open and close the gripper {#open-and-close-the-gripper}

While you hold the control area, drag your finger up to close the gripper and down to open it.
Letting go stops the gripper.

The **Open**, **Grab** and **Stop** buttons below the control area work whether or not you're holding it.

## 5. Verify the arm follows your phone {#verify-the-arm-follows-your-phone}

Hold the control area and move your phone a few centimeters up, then forward.
The status reads **Controlling**, and the arm, or its gripper, moves up and then forward by about the same distance.

## Manage a session {#manage-a-session}

- **Change how far the arm moves:** tap the settings icon and set **Movement scale**.
  At 2.00, moving your phone 1 centimeter moves the arm 2 centimeters.
  Scale up for an arm bigger than your reach, down for a smaller one.
- **Undo a movement:** tap **Return to last position** to move the arm back to where it was when you last pressed the control area.
  Tap it again to step back through earlier holds.
  This move goes through regular motion planning, not the teleop pipeline.

## Troubleshooting {#troubleshooting}

{{% expand "Arm controller isn't in the menu" %}}
The app shows **Arm controller** only for a machine with an arm, on a phone that supports AR tracking.
Check that the arm is configured and the machine is online, and that your phone supports ARKit or ARCore.
{{% /expand %}}

{{% expand "No arm is ready to control yet" %}}
The machine's arm isn't ready.
Check the arm's status and logs on the machine, and fix any configuration error.
{{% /expand %}}

{{% expand "Install Google Play Services for AR, then try again" %}}
On Android, AR tracking needs Google Play Services for AR.
Install or update it from Google Play, then open the arm controller again.
{{% /expand %}}

{{% expand "The control area stays gray and reads Move your phone slowly to start tracking" %}}
AR tracking hasn't started yet.
Move your phone slowly around a well-lit area with visible texture, not a blank wall or a dark room.
{{% /expand %}}

{{% expand "Control released: tracking lost" %}}
The app lost AR tracking for more than half a second, so it released control and stopped the arm.
Move your phone more slowly, keep the camera uncovered, and improve the lighting, then press the control area again.
{{% /expand %}}

{{% expand "Control released: app left the foreground" %}}
The app released control and stopped the arm because it was no longer on screen, for example because a call or notification took over.
Return to the app and press the control area again.
{{% /expand %}}

{{% expand "Teleop session ended on the machine" %}}
The machine's teleop pipeline is no longer running, for example because the machine restarted or reconfigured its motion service, or another client stopped teleop for the same arm.
Check that the machine is online, then let go and press the control area again.
{{% /expand %}}

{{% expand "An error such as zero IK solutions produced, and the arm stops following" %}}
The motion service couldn't plan a move to where your phone is pointing, usually because that pose is out of the arm's reach.
The session keeps running, and the arm follows again once your phone points somewhere it can reach.
Move your phone back toward where you started, or let go and tap **Return to last position**.
See [When teleop fails](/teleop/how-arm-teleop-works/#when-teleop-fails).
{{% /expand %}}

{{% expand "Failed to set reference: Could not get world pose" %}}
Neither the arm nor its gripper has a frame in the frame system, so the app can't find where the arm is.
Add a frame to the arm. See [Edit a frame in the Viam app](/motion-planning/frame-system/overview/#edit-a-frame-in-the-viam-app).
{{% /expand %}}

## What's next {#whats-next}

- [How arm teleoperation works](/teleop/how-arm-teleop-works/): what the motion service does with your phone's movement, and why a session stops.
- [Teleoperate machines](/teleop/overview/): other ways to drive a machine by hand, such as a leader arm.
- [Viam mobile app](/monitor/default-interface/#viam-mobile-app): everything else the app does.
