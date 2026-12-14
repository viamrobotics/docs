---
linkTitle: "Viam mobile app"
title: "Teleoperate an arm with your phone"
weight: 35
layout: "docs"
type: "docs"
description: "Move an arm and its gripper by moving your phone or your hands, with the Viam mobile app's arm controller."
capabilities: ["teleop", "mobile-app"]
diataxis: how-to
date: "2026-12-02"
---

Use the Viam mobile app's arm controller to move an arm by moving your phone.
While you hold the control area, the arm follows your phone's movement and turning; let go and it stops.
If the arm has a gripper, you can open and close it from the same screen.

On an iPhone with a TrueDepth front camera, the arm controller can follow your hand instead, or both hands with one arm each.
See [Control the arm with your hands](#control-the-arm-with-your-hands).

## Prerequisites {#prerequisites}

- The Viam mobile app 1.30.0 or later, from the [App Store](https://apps.apple.com/vn/app/viam-robotics/id6451424162) or [Google Play](https://play.google.com/store/apps/details?id=com.viam.viammobile&hl=en&gl=US).
- A phone that supports AR tracking: ARKit on iOS, or ARCore on Android.
  To control the arm with your hands instead, you need the Viam mobile app 1.33.0 or later on an iPhone with a TrueDepth front camera.
- A machine with a configured arm. See [Add an arm](/hardware/common-components/add-an-arm/).
- The arm, or its gripper, in the frame system. The app moves the gripper if it has a frame, and otherwise the arm. See [Edit a frame in the Viam app](/motion-planning/frame-system/overview/#edit-a-frame-in-the-viam-app).

{{< alert title="Caution" color="caution" >}}
Teleop planning checks the arm against itself, but not against obstacles such as a table or wall.
Keep the arm's surroundings clear, and start with small, slow movements.
See [What the planner checks](/teleop/how-arm-teleop-works/#what-the-planner-checks).
{{< /alert >}}

## Phone orientation {#phone-orientation}

The arm controller orients its axes based on your phone's orientation when the controller opens, and the gripper tracks the phone's position in that space.
Turning or tilting your phone turns the gripper the same way.

For best results, open the arm controller with your phone pointing along the arm's X axis.
Either way, begin with slow movements to learn the orientation.

To reorient the axes, point the top of your phone along the arm's X axis, tap the recalibrate button in the arm controller's top bar, then tap **Recalibrate** (Viam mobile app 1.33.0 or later).
On earlier versions, close and reopen the arm controller with the phone in a new position.

## 1. Open the arm controller {#open-the-arm-controller}

1. In the Viam mobile app, open the machine.
1. Point the top of your phone along the arm's X axis, as in [Phone orientation](#phone-orientation), then tap **...**, then **Arm controller**.
   If your phone also supports hand tracking, choose **Use your phone** on **Select Control Mode**.
   In Viam mobile app 1.33.0 and later, you can instead tap **Teleop** on the arm's card, choose **Use your phone** and a gripper if the sheet asks, and tap **Start**.
1. If the machine has more than one arm ready, choose the arm on **Select Arm**.
   If it has more than one gripper ready, choose the gripper you want on **Select Gripper**, or **Arm only (no gripper)**.
   The list includes every ready component that uses the gripper API, such as obstacles and grippers on other arms.
1. Allow camera access when the app asks.
   The app uses the camera to track how your phone moves.
1. Move your phone slowly until the status reads **Ready**.

{{< alert title="Caution" color="caution" >}}
The app moves the gripper it uses, not the arm you chose, and with only one gripper ready, it uses that gripper without asking.
Make sure that gripper is mounted on the arm you chose, or the other arm moves.
{{< /alert >}}

## 2. Drive the arm {#drive-the-arm}

1. Press and hold the control area.
   The status changes to **Controlling**.
1. Move and turn your phone slowly.
   The arm moves by as much as your phone has moved and turned since you pressed.
1. Let go to stop.
   The arm stops where it is.
   The arm also stops if AR tracking drops for more than half a second or you leave the app.
   Press the control area again to continue.

To move the arm farther than you can reach in one hold, let go, move your phone back, and press again.
Each new hold starts from where the arm is.

## 3. Open and close the gripper {#open-and-close-the-gripper}

While you hold the control area, drag your finger up to close the gripper and down to open it.
Letting go stops the gripper.

## 4. Verify the arm follows your phone {#verify-the-arm-follows-your-phone}

Hold the control area and move your phone a few centimeters up, then forward.
The status reads **Controlling**, and the arm, or its gripper, moves up and then forward by about the same distance.

## Control the arm with your hands {#control-the-arm-with-your-hands}

In hand mode, the arm follows your hand, which the phone tracks with its front camera.
Pinch your thumb and index finger to move the arm, and open them to stop it.

1. Stand the phone up with its screen facing you, within about a meter, and face along the arm's X axis.
   Reaching toward the phone moves the arm along X, left and right follow Y, and up and down follow Z.
1. Open the machine, tap **...**, then **Arm controller**, and choose **Use your hands** on **Select Control Mode**.
   You can also tap **Teleop** on the arm's card and choose **Use your hands**.
1. To control two arms, open the controller from **...**, not **Teleop**, and choose **Use both hands** on **Select Arm**.
   Pick the arm for your left hand first, and then the arm for your right hand.
1. Hold your open palm up facing the phone for two seconds, until the status changes from **Raise your palm** to **Ready**.
   With one arm, use your right hand.
1. Pinch your thumb and index finger, and move your hand slowly.
   The arm stops as soon as you open them, your hand leaves the camera's view, or the phone moves.
   Turning or tilting your hand turns the gripper the same way.
   The first 10° of a turn is ignored, so small wrist movements don't turn the gripper, and **Movement scale** doesn't apply to turning.

While you pinch, bring your other three fingertips onto your thumb to close the gripper, and spread them again to open it.
The gripper only responds while you pinch: open your entire hand and the arm stops, with the gripper left as it is.

## Manage a session {#manage-a-session}

- **Change how far the arm moves:** set **Movement scale** in the arm controller's settings.
  At 2.00, moving your phone 1 centimeter moves the arm 2 centimeters.
  When you control two arms with your hands, each arm has its own scale.
  Turning isn't scaled: the arm turns as much as the phone does.
  Scale up for an arm bigger than your reach, down for a smaller one.
- **Undo a movement:** tap **Return to last position** to move the arm back to where it was when you last pressed the control area.
  Tap it again to step back through earlier holds.
  This move goes through regular motion planning, not the teleop pipeline.

## Troubleshooting {#troubleshooting}

{{% expand "Arm controller isn't in the menu" %}}
The app shows **Arm controller** only for a machine with an arm, on a phone that supports AR tracking or, in Viam mobile app 1.33.0 and later, hand tracking.
Check that the arm is configured and the machine is online, and that your phone supports ARKit or ARCore, or is an iPhone with a TrueDepth front camera.
{{% /expand %}}

{{% expand "No arm is ready to control yet" %}}
The machine's arm isn't ready.
Check the arm's status and logs on the machine, and fix any configuration error.
{{% /expand %}}

{{% expand "AR tracking won't start or keeps dropping" %}}
AR tracking needs light and a view with visible texture, not a blank wall or a dark room.
Improve the lighting, keep the camera uncovered, and move your phone slowly.
{{% /expand %}}

{{% expand "Teleop session ended on the machine" %}}
The machine's teleop pipeline is no longer running, for example because the machine restarted or reconfigured its motion service, or another client stopped teleop for the same arm.
Check that the machine is online, then let go and press the control area again.
{{% /expand %}}

{{% expand "Failed to set reference: Could not get world pose" %}}
Neither the arm nor its gripper has a frame in the frame system, so the app can't find where the arm is.
Add a frame to the arm.
See [Edit a frame in the Viam app](/motion-planning/frame-system/overview/#edit-a-frame-in-the-viam-app).
{{% /expand %}}

## What's next {#whats-next}

- [How arm teleoperation works](/teleop/how-arm-teleop-works/): what the motion service does with your phone's movement, and why a session stops.
- [Teleoperate machines](/teleop/overview/): other ways to drive a machine by hand, such as a leader arm.
- [Viam mobile app](/monitor/default-interface/#viam-mobile-app): everything else the app does.
