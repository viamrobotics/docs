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

The **3D SCENE** tab can serve as a configuration editor: you can add, move, re-parent, and reshape frames without writing JSON.

Visual editing is most useful while you are still figuring out where things go. Edits render in the viewport as you type, so you can position a frame by eye and read off the values. The trade-off is that the visual editor edits only a subset of the frame JSON (parent, translation, orientation, and a single geometry), so it is less suited to bulk changes. Changes flow back to the machine configuration, and you save them from the 3D scene itself with **Save** or `⌘/Ctrl+S`.

## Prerequisites

- A machine with at least one component configured.
- Permission to edit the machine's configuration. Without it, the scene stays read-only.

## Switch to build mode

In **Monitor** mode, every field is read-only. Editing lives in **Build** mode: click **Build** (hammer icon) in the mode toggle at the top right.

In Build mode, an editing banner appears with **Undo** and **Redo** buttons for stepping back through your frame edits. The scene keeps following the machine's live state while you edit.

## Add a frame to a component

1. Open the **3D SCENE** tab and switch to build mode.
2. Click the **Add frames** button (axis-arrow icon) in the top-center toolbar. A floating panel opens listing components that do not yet have a frame.
3. Select a component from the dropdown.
4. Click **Add frame** (singular) inside the panel.

The component appears in the scene at the world frame origin with default values (zero translation, identity orientation, no geometry).
You can then reposition it using the Details panel.

## Add an obstacle

To add an obstacle that motion planning avoids without leaving the tab:

In the **World** panel header, click **Add object** (**+**), select **Obstacle**, choose a type, and name it:

- **Simple**: a single shape.
- **Bounds**: walls enclosing a box-shaped space. You set the interior size and wall thickness, and can turn individual walls, such as the floor or ceiling, on or off.
- **Complex**: a group of shapes.

The scene switches to build mode, adds a `generic` component with the built-in `obstacle` model (`rdk:builtin:obstacle`), and selects it.
The obstacle's shapes are stored in the component's `geometries` attribute, positioned relative to the component's frame.

Edit the shapes in the Details panel, then [save your changes](#save-your-changes).
The `obstacle` model requires `viam-server` v1.12.0 or later.
To configure obstacles in JSON instead, see [Configure workspace obstacles](/motion-planning/obstacles/configure-workspace-obstacles/).

### Preview obstacle edits on the machine

Until you save, the running machine plans around the obstacle's saved shape, not the edits you see in the scene.
To have the machine plan around your unsaved edits before you save, turn on **Preview on machine** in the **obstacle** section of the Details panel.
The preview doesn't change your saved configuration.
Turning the switch off, or leaving build mode, switches the machine back to the last saved shape.

**Preview on machine** is off by default.
It's available only while the scene is connected to the machine and the machine already reports the obstacle, so you can preview a new obstacle only after you save it once.

## Edit a frame's position and orientation

1. Select the component in the **World** panel on the upper-left, or by clicking it in the 3D viewport.
2. The Details panel (upper-right) shows the entity's current values. In build mode, the **local position** and **local orientation** fields of any configurable frame are editable inputs.
3. Edit the position values (`x`, `y`, `z` in mm) to set the translation relative to the parent frame.
4. Edit the orientation values. The **OV (deg)** tab takes an orientation vector (`x`, `y`, `z` unit-vector components and `th` in degrees); the **Euler** tab takes roll, pitch, and yaw. Either way, the frame JSON stores an orientation vector.

Changes appear immediately in the 3D viewport as you type.
The values you enter here correspond directly to the `translation` and `orientation` fields in the frame JSON configuration.

The **world position** and **world orientation** fields remain read-only; they are computed from the local pose plus the parent chain.

## Change a frame's parent

1. Select the component.
2. In the Details panel, click the **parent frame** dropdown.
3. Select the new parent frame from the list.

The component moves in the scene to reflect its new position relative to the new parent.
All children of this frame move with it.

## Add or change geometry

1. Select the component.
2. In the Details panel, find the **geometry** row, which has a tab per type: `None`, `Box`, `Sphere`, `Capsule`.
3. Select a geometry type.
4. **Dimensions** fields appear below:
   - **Box**: `x`, `y`, `z` in mm.
   - **Sphere**: `r` (radius) in mm.
   - **Capsule**: `r` (radius) and `l` (length) in mm.
5. Enter the dimensions. The geometry renders in the scene as you type.

To remove a geometry, click **None**.

## Save your changes

Edits are held locally until you save. The **Save** button in the machine's header shows unsaved changes and works from the 3D scene, so you do not have to leave the tab; `⌘/Ctrl+S` saves as well. If you navigate away first, the edits are lost.

To delete a frame, remove it from the component's configuration on the CONFIGURE tab (there is no **Delete frame** button in the embedded **3D SCENE** tab).

## Edit frames with AI

To describe a frame change in words instead of entering values, use the **LLM Scene Builder**. See [Build mode](/visualization/3d-scene/build-mode/#edit-frames-with-ai).

## When to edit JSON instead

Visual editing covers most cases, but bulk changes, such as renaming many frames or
regenerating a layout, are easier in a text editor.
