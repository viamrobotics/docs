---
linkTitle: "Overview"
title: "Obstacles"
weight: 1
layout: "docs"
type: "docs"
description: "Define collision geometry so the motion planner computes safe, collision-free paths."
capabilities: ["motion-planning", "scene-3d"]
diataxis: explanation
aliases:
  - /work-cell-layout/define-obstacles/
  - /build/work-cell-layout/define-obstacles/
  - /operate/mobility/define-obstacles/
  - /operate/mobility/define-dynamic-obstacles/
  - /operate/mobility/define-geometry/
  - /operate/mobility/move-arm/configure-additional/
  - /services/frame-system/nested-frame-config/
  - /mobility/frame-system/nested-frame-config/
  - /reference/services/frame-system/nested-frame-config/
  - /operate/reference/services/frame-system/nested-frame-config/
---

A robot arm that knows nothing about its surroundings plans the shortest path
to its target, even if that path goes through a table, a wall, or another
piece of equipment. The motion planner has no way to know that certain regions
of space are occupied unless you tell it.

By defining obstacles (tables, walls, posts, equipment, and other fixtures in
your workspace) you give the motion planner the information it needs to plan
collision-free paths. The planner routes the arm around obstacles, and if no
collision-free path exists, it returns an error rather than commanding a
dangerous motion.

## Concepts

Five ideas make up Viam's obstacle model: the geometry types you have
available, the sizing rule (Viam does not add clearance for you), the
split between static and dynamic obstacles, the `WorldState` container
that carries dynamic ones, and the passive-object pattern for things
that move with a component but have no API. The same primitives also
serve as keep-out zones; the planner treats them identically.

### Geometry types

Viam supports six geometry types for defining obstacles. The four primitives
are the most commonly used:

| Type         | JSON `type`  | Config fields                          | Best for                                                                                                                                         |
| ------------ | ------------ | -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Box**      | `"box"`      | `x`, `y`, `z` (dimensions in mm)       | Tables, shelves, walls, rectangular equipment. Match surface dimensions; include thickness if the arm could approach from below.                 |
| **Sphere**   | `"sphere"`   | `r` (radius in mm)                     | Balls, round obstacles, keep-out zones. Use the bounding radius.                                                                                 |
| **Capsule**  | `"capsule"`  | `r` (radius in mm), `l` (length in mm) | Posts, columns, pipes. Set the radius to match the column width and length to the height.                                                        |
| **Cylinder** | `"cylinder"` | `r` (radius in mm), `l` (height in mm) | Cylindrical obstacles like cans, drums, and flat discs. Unlike capsule, a cylinder can be arbitrarily flat (no minimum height-to-radius ratio).  |
| **Point**    | `"point"`    | (none, position only)                  | Single points in space.                                                                                                                          |
| **Mesh**     | `"mesh"`     | `mesh_data`, `mesh_content_type`       | Complex shapes from STL/PLY files when no primitive fits. More expensive to collision-check; use a primitive bounding shape if accuracy permits. |

Cylinders need `viam-server` v1.18.0 or later.
Earlier versions can't send a cylinder over the API, so a cylinder in a frame or obstacle breaks `GetGeometries`, config delivery from the cloud, and the configs of modules on the machine.
If a module built with RDK v1.18.0 or later reports a cylinder to an older `viam-server`, the server leaves the geometry out of planning.
If the cylinder is in an arm's, gantry's, or gripper's kinematic model, the server leaves the whole component out of the frame system.
A module built with an earlier RDK fails to read kinematics that contain a cylinder.

For irregular objects, use a Box that fully encloses the object (over-approximation is safer than under-approximation, even though it shrinks the planner's solution space).

Each geometry has a center point (pose) relative to a reference frame, typically the world frame. Geometry configs also support `translation` and `orientation` offsets to shift the shape relative to the frame origin. Capsule length must be at least twice the radius; a capsule whose length equals exactly twice the radius becomes a sphere.

### Sizing obstacles safely

The motion planner does not add clearance around obstacle geometries by
default. The built-in collision buffer is effectively zero (1e-8 mm,
present only to prevent numerical edge cases). To keep the robot clear
of physical obstacles, size your obstacle geometries to fully enclose
the real object plus any desired safety margin: 20 to 50 mm is a
reasonable starting point for most arms. Approximate shapes that fully
enclose the real object are safer and work better with the planner than
ones that try to model every surface detail.

You can override the buffer on a per-call basis by passing
`collision_buffer_mm` in the `extra` map on a Move request. This adds
the specified clearance in millimeters to every collision check for
that call.

### Static vs dynamic obstacles

**Static obstacles** are permanent fixtures in your workspace: the table the
arm is bolted to, walls, bins, work-cell envelopes, fixed equipment. You
configure them once through the Viam app and the planner includes them on
every plan. See [Configure workspace obstacles](/motion-planning/obstacles/configure-workspace-obstacles/)
for the recommended patterns.

**Dynamic obstacles** are objects your code defines at runtime and passes to
the motion service through `WorldState`. They can change between calls.
Examples include a box that was just placed on the table, a temporary
keep-out zone, or objects detected by a vision system. Both static and
dynamic obstacles use the same geometry primitives. See [Plan collision-free
paths](/motion-planning/obstacles/avoid-obstacles/) for the runtime pattern.

### Passive objects attached to a component

Some objects are always attached to a component but have no API of their own:
a camera mount bolted to an arm, a tool-changer plate, a cable bundle. The
motion planner should treat them as collision volume, but Viam has no
component to talk to.

Viam models this pattern with a passive component (typically a `generic`/`fake`)
whose frame is parented to the moving component. The geometry rides the parent
on every motion plan. The passive component never runs; it exists only to hold
the collision shape. See [Attach geometry to a moving component](/motion-planning/obstacles/configure-workspace-obstacles/#attach-geometry-to-a-moving-component)
for the configuration walkthrough.

### WorldState

WorldState is the container that holds obstacle and transform information passed
to the motion service at call time. It contains:

- **obstacles**: a list of `GeometriesInFrame`, where each entry specifies a
  reference frame and one or more geometries in that frame
- **transforms**: supplemental frame transforms that augment the frame system
  for this call only

You construct a WorldState in your code and pass it to the `Move` call.

Every geometry label in a WorldState's obstacles must be unique, across all
frames. A duplicate label fails the call with `cannot specify multiple
geometries with the same name: <label>`. A geometry with no label gets a
generated one, `unnamedWorldStateGeometry_<n>`.

An obstacle is placed in world coordinates once, when planning starts, even if
you express it in a moving frame such as the gripper's. It stays where it was
for the whole plan. To model something that moves with a component, such as an
object in a gripper, add it as a transform parented to that component instead.
See [Attach and detach geometries at runtime](/motion-planning/obstacles/attach-detach-geometries/).

Transforms merge into the frame system by addition only. The motion
service builds a fresh frame system for each call, appends the configured
parts, then appends each transform from `WorldState.transforms`. A
transform with a name that already exists in the configured frame system
causes the call to fail with `frame with name "<name>" already in frame
system`. Use transforms to introduce new frames (a detected object, a
picked-up workpiece), not to rewrite the pose of an existing component.

{{< expand "Coming from ROS" >}}

Viam keeps no persistent world representation between motion-planning
calls. There is no Octomap voxel grid, no costmap layer, no Planning
Scene held between calls.

Every `Move` starts with the `WorldState` you pass in. Static obstacles
from component frame configs are always included; dynamic obstacles
from `WorldState.obstacles` are included only for that call. The
planner has no memory between calls, so a dynamic obstacle passed to
one `Move` is forgotten by the next unless you pass it again.

Practical consequences:

- **Stale obstacles decay automatically.** An obstacle you include in
  one `Move` and omit from the next simply disappears from the
  planner's world. There is no "clear costmap" step to run.
- **Your application is the source of truth for the world.** Whatever
  your code tracks about the environment (object positions, operator
  no-go zones, expired grasp targets) is what the planner sees. The
  motion service does not build its own picture over time.
- **For dynamic obstacle avoidance with arms,** check the world between
  calls and call `Move` again with an updated `WorldState`. `Move` does
  not re-evaluate obstacles during execution.

{{< /expand >}}

## Choose a place for an object's geometry

An object's geometry can go in four places. They differ in whether the
planner avoids the object, whether the
[3D scene](/visualization/3d-scene/) draws it, and how long it lasts:

<!-- prettier-ignore -->
| Where | Planner avoids it | 3D scene draws it | Lasts |
| ----- | ----------------- | ----------------- | ----- |
| [Frame geometry](/motion-planning/obstacles/configure-workspace-obstacles/) in the machine config | Yes, on every call | Yes | Until you change the config |
| [`WorldState`](#worldstate) passed to `Move` | For that call only | No, except in [Replay mode](/visualization/3d-scene/replay-mode/) | Until the call returns |
| The [built-in world state store](/reference/services/world-state-store/) | No | Yes | Until the store restarts, except transforms set in its config |
| A [world state store in a module](/visualization/publish-visuals-from-a-module/) | No | Yes | As long as the module keeps it |

- **A permanent fixture**, such as a table, wall, or bin: configure it as
  frame geometry. The planner and the scene both use it.
- **An object that changes between moves**, such as a detected part: pass
  it in the `WorldState` of each `Move` that must avoid it.
- **A shape you want to see but not plan around**, set from a script or
  another resource: add it to the built-in world state store.
- **Visuals your code computes**, such as detections or a plan's trajectory:
  publish them from a module that implements a world state store.

A world state store only draws: the planner never reads it. To see an
object and also plan around it, put it in both a store and the frame
system or `WorldState`. For how a `WorldState` differs from a world state
store, see
[WorldState](/visualization/reference/world-state/#worldstate-versus-the-world-state-store-service).

## How-tos

{{< cards >}}
{{% card link="/motion-planning/obstacles/configure-workspace-obstacles/" noimage="true" %}}
{{% card link="/motion-planning/obstacles/verify-obstacles/" noimage="true" %}}
{{% card link="/motion-planning/obstacles/avoid-obstacles/" noimage="true" %}}
{{% card link="/motion-planning/obstacles/attach-detach-geometries/" noimage="true" %}}
{{% card link="/motion-planning/obstacles/allow-frame-collisions/" noimage="true" %}}
{{< /cards >}}

## What's next

- [Move an arm to a target pose](/motion-planning/move-an-arm/move-to-pose/):
  use the motion service to move the arm while avoiding obstacles.
- [Configure motion constraints](/motion-planning/move-an-arm/constraints/):
  restrict how the arm moves between poses.
- [How motion planning works](/motion-planning/how-planning-works/):
  understand how the planner computes collision-free paths.
