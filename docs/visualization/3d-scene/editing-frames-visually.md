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

1. Open the **3D SCENE** tab and switch to Build mode.
2. In the **World** panel, open the **Frameless components** folder and select the component.
   To add frames to several components at once, select all of them.
   The Details panel says the component has no frame, so it isn't in the scene.
3. Click **Add frame**, or **Add `<n>` frames** if you selected several.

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

To copy an obstacle, select it and click **Duplicate** in the Details panel, or press Shift+D.
The copy is named `<name>-copy` (or `<name>-copy-2`, and so on, if that name is taken) and is selected once it appears.
For a Complex obstacle, select one or more of its shapes instead to duplicate just those shapes within the same obstacle.

## Edit a frame's position and orientation

1. Select the component in the **World** panel on the upper-left, or by clicking it in the 3D viewport.
2. The Details panel (upper-right) shows the entity's current values. In build mode, the **local position** and **local orientation** fields of any configurable frame are editable inputs.
3. Edit the position values (`x`, `y`, `z` in mm) to set the translation relative to the parent frame.
4. Edit the orientation values. The **Euler (deg)** tab, which the panel opens on until you pick the other tab, takes rotations in degrees about the `X`, `Y`, and `Z` axes (roll, pitch, and yaw), applied in `ZYX` order. The **OV (deg)** tab takes an orientation vector (`X`, `Y`, `Z` unit-vector components and `Th` in degrees). The scene remembers the tab you last picked. Either way, the frame JSON stores an orientation vector.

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
2. In the Details panel, find the **geometry** row, which has a tab per type: `None`, `Box`, `Sphere`, `Capsule`, `Cylinder`.
   The **Cylinder** tab is available only when the part runs `viam-server` v1.18 or later.
3. Select a geometry type.
4. **Dimensions** fields appear below:
   - **Box**: `x`, `y`, `z` in mm.
   - **Sphere**: `r` (radius) in mm.
   - **Capsule**: `r` (radius) and `l` (length) in mm.
   - **Cylinder**: `r` (radius) and `l` (length) in mm.
5. Enter the dimensions. The geometry renders in the scene as you type.

To remove a geometry, click **None**.

## Edit several frames at once

1. Select a frame, then Shift+click other objects in the 3D viewport to add them to the selection. Shift+click a selected object to remove it from the selection.
2. The Details panel's title shows how many objects are selected. Each field shows the value the selected objects share, or a dash where their values differ.
3. Type a value into a field to set it on every selected frame. Fields you don't edit keep each frame's own value.

The transform tools move, rotate, and scale every selected object together.
With local axes, they pivot on the first object you selected; with world axes, on the center of the selection.

For a Complex obstacle, select several of its shapes to edit their offset and geometry together.

## Delete a frame or obstacle

Select it in build mode, then in the Details panel:

- **Delete frame** removes the component's frame. The component stays in your configuration, without a frame.
- **Delete obstacle** removes the whole obstacle component.
- **Delete shape** removes the selected shapes from a Complex obstacle. An obstacle must keep at least one shape.

With several items selected, the buttons read, for example, **Delete 3 frames**.
Deletions are unsaved edits like any other: [save your changes](#save-your-changes) to apply them.

## Save your changes

Edits are held locally until you save. The **Save** button in the machine's header shows unsaved changes and works from the 3D scene, so you do not have to leave the tab; `⌘/Ctrl+S` saves as well. If you navigate away first, the edits are lost.

## Edit frames with AI

To describe a frame change in words instead of entering values, use the **LLM Scene Builder**. See [Build mode](/visualization/3d-scene/build-mode/#edit-frames-with-ai).

## When to edit JSON instead

Visual editing covers most cases, but bulk changes, such as renaming many frames or
regenerating a layout, are easier in a text editor.
