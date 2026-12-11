---
linkTitle: "Verify obstacles"
title: "Verify obstacles"
weight: 25
layout: "docs"
type: "docs"
description: "Visualize and adjust obstacle geometry so the motion planner routes around physical objects."
capabilities: ["motion-planning", "scene-3d"]
diataxis: how-to
aliases:
  - /motion-planning/3d-scene/set-up-obstacle-avoidance/
---

The motion planner avoids only the obstacles you define as geometries: boxes, spheres, capsules, or cylinders positioned in the frame system. The **3D SCENE** tab draws each geometry at its configured position and size, so you can see whether a box specified as `{x: 800, y: 1200, z: 20}` actually covers the table before you run a plan.

## Prerequisites

- A machine with an arm or gantry configured.
- At least a basic frame system configured (arm frame and world frame).
- Physical objects in the workspace that the arm needs to avoid.

## Visualize existing obstacles

### 1. Open the 3D SCENE tab

Navigate to your machine in the [Viam app](https://app.viam.com) and click the **3D SCENE** tab.

### 2. Identify obstacles in the scene

Obstacle geometries appear as translucent shapes in the viewport and as child rows under their parent frame in the **World** panel.
Each geometry is positioned according to its frame configuration: its location is defined by a translation and orientation relative to a parent frame.

Obstacles do not get their own list. To toggle an obstacle's visibility, click the eye icon on its row in the World panel, or select the row and press `H`.

Click an obstacle in the scene or in the World panel to see its details:

- **geometry**: `None`, `Box`, `Sphere`, `Capsule`, or `Cylinder`.
- **dimensions**: `x` / `y` / `z` (mm) for Box; `r` (mm) for Sphere; `r` and `l` (mm) for Capsule and Cylinder.
- **local position** (mm): the geometry's center relative to its parent frame.
- **parent frame**: which frame the geometry is attached to.

The **Cylinder** tab is available only when the part runs `viam-server` v1.18 or later. On an older part it is disabled, and its tooltip says `Cylinders need viam-server v1.18 or newer.`

### 3. Compare geometry to physical objects

Orbit the scene to view obstacles from different angles.
Check that:

- Each geometry fully covers the physical object it represents. A box that is too narrow leaves a gap the arm could pass through.
- Geometries are not larger than necessary. Oversized obstacles restrict the planner's solution space and can make valid targets unreachable.
- The geometry center is at the physical object's center. A table surface geometry should be centered at the table surface height, not at the floor.

## Add or adjust obstacles

Static obstacles are configured through the Viam app. See
[Configure workspace obstacles](/motion-planning/obstacles/configure-workspace-obstacles/)
for the three config patterns and worked examples. The
[geometry types table](/motion-planning/obstacles/overview/#geometry-types) on the
obstacles landing page gives recommendations for which type to use for
which physical object.

After changing obstacle configuration, return to the **3D SCENE** tab to
verify the changes. The scene reflects the current saved configuration.

## Verify coverage

After defining obstacles, run through this checklist in the **3D SCENE** tab:

1. **Orbit to each workspace boundary.** If the arm can reach past the geometry into the physical object, the geometry is too small.
2. **Check the floor and ceiling.** If the arm can reach the floor, add a floor plane. Do the same for ceiling-mounted setups.
3. **Close narrow gaps.** If the gap between two geometries is narrower than the arm, the arm cannot fit there anyway; extend one or both geometries to close the gap.
4. **Move the arm to known-good targets.** If a target that should be reachable is blocked, the geometry is oversized or mispositioned.

## Dynamic obstacles

Of the obstacles the planner uses, the scene draws only those in saved
configuration; obstacles passed in a `Move` call's `WorldState` are not drawn. Static obstacles in
configuration cover fixed workspace objects. For objects that move, pass
geometry at runtime through the `WorldState` parameter of the `Move`
request. See
[Static vs dynamic obstacles](/motion-planning/obstacles/overview/#static-vs-dynamic-obstacles)
for the distinction and
[Plan collision-free paths](/motion-planning/obstacles/avoid-obstacles/)
for code examples.

To verify a dynamic obstacle's position visually, add the same geometry to the
[built-in world state store](/reference/services/world-state-store/), which the
scene draws but the planner ignores. You can also log its pose from your code.
