---
linkTitle: "Troubleshoot the 3D scene"
title: "Troubleshoot the 3D scene"
weight: 80
layout: "docs"
type: "docs"
description: "Trace a wrong or missing element in the 3D scene to its source: the machine configuration, a depth camera, a world state store service, or the connection."
capabilities: ["scene-3d", "logging"]
diataxis: how-to
---

Each kind of element in the 3D scene has its own source. Frames and attached geometry come
from the machine's saved configuration. Point clouds come from depth cameras, which the
scene polls while the machine is online. Custom visuals come from a world state store
service. When something looks wrong, find its source first; the fix lives there, and
edits to the wrong source waste time.

## Read the scene's own signals first

Three signals tell you what the scene is receiving before you change anything:

- **Online state.** An offline machine renders the saved frame configuration only, with
  every component at its configured pose. Live poses, point clouds, and custom visuals
  need the machine online and connected.
- **Refresh rates** control how often the scene fetches each data stream. Set them in
  **Settings**: poses under **Frames**, point clouds under **Pointclouds**, and vision
  results under **Vision**. A stream set to off explains a layer that never updates.
- **Logs.** The scene logs the fetches that fail: frames, poses, point clouds, and world
  state store reads. A badge shows the error count; open the **Logs** panel to read them.

## A frame or geometry is in the wrong place

Frames and configured geometry come from the machine configuration, so a misplaced one
is a configuration problem. Select the entity in the **World** panel and compare its
**local position** and **parent frame** to your physical measurements. Then fix the
values in the configuration or, in build mode,
[edit the frame in the scene](/visualization/3d-scene/editing-frames-visually/).
For the full checklist of frame and obstacle checks, see
[Debug a motion plan](/motion-planning/debug-motion-plan/).

## A point cloud is missing

Work down the camera pipeline:

1. The camera's toggle is on under **Settings** > **Pointclouds** > **Enabled cameras**.
2. The camera supports point clouds. A camera that reports `supports_pcd=false` is
   auto-disabled in that list; check its module documentation.

A point cloud that renders in the wrong place, rather than missing, is a frame problem.
A point cloud renders at its camera's frame. If the camera has no frame, the cloud renders
relative to the world origin instead, and in monitor mode the **World** panel lists it in a
**Missing parent** folder. Configure the camera's frame to place it. For a camera that has a
frame, see
[Verify point cloud alignment](/visualization/perception/verify-point-cloud-alignment/).

## A custom visual is missing or stale

Custom visuals come from a
[world state store service](/reference/apis/services/world-state-store/). If the
**Logs** panel shows a **World state store** error, start with it:

<!-- prettier-ignore -->
| Error | What it means | What to check |
| ----- | ------------- | ------------- |
| could not load the current transforms | The scene's `ListUUIDs` call to the service failed or took longer than 10 seconds. The scene keeps any visuals it already drew and retries on its own, logging this once until a read succeeds. | The service is running and its `ListUUIDs` returns without an error. |
| _N_ of _M_ transforms failed | `ListUUIDs` succeeded, but fetching some of the listed transforms failed. The scene retries those. | The service's `GetTransform` for those UUIDs, and the module's logs. |
| this store does not stream changes, so the scene will not update live | The service doesn't implement `StreamTransformChanges`. The scene draws what the service holds when it loads, then stops following changes. | Implement `StreamTransformChanges`, or reload the **3D SCENE** tab to see the current state. |
| transform stream failed | The stream of changes ended with an error. The scene reopens it and reloads. | The module's logs. If the error repeats, something is ending the stream. |

With no error logged, check what the service holds: `ListUUIDs` should return the visual's
UUID. What to check next depends on where the service comes from.

If the scene reports **World state store: could not load the current transforms**, its
`ListUUIDs` call to the service failed or took longer than 10 seconds, so the scene has
nothing to draw from that service. The scene retries on its own, starting 2 seconds later
and backing off to one attempt every 30 seconds, and reports the error once until a read
succeeds. Check that the service is running and that its `ListUUIDs` returns without an
error.

If you use the [built-in world state store](/reference/services/world-state-store/):

1. Check the response of each `DoCommand` you send. A call that returns an error changed
   nothing, even the items in it that were valid.
2. A visual that disappeared after a restart or a configuration change was lost because the
   store keeps runtime changes in memory only. Send it again, or add it to the store's
   `transforms` attribute.
3. To change a visual, send an `update` with the UUID it was added under. Adding it again
   under a new UUID draws a second copy instead of moving the first.

If a module implements the service:

1. An empty `ListUUIDs` list means the module publishes nothing. Check the module's logs
   and its dependencies.
2. A visual that appears once and never moves means the module emits no change events for
   it. Check that the module's poll loop is still running.
3. Duplicate visuals that pile up mean the module generates a new UUID on each update
   instead of reusing the visual's UUID.
4. A visual that is stale with no error logged can mean the module dropped changes for a
   client that fell behind. Reload the **3D SCENE** tab: if the visual is right after the
   reload, the module's state is right and its stream is losing changes. Have the module
   end a slow client's stream instead of skipping changes; the scene reopens it and
   reloads.

For how a module should implement these methods, see
[Publish visuals from a module](/visualization/publish-visuals-from-a-module/).

## Obstacles from a motion plan don't appear

`WorldState` obstacles passed to a single `Move` call are planner input for that request,
and the live scene never draws them.
[Replay mode](/visualization/3d-scene/replay-mode/) draws the obstacles a saved plan
recorded. To see them in the live scene, publish the same geometry as a custom visual; see
[Visuals and collisions](/visualization/visuals-and-collisions/).

## What's next

- [Debug a motion plan](/motion-planning/debug-motion-plan/): the frame, obstacle, and
  reach checks for planning failures.
- [Built-in world state store](/reference/services/world-state-store/): configure the
  store and change its transforms with DoCommand.
- [Publish visuals from a module](/visualization/publish-visuals-from-a-module/): the
  service methods and poll loop behind custom visuals.
- [3D scene controls and settings](/visualization/3d-scene/controls-and-settings/):
  navigation, Details panel fields, and settings.
