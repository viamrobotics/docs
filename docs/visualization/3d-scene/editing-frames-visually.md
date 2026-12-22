---
linkTitle: "Editing frames visually"
title: "Editing frames visually"
weight: 50
layout: "docs"
type: "docs"
description: "Add, edit, and attach geometry to frames directly in the 3D scene."
capabilities: ["scene-3d"]
diataxis: how-to
aliases:
  - /motion-planning/3d-scene/edit-frames/
  - /visualization/3d-scene-tools/editing-frames-visually/
---

In the **3D SCENE** tab's Build mode, you can give components frames, move and re-parent them, attach geometry, and add obstacles without writing JSON. Edits render as you make them, so you can place a frame by eye and read off the values. For what changes in Build mode and what it doesn't cover, see [Build mode](/visualization/3d-scene/build-mode/).

To start, open the **3D SCENE** tab and switch to **Build** mode. Your edits stay unsaved, and can be undone, until you [save them](#save-your-changes).

## Add a frame to a component

Components without a frame are listed under **Frameless components** in the **World** panel. Select one or more and click **Add frame**. A new frame starts at the world origin, with no geometry.

## Add an obstacle

To add an obstacle for motion planning to avoid, click **+** in the **World** panel, choose **Obstacle**, and pick a type:

- **Simple**: a single shape.
- **Bounds**: walls enclosing a box-shaped space. You set the interior size and wall thickness, and which walls it has.
- **Complex**: a group of shapes.

The scene adds a `generic` component with the built-in `obstacle` model (`rdk:builtin:obstacle`). Its shapes are stored in the component's `geometries` attribute, positioned relative to the component's frame. Edit them in the Details panel or with the transform tools. To copy an obstacle, or some of a Complex obstacle's shapes, select it and click **Duplicate**.

The `obstacle` model requires `viam-server` v1.12.0 or later. To configure obstacles in JSON instead, see [Configure workspace obstacles](/motion-planning/obstacles/configure-workspace-obstacles/).

## Edit a frame's position, parent, and geometry

Select the frame in the **World** panel or the viewport. Then edit its local position, local orientation, parent frame, and geometry in the Details panel, or move it with the transform tools. Children move with their parent. For what each field maps to in the frame configuration, see [Details panel fields](/visualization/3d-scene/controls-and-settings/#details-panel-fields).

Euler angles are rotations about the `X`, `Y`, and `Z` axes (roll, pitch, and yaw), applied in `ZYX` order. Whichever form you enter, the frame stores an orientation vector. Cylinder geometry requires `viam-server` v1.18 or later.

To edit several frames at once, Shift+click them in the viewport. A value you type applies to all of them, and fields you don't edit keep each frame's own value.

## Delete a frame or obstacle

Select it and click **Delete frame** or **Delete obstacle** in the Details panel. Deleting a frame keeps the component in your configuration, without a frame. In a Complex obstacle, **Delete shape** removes the selected shapes; an obstacle keeps at least one.

## Save your changes

Save from the machine's header, or press `⌘/Ctrl+S`, without leaving the tab. If you navigate away first, your edits are lost.

## Edit frames with AI

To describe a frame change in words instead of entering values, use the **LLM Scene Builder**. See [Build mode](/visualization/3d-scene/build-mode/#edit-frames-with-ai).

## When to edit JSON instead

Bulk changes, orientations you want to keep in a form other than an orientation vector, and a few other cases are easier in the JSON. See [What Build mode doesn't cover](/visualization/3d-scene/build-mode/#what-build-mode-doesnt-cover).
