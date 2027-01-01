---
linkTitle: "3D scene"
title: "Visualizing with the 3D scene"
weight: 5
layout: "docs"
type: "docs"
description: "The 3D scene's Monitor, Build, Move, and Replay modes, where to start for common tasks, and where each element in the scene comes from."
capabilities: ["scene-3d"]
diataxis: explanation
aliases:
  - /visualization/visualizing-with-the-3d-scene/
  - /visualization/3d-scene-tools/
  - /motion-planning/3d-scene/
  - /visualization/3d-scene/the-3d-scene-interface/
---

The **3D SCENE** tab renders your machine in an interactive 3D view: the frames of every
component, the geometry attached to them, point clouds from depth cameras, and any custom
visuals that a world state store service holds while the machine runs. It turns
configuration you would otherwise read as JSON numbers into a picture you can inspect, so
you can confirm a gripper sits where its frame configuration places it or watch a motion
plan against the obstacles around it. In Build and Move modes, the scene does more than show
your machine: you can edit its configuration and command it to move.

This page covers the scene's modes, where to start for common tasks, and how the scene gets
what it draws.

## Modes

The scene has four modes. The mode determines what you can do and which tools appear.

| Mode                                             | What it's for                                                                 |
| ------------------------------------------------ | ----------------------------------------------------------------------------- |
| [Monitor](/visualization/3d-scene/monitor-mode/) | Watch the machine's live state and read any frame's pose.                     |
| [Build](/visualization/3d-scene/build-mode/)     | Edit frames and geometry, then save them to the machine's configuration.      |
| [Move](/visualization/3d-scene/move-mode/)       | Plan a move to a target pose, preview it, and run it on the machine.          |
| [Replay](/visualization/3d-scene/replay-mode/)   | Step through saved motion plans, with the obstacles each was planned against. |

In every mode, the **World** panel lists every entity in the scene, and selecting one shows
its details. [3D scene widgets](/visualization/3d-scene/3d-scene-widgets/) let you drive
components and read their values without leaving the scene. For navigation, shortcuts, and
settings, see [3D scene controls and settings](/visualization/3d-scene/controls-and-settings/).

## Start from what you want to do

{{< course id="viam-101" eyebrow="Want to try the 3D scene without hardware?" >}}

- **Set up a machine**
  - Add frames, obstacles, and collision geometry without editing JSON: [Build mode](/visualization/3d-scene/build-mode/)
  - Enter measured offsets for a camera or other component: [Editing frames visually](/visualization/3d-scene/editing-frames-visually/)
  - Check that the scene matches your real machine: [Measuring between frames](/visualization/3d-scene/measuring-between-frames/)
- **Watch and operate a machine**
  - Find where an end effector is right now: [Monitor mode](/visualization/3d-scene/monitor-mode/#read-a-frames-pose)
  - Drive a component or watch its readings without leaving the scene: [3D scene widgets](/visualization/3d-scene/3d-scene-widgets/)
- **Move an arm and debug motion**
  - Move an arm to a pose without writing code, and preview the move first: [Move mode](/visualization/3d-scene/move-mode/)
  - Replay a saved plan and see the obstacles it was planned against: [Replay mode](/visualization/3d-scene/replay-mode/)
  - Find out why a plan failed or took a surprising route: [Inspect IK](/visualization/3d-scene/replay-mode/#debug-a-plan-with-inspect-ik)
  - Understand why the planner ignores something you can see: [Visuals and collisions](/visualization/visuals-and-collisions/)
- **Check cameras and perception**
  - Check that a depth camera's point cloud lines up with the world: [Verify point cloud alignment](/visualization/perception/verify-point-cloud-alignment/)
  - Tune a 3D segmenter against the live view: [Vision services in the 3D scene](/visualization/perception/vision-services/)
  - See what a camera or end effector sees from its mount: [Frame POV](/visualization/3d-scene/3d-scene-widgets/#frame-pov)
- **Draw your own visuals**
  - Put shapes in the scene from a script or another resource, with no module: [Built-in world state store](/reference/services/world-state-store/)
  - Draw your module's visuals in the scene: [Publish visuals from a module](/visualization/publish-visuals-from-a-module/)
  - Preview spatial data from a Go script without deploying: [Viam Visualization](/visualization/viam-visualization/)

Something look wrong? See [Troubleshoot the 3D scene](/visualization/troubleshoot-the-3d-scene/).

## What the scene simulates, and what it doesn't

The scene works with kinematics, not physics. It shows where things are and where a plan
would take them, and checks for collisions against the geometry you've modeled. It doesn't
model dynamics, timing, or anything in the workspace that isn't modeled.

To try motion without risking hardware:

- Preview a move in [Move mode](/visualization/3d-scene/move-mode/). The preview plays the
  planned motion before anything moves. Clicking **Move** runs the plan and moves the
  machine; see the caution on the Move mode page.
- Simulated and fake components report poses and accept commands without moving anything
  physical. With a fake arm, the whole scene works without hardware. See
  [Try it with a fake arm](/hardware/common-components/add-an-arm/#try-it-with-a-fake-arm).

## What the scene renders

The scene draws five kinds of element, each with its own appearance:

- **Component frames** render as sets of red, green, and blue coordinate axes (X, Y, and
  Z), one per component, positioned by each frame's translation and orientation.
- **Geometries** render as translucent shapes (a box, sphere, capsule, or cylinder) at the frame they
  are attached to.
- **Arm 3D models** show what each link looks like, if the arm provides models, and render
  together with the link's collision geometry. To draw only one of the two, change **Settings** >
  **Scene** > **Arm Models**.
- **Point clouds** from depth cameras render as colored point sets.
- **Custom visuals** render as whatever their transforms describe: markers, arrows, lines,
  meshes, or extra geometries, published while the machine runs.

## Where each element comes from

Every element of your machine's state in the scene traces back to one source. Select an
entity in the **World** panel to follow it back to the component or service that produced it.

| Element in the scene | Comes from                                                                    |
| -------------------- | ----------------------------------------------------------------------------- |
| Component frame      | The frame system, from each component's frame configuration                   |
| Attached geometry    | A component's `frame.geometry` in configuration                               |
| Arm 3D model         | The arm, through [`Get3DModels`](/reference/apis/components/arm/#get3dmodels) |
| Point cloud          | A depth camera, streamed live when the machine is online                      |
| Custom visual        | A world state store service: the built-in store, or one a module implements   |

Frames and geometry appear because they are part of the machine's configuration, which the
scene reads whenever you open the tab. Arm 3D models load from the arm, and point clouds
stream from depth cameras, while the machine is online. Custom visuals appear only while a
world state store service holds them.

The scene also draws things that aren't your machine's reported state: a Move mode preview,
a replayed plan and its obstacles, and Build mode edits you haven't saved yet.

## Built-in content versus custom visuals

The distinction between the sources matters because it tells you _where to make a change_:

- **Built-in content** is the frame system and configured geometry. The scene shows it with
  no code. To change a frame's position or a geometry's shape, edit the component's
  configuration.
- **Custom visuals** are everything computed or sensed at runtime: a detection, a planned
  path, a sensor's obstacle readings. The scene shows them only while a world state store
  service holds them. To change a custom visual, change whatever produces it: the code that
  sends commands to the [built-in store](/reference/services/world-state-store/), or the
  module that implements the service.

If an element looks wrong, this split tells you where to look: a misplaced frame or geometry
is a configuration problem, while a missing or stale custom visual is a problem with whatever
produces it.

## How the scene stays current

Built-in content reflects your configuration and, when the machine is online, each
component's live pose. Custom visuals stay current a different way: they live in a
[world state store service](/reference/apis/services/world-state-store/), and the scene
subscribes to that service's stream of transform changes. As transforms are added, updated,
and removed, the scene applies each change to the one affected visual instead of redrawing
everything, so a busy scene keeps up as the underlying data changes.

To publish your own custom visuals, either send them to the
[built-in world state store](/reference/services/world-state-store/) from a script or another
resource, or implement the service yourself; see
[Publish visuals from a module](/visualization/publish-visuals-from-a-module/).
