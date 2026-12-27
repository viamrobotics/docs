---
linkTitle: "3D scene widgets"
title: "3D scene widgets"
weight: 40
layout: "docs"
type: "docs"
description: "Overlay live controls for any resource on the machine on the 3D scene, and see the scene from a frame's point of view."
capabilities: ["scene-3d"]
diataxis: reference
aliases:
  - /visualization/3d-scene-tools/3d-scene-widgets/
---

Widgets are floating panels you overlay on the 3D scene so you can drive and read a machine
without leaving the 3D view. Each widget is draggable and resizable. You open control widgets
from the scene's **Settings** panel for any resource on the machine. To see the scene from a
frame's point of view, use the Details panel's [POV tab](#frame-pov) instead.

## Open a control widget

Click **Settings** (gear icon) in the top-right strip of the scene toolbar, then select the **Widgets** tab. The
tab lists the machine's resources grouped by type: a heading per resource type
(**Arm**, **Camera**, **Motor**, and so on), and under it one row per resource of that type,
each showing the resource's name and how many of its widgets are currently open, for example
`1/2`.

Click a resource row to expand it, then toggle on a widget. The row lists the resource's
**Stop** widget first, if it has one, then its controls, then its one-method widgets under an
**API methods** heading. Each widget you turn on opens as its own panel over the viewport,
labeled with the resource's API and titled `<resource-name> · <widget>`. Toggle it off to close
the panel. If the machine has no resources with widgets, the tab reads "No widgets available
for this machine."

Which widgets you have open, and where you dragged and sized their panels, are remembered per
machine part, so the layout you build survives a reload.

## What each resource offers

Control widgets come from the same library of resource controls as the machine's **CONTROL**
tab, so what a resource offers depends on its API. Each resource lists two kinds of widget:

- **Controls** combine several calls into one tool, such as an arm's **Jog** and **Joints**.
- **API methods** each call one method and are named for it, such as **GetJointPositions**.

An arm, for example, lists **Stop**, **Jog**, **Joints**, and **ManualMode**, then under
**API methods**: **MoveToJointPositions**, **MoveToPosition**, **GetJointPositions**,
**GetEndPosition**, **IsMoving**, **SetManualMode**, **GetManualMode**, **GetProperties**, and
**DoCommand**.

- A resource that has a **Stop** widget, such as an arm, base, gantry, gripper, motor, or servo,
  keeps its **Stop** button pinned at the top of every other panel you open for it, so you can
  stop it while another widget moves it.
- The motion service lists a **Move** widget, which moves a component to a pose in a
  destination frame (`world` by default) using the motion service. The **CONTROL** tab omits
  the motion service, so this widget is specific to the scene.
- Every resource that supports `DoCommand` also lists a **DoCommand** widget: a JSON editor
  for sending a raw command and reading the response. Generic components and services, whose
  only API is `DoCommand`, list that one widget.

Resources with nothing to drive do not appear at all: the data manager, the sensors service,
the shell service, and internal resources are left out of the list.

## Read an arm's joint positions

To watch an arm's joint angles beside the 3D view, expand the arm in **Settings** > **Widgets**
and toggle on **GetJointPositions**. The panel lists each joint by index with its
current position and updates on its own as the arm moves:

| Joint | Position (degrees) |
| ----- | ------------------ |
| 0     | -4.68              |
| 1     | -69.52             |
| 2     | 36.77              |
| ...   | ...                |

A button in the panel switches the readout between degrees and radians, and a second button
copies the current values to the clipboard.

## Frame POV

The Details panel's **POV** tab renders the scene from the selected entity's frame, so you
can check what a camera's view covers, or what an end effector approaches, from its
configured pose. Select one entity in the **World** panel or the viewport, then open the
**POV** tab in the Details panel. The tab appears for any entity with a pose; with several
entities selected, it asks you to select a single object.

The view looks along the frame's `+z` axis, the direction a Viam camera frame faces. For a
camera that reports intrinsics, the view is rendered the way that camera captures, with its
resolution, field of view, and principal point, and the caption under it reads
**`<width>`×`<height>`, FOV `<n>`° from camera intrinsics**. For any other frame, the view is a
4-by-3 box with an approximate 60° field of view, and the caption reads **Approximate view, 60° FOV**.

Under **Render**, choose **Color** to see the scene as a camera would, or **Depth** to see it
as a depth camera at that frame would: distance along the optical axis in gray, white at the
camera fading to black at **Max depth (m)**, 3 meters by default.

To check a camera's frame and intrinsics against what the camera actually sees, select the
camera and turn on **Overlay live image**. The camera's live image is drawn over the render in
the same box, and **Live image opacity** sets how much of the render shows through. If the two
don't line up, the camera's frame or its reported intrinsics are off.

The view shows only while the tab is open. There is no separate floating POV panel, so to
watch a frame's view while you work, keep that entity selected with the **POV** tab open.
