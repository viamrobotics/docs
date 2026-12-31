---
linkTitle: "Controls and settings"
title: "3D scene controls and settings"
weight: 90
layout: "docs"
type: "docs"
description: "Navigation, keyboard shortcuts, Details panel fields and their configuration, scene export, and the files you can import into the 3D scene."
capabilities: ["scene-3d"]
diataxis: reference
---

Look up 3D scene controls and settings here. For what the scene shows and what each mode is for, see [3D scene](/visualization/3d-scene/).

## Navigation

| Action                                              | Mouse                                 |
| --------------------------------------------------- | ------------------------------------- |
| Orbit (rotate the view around a point)              | Left-click drag                       |
| Pan (slide the view without rotating)               | Right-click drag                      |
| Zoom                                                | Scroll wheel                          |
| Select an entity                                    | Left-click                            |
| Select an entity and its children in the World tree | `Alt`+click (`Option`+click on macOS) |
| Deselect                                            | Click empty space                     |

On a trackpad, a two-finger swipe zooms, and pan needs a right-click held while dragging.

## Keyboard shortcuts

The scene has keyboard shortcuts for moving the camera, focusing on, hiding, and isolating entities, switching transform tools, and undoing, redoing, and saving Build mode edits. For the full, current list, open **Settings** > **Keybindings** in the scene.

To select every row shown in the **World** panel, press `Ctrl`+`A` (`⌘`+`A` on macOS). If you've typed a filter in the panel, only the matching rows are selected.

`Delete` or `Backspace` deletes the selection. Deleting drawn objects and imported files can't be undone, so the scene asks you to confirm first. In Build mode, deleted frames and obstacles are removed from the staged configuration, and **Undo** restores them.

Keyboard navigation pauses while you type in a field or hold `⌘` (or `Ctrl`).

## Details panel fields

The Details panel shows the selected entity's pose and geometry on its **Details** tab, and how it draws on its **Appearance** tab. A **POV** tab shows the scene from the entity's frame (see [Frame POV](/visualization/3d-scene/3d-scene-widgets/#frame-pov)), and a **Test** tab, shown for resources that have widgets, holds the same widgets as **Settings** > **Widgets**. Fields that correspond to frame configuration are editable in [Build mode](/visualization/3d-scene/build-mode/) for configurable frames, and read-only otherwise. In [Move mode](/visualization/3d-scene/move-mode/), the panel becomes the move controls instead.

| Field                                                       | Meaning                                                                              | Frame configuration                                                                      |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| **world position** (mm)                                     | The entity's position in the world frame                                             | None. Computed from the local pose and the parent chain                                  |
| **world orientation**                                       | The entity's orientation in the world frame, as an orientation vector                | None. Computed                                                                           |
| **parent frame**                                            | The frame this entity is attached to                                                 | `frame.parent`                                                                           |
| **local position** (mm)                                     | Position relative to the parent frame                                                | `frame.translation`                                                                      |
| **local orientation**                                       | Orientation relative to the parent frame, entered as **OV (deg)** or **Euler (deg)** | `frame.orientation`, stored as an orientation vector in degrees whichever form you enter |
| **geometry**                                                | The collision geometry: `None`, `Box`, `Sphere`, `Capsule`, or `Cylinder`            | `frame.geometry.type`                                                                    |
| **dimensions** (mm)                                         | `x`, `y`, `z` for a box; `r` for a sphere; `r` and `l` for a capsule or cylinder     | `frame.geometry` `x`, `y`, `z`, `r`, `l`                                                 |
| **Appearance** tab: color, opacity, visibility, axes helper | How the entity draws in the scene                                                    | In Build mode, the component's `visualizer` field. Not saved in other modes              |

The panel header can copy the entity's pose and geometry as JSON. To center the camera on the selected entity, use the scene's focus control or its keyboard shortcut.

## Settings

**Settings** controls how the scene fetches and draws data, such as refresh rates, point cloud display, and which vision services render. Its **Widgets** tab opens [widgets](/visualization/3d-scene/3d-scene-widgets/#open-a-control-widget) for the machine's resources. Pages that rely on a particular setting name it where it matters. Toggle the rest to see what they do.

Each data stream has its own refresh rate: **Pose refresh rate** on the **Frames** tab, and **Refresh rate** on the **Pointclouds** and **Vision** tabs. A stream's folder in the **World** panel also has a settings button that opens the same controls.

## Camera coverage

The scene draws each camera's view frustum as a wireframe pinned to the camera's frame, so
you can see what a camera reaches without opening its feed: whether a bin is in view at the
current arm pose, or whether two cameras leave a blind spot between them. The frustum's shape
comes from the intrinsics the camera reports through `GetProperties`; nothing is rendered or
ray-traced from the camera's point of view. A camera that reports no intrinsics, or that has
no frame, draws no frustum.

Coverage is on by default. To change it, open **Settings** > **Sensors**:

- **Camera coverage** turns every frustum on or off.
- **Range (m)** sets how far out each frustum is drawn, 2 m by default. Cameras report no
  depth range, so this is a display choice, not a sensing limit.
- Under **Cameras**, a switch per camera on the machine shows or hides that camera's frustum.
  A camera whose frustum can't be drawn says why: **No intrinsics reported** or **Couldn't
  read camera properties**.

To show or hide one camera's frustum from the scene instead, select the camera's frame and
use the **show coverage** switch on the Details panel's **Appearance** tab.

## Export the scene for simulation

To load the scene into a simulator such as Gazebo, Isaac Sim, or MuJoCo, open the **File** menu
in the scene toolbar and click **Export** next to **URDF + MJCF**. The browser downloads
<file>scene-urdf-mjcf.zip</file>, with the scene as URDF and as MJCF, arms articulated from
their kinematics with joints at their current positions, except arms with Denavit-Hartenberg
kinematics, whose links the export welds in place. Point clouds, lines, arrows, and
hidden objects are left out. For the archive's contents and what the export approximates,
see [Export a scene for simulation](/visualization/viam-visualization/#export-a-scene-for-simulation).

## Import files

To add files to the scene, drag a file or a folder of files onto the viewport, or open the **File** menu in the scene toolbar and click **Open file…** or **Open folder…**:

| File type                        | Loads as                                                                                                                                                                                                                                                                                                                                        |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `.pcd`                           | A point cloud                                                                                                                                                                                                                                                                                                                                   |
| `.ply`                           | A triangle mesh. Coordinates are read as meters, so a model exported in millimeters comes in 1000 times too large. A `.ply` file that holds only points draws as triangles, not points, so convert point clouds to `.pcd` first.                                                                                                                |
| `.stl`                           | A triangle mesh. Coordinates are read as meters, so a model exported in millimeters comes in 1000 times too large.                                                                                                                                                                                                                              |
| `.glb`, `.gltf`                  | A glTF model, with its materials and textures. A `.gltf` that keeps its buffers in a separate `.bin` file doesn't load in the 3D SCENE tab, so use a `.glb` or a `.gltf` with embedded buffers.                                                                                                                                                 |
| `.urdf`, or a folder holding one | A robot's visual geometry, with every joint at zero, for display only. Drop the robot description's whole folder so its meshes load. Only `.stl` and `.dae` meshes are supported.                                                                                                                                                               |
| `.hdr`, `.exr`                   | An environment map, which replaces the scene's default studio lighting until you reload the page. It isn't added to the **World** panel. To show it behind the scene, project it onto the ground, or change its intensity or rotation, use the **Environment** section of **Settings** > **Scene**, where **Reset** returns to the default map. |
| `.json`, `.pb`, `.pb.gz`         | A scene snapshot. The file name must start with `visualization_snapshot`, or the scene rejects it as an unsupported file type. A snapshot can also set the camera's starting view. See [Viam Visualization](/visualization/viam-visualization/#save-and-load-scene-snapshots).                                                                  |

A dropped folder without a `.urdf` loads each supported file in it on its own and skips the rest.

Imported files are placed relative to the world frame.

To remove an imported file, select it and use **Remove from scene** in the Details panel header, or press `Delete` or `Backspace`.
