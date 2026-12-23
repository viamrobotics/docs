---
title: "Build a simulated scene"
linkTitle: "Build a scene"
weight: 50
type: "docs"
layout: "docs"
description: "Place hardware, objects, and cameras in a MuJoCo or Isaac Sim scene, make it match your real cell, and reload the scene after you change it."
capabilities: ["simulation", "motion-planning", "scene-3d"]
diataxis: how-to
date: "2026-11-24"
aliases:
  - "/set-up-a-machine/simulate/build-a-scene/"
---

These tasks change what's in a running simulation so it matches your own workcell: where the hardware stands, the obstacles the arm must avoid and the objects it handles, where the cameras look, and how the cell looks to them.

To add hardware components, such as an arm, a gripper, a base, or a camera, see [Add simulated hardware](/simulate/set-up-a-simulation/#add-simulated-hardware).
To copy the hardware of a machine you already have, see [Simulate a machine you already have](/simulate/simulate-an-existing-machine/), which also covers [matching its real cell](/simulate/simulate-an-existing-machine/#match-the-real-cell).
This page covers placing that hardware and building the rest of the cell around it.

## Prerequisites {#prerequisites}

- A running simulation with a world component.
  See [Set up a simulation](/simulate/set-up-a-simulation/) or [Simulate a machine you already have](/simulate/simulate-an-existing-machine/).
- The simulator module's repository, which lists every attribute and DoCommand these tasks use: [MuJoCo](https://github.com/viam-labs/viam-mujoco-sim) or [Isaac Sim](https://github.com/viam-modules/viam-isaac-sim).

Most tasks edit a component's JSON on the **CONFIGURE** tab.
To learn how the world component and the other simulated components fit together, see [How a simulated machine works](/simulate/#how-a-simulated-machine-works).

## Start from an example cell {#start-from-an-example-cell}

Instead of building a cell from an empty scene, you can start from a complete one and change it:

- The [MuJoCo module's examples](https://github.com/viam-labs/viam-mujoco-sim/tree/main/examples) include a cell for each kind of task, such as vision picking, conveyor picking, palletizing, and mobile manipulation, each with its config and a task script.
- The MuJoCo module also has a Claude Code plugin that [builds a cell from a description](https://github.com/viam-labs/viam-mujoco-sim#build-a-cell-with-an-agent).
- The Isaac Sim module includes a [pick-and-place fragment](https://github.com/viam-modules/viam-isaac-sim#pick-and-place-fragment).

## Place a component {#place-a-component}

Place each simulated component with its standard frame, the same way you'd place real hardware.
Translations are in millimeters, and the simulator spawns the component where the frame system puts it, so the motion planner agrees with the simulation.
Measure every position in the cell from one world origin, such as the arm's base.
In MuJoCo, if that origin isn't on the floor, lower the floor with the world's `floor_z` attribute.
For more about frames, see [the frame system](/motion-planning/frame-system/).

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Set the frame's `parent` to `world`, or to a simulated base for an arm that rides it:

```json
"frame": {
  "parent": "world",
  "translation": { "x": 0, "y": 300, "z": 0 }
}
```

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Set the frame's `parent` to `world`:

```json
"frame": {
  "parent": "world",
  "translation": { "x": 0, "y": 300, "z": 0 }
}
```

Isaac Sim uses a frame as the spawn pose only when its parent is `world`.
An arm or base whose frame has another parent spawns at its `position` attribute, or at the origin if it has none, so check where it appears.

{{% /tab %}}
{{< /tabs >}}

Save the config.
The component moves to the new place in a camera image and on the **3D SCENE** tab.
In Isaac Sim, a new place for a component that's already in the scene takes effect only after you [reload the scene](#reload-the-scene-after-you-edit-it).

## Obstacles and props {#obstacles-and-props}

A simulated cell holds two kinds of objects, and they reach different parts of Viam:

- **Obstacles** are the fixed things the arm must not hit, such as a table, a wall, a bin, or a fixture.
  An obstacle is modeled in Viam: it's in the machine's frame system, so it appears on the **3D SCENE** tab and the motion planner plans around it.
  It's also in the simulator, so it appears in camera images and other objects collide with it.
- **Props** are the objects the arm picks up or pushes around, such as blocks or parcels.
  A prop exists only in the simulator, as an attribute of the world.
  It isn't in the frame system: cameras see it and physics moves it, but the motion planner doesn't avoid it, and the **3D SCENE** tab shows it only if you [add a world state store](#show-props-on-the-3d-scene-tab).

<!-- prettier-ignore -->
| | Obstacle | Prop |
| --- | --- | --- |
| Camera images | Yes | Yes |
| **3D SCENE** tab | Yes | With a world state store |
| Motion planner avoids it | Yes | Only if you [pass it to each move](#plan-around-props) |
| Moves | Never | With physics, `reset`, and `set_prop_pose` |

If the arm must plan around something, make it an obstacle, not a fixed prop.

### Shapes each model takes {#shapes-each-model-takes}

Simple shapes are boxes, spheres, and capsules.
A complex shape, such as a bin, a bracket, or a part from CAD, is a mesh file.
Not every model takes a mesh:

<!-- prettier-ignore -->
| Model | Simple shapes | Mesh |
| --- | --- | --- |
| MuJoCo `obstacle` | Box, sphere, or capsule | STL, OBJ, or PLY file |
| Isaac Sim `obstacle` | Box, sphere, or capsule | No; the 0.0.8-rc1 prerelease adds STL, OBJ, or PLY files |
| `rdk:builtin:obstacle` | Box, sphere, capsule, or, with `viam-server` v1.18.0 or later, cylinder; one or more per obstacle | Binary STL or PLY, inlined in the config; see [geometry types](/motion-planning/obstacles/overview/#geometry-types) |
| MuJoCo world's `import_geometry` | Box, sphere, or capsule | No; it skips mesh geometries |
| MuJoCo prop | Cube, sphere, cylinder, or capsule | STL, OBJ, or PLY file |
| Isaac Sim prop | Cube | USD file |

A complex fixed obstacle takes one component in MuJoCo, and two entries in Isaac Sim: a fixed `usd` prop for the simulation and an `rdk:builtin:obstacle` for the planner.
See [Add obstacles](#add-obstacles).

## Add obstacles {#add-obstacles}

Add each table, wall, bin, and fixture the arm can reach so that it appears in both views of the cell, the camera images and the **3D SCENE** tab, in the same place.
Prefer boxes and capsules to detailed meshes: they load and plan faster.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Add a `viam-labs:mujoco-sim:obstacle` component.
Its shape is either the frame's `geometry`, in millimeters, or a `mesh` file, read in meters, and MuJoCo simulates the same shape that the frame system holds, so you configure it once:

```json
{
  "name": "fixture",
  "api": "rdk:component:generic",
  "model": "viam-labs:mujoco-sim:obstacle",
  "frame": {
    "parent": "world",
    "translation": { "x": 450, "y": 250, "z": 75 },
    "geometry": { "type": "box", "x": 200, "y": 300, "z": 150 }
  },
  "attributes": { "world": "sim-world", "color": [0.6, 0.5, 0.4] }
}
```

The frame's parent must be `world`.
A geometry is a `box`, `sphere`, or `capsule`; for a round post, use a capsule.

For another shape, such as a bin, give the frame no geometry and set the `mesh` attribute to an STL, OBJ, or PLY file instead.
This example uses the bin mesh that comes with the module:

```json
{
  "name": "bin",
  "api": "rdk:component:generic",
  "model": "viam-labs:mujoco-sim:obstacle",
  "frame": {
    "parent": "world",
    "translation": { "x": 320, "y": -220, "z": 0 }
  },
  "attributes": {
    "world": "sim-world",
    "mesh": "meshes/bin.stl",
    "color": [0.3, 0.5, 0.8]
  }
}
```

- **File:** an absolute path on the machine, a path inside the module's `assets` folder like this one, or an `https` URL.
  To package your own mesh with the machine's config, see [Simulate hardware the simulator doesn't include](/simulate/add-a-robot-model/).
- **Units and origin:** the module reads the file's vertices in meters.
  For a file in millimeters, add `"scale": 0.001`.
  The mesh's origin sits at the frame's origin; the bundled bin's origin is the center of its underside.
- **Shape the planner sees:** MuJoCo splits the mesh into convex pieces, and the motion planner avoids each piece, so the arm can still reach into the bin's open top.
  This needs `viam-server` v1.14.0 or later; earlier versions plan around only the first piece.
- **Load time:** splitting a detailed mesh can take seconds to minutes the first time, and the module caches the result.
  If it takes longer than `viam-server` allows a resource to configure, two minutes by default, the obstacle fails to configure.
  To allow longer, set [`VIAM_RESOURCE_CONFIGURATION_TIMEOUT`](/reference/viam-server/#environment-variables).
  Reduce a CAD mesh to a few thousand triangles before you use it.

If the machine already has obstacle components from another module, such as `rdk:builtin:obstacle`, list their names in the world's `import_geometry` attribute instead of adding them again.
MuJoCo adds each one's boxes, spheres, and capsules to the simulation, gray in camera images:

```json
"attributes": { "import_geometry": ["table", "back-wall"] }
```

Save the config.
The obstacle appears on the **3D SCENE** tab and in camera images.
See the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) for mesh obstacles, textures, and every `import_geometry` rule.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Add a `viam-labs:isaac-sim:obstacle` component.
It needs version 0.0.7 or later of the Isaac Sim module.
Its shape is the frame's `geometry`, in millimeters, and Isaac Sim adds the same shape to the scene as a fixed collider, so you configure it once:

```json
{
  "name": "fixture",
  "api": "rdk:component:generic",
  "model": "viam-labs:isaac-sim:obstacle",
  "frame": {
    "parent": "world",
    "translation": { "x": 450, "y": 250, "z": 75 },
    "geometry": { "type": "box", "x": 200, "y": 300, "z": 150 }
  },
  "attributes": { "world": "sim-world", "color": [0.6, 0.5, 0.4] }
}
```

The frame's parent must be `world`.
A geometry is a `box`, `sphere`, or `capsule`; for a round post, use a capsule.

Save the config.
The obstacle appears on the **3D SCENE** tab and in camera images without a [reload](#reload-the-scene-after-you-edit-it).
See the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim#obstacle-attributes) for friction and material attributes.

Version 0.0.8-rc1, a prerelease, adds a `mesh` attribute that takes an STL, OBJ, or PLY file in place of the frame's `geometry`.
To use it, set the module's version to `0.0.8-rc1`, and see [mesh obstacles](https://github.com/viam-modules/viam-isaac-sim#mesh-obstacles) in the module's repository.

In version 0.0.7, the Isaac Sim `obstacle` model takes one box, sphere, or capsule, not a mesh, and it doesn't import obstacle components from other modules, such as `rdk:builtin:obstacle`.
For any other obstacle, such as a bin or a component the machine already has, use two entries with the same shape in the same place:

- A **fixed prop** puts the shape in the simulator, so cameras see it and objects collide with it.
  A `usd` prop loads a detailed shape from a USD file.
- An **`rdk:builtin:obstacle` component** puts the shape in the frame system, so it appears on the **3D SCENE** tab and the motion planner avoids it.
  It needs `viam-server` v1.12.0 or later.
  Give it boxes, spheres, or capsules that cover the prop's shape.

For example, to pair a box:

1. Add the obstacle component, with its pose and size in millimeters, or keep the one the machine already has.
   A box's frame is at its center:

   ```json
   {
     "name": "fixture",
     "api": "rdk:component:generic",
     "model": "rdk:builtin:obstacle",
     "frame": {
       "parent": "world",
       "translation": { "x": 450, "y": 250, "z": 75 }
     },
     "attributes": {
       "geometries": [{ "type": "box", "x": 200, "y": 300, "z": 150 }]
     }
   }
   ```

1. Add a fixed `cube` prop to the world's `props`, named after the obstacle so the pair is easy to find.
   Its units are meters.
   Its `position` is the box's center, and with a `size` of `1`, its `scale` is the box's size:

   ```json
   "props": [
     {
       "name": "fixture",
       "type": "cube",
       "fixed": true,
       "position": [0.45, 0.25, 0.075],
       "size": 1,
       "scale": [0.2, 0.3, 0.15],
       "color": [0.6, 0.5, 0.4],
       "world_state": false
     }
   ]
   ```

   `"world_state": false` keeps a [world state store](#show-props-on-the-3d-scene-tab) from drawing the box a second time on the **3D SCENE** tab.

1. Save the config, and [reload the scene](#reload-the-scene-after-you-edit-it) so Isaac Sim spawns the prop.

The obstacle appears on the **3D SCENE** tab when you save, and in camera images after the reload.
If you move or resize it, change both entries.

A `cube` prop is one box, so an obstacle made of several boxes, such as a bin with a floor and four walls, takes one fixed prop per box.
Give the obstacle component one labeled geometry per box, and name each prop after the obstacle and the geometry's label, such as `bin_floor` and `bin_wall-xn`.

{{% /tab %}}
{{< /tabs >}}

To check that the two views agree, open a camera's card on the **CONTROL** tab and the **3D SCENE** tab, and compare where the obstacle sits relative to the arm.

## Add props {#add-props}

Add the objects the arm picks up or pushes to the world's `props` attribute.
Positions are in meters.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

A prop can be a cube, sphere, cylinder, capsule, or mesh:

```json
"props": [
  {
    "name": "pick_block",
    "size": 0.03,
    "position": [0.3, 0, 0.02],
    "color": [1, 0, 0]
  }
]
```

Save the config.
The prop appears in camera images, and on the **3D SCENE** tab once you [add a world state store](#show-props-on-the-3d-scene-tab).
See the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) for every prop attribute.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

A prop is a `cube` or a `usd` file:

```json
"props": [
  {
    "name": "pick_block",
    "type": "cube",
    "position": [0.3, 0, 0.02],
    "size": 0.03,
    "color": [1, 0, 0]
  }
]
```

Isaac Sim spawns props when the world starts, so [reload the scene](#reload-the-scene-after-you-edit-it) after you save.
The prop appears in camera images, and on the **3D SCENE** tab once you [add a world state store](#show-props-on-the-3d-scene-tab).
See the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim) for every prop attribute.

{{% /tab %}}
{{< /tabs >}}

## Show props on the 3D SCENE tab {#show-props-on-the-3d-scene-tab}

Props aren't in the machine's frame system, so the **3D SCENE** tab doesn't draw them on its own.
A world state store service shows them.
The world publishes each prop to the store with its current pose, and the **3D SCENE** tab draws what the store holds, so you see a prop move when the arm pushes or carries it.

The store is only for seeing the scene: the motion planner never reads it.
For an object the arm must plan around, [add an obstacle](#add-obstacles).
To learn how the store differs from the `WorldState` you pass to a motion request, see [WorldState](/visualization/reference/world-state/#worldstate-versus-the-world-state-store-service).

On the **CONFIGURE** tab, switch to **JSON** and add the simulator's store to `services`:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Add the module's `world_state` service, and name the world in its `world` attribute:

```json
{
  "name": "world-state",
  "api": "rdk:service:world_state_store",
  "model": "viam-labs:mujoco-sim:world_state",
  "attributes": { "world": "sim-world" }
}
```

It publishes every prop that isn't fixed, the free bodies of an [imported scene](#import-a-scene-from-the-3d-scene-tab), and the shapes of conveyors and scales.
Obstacles, arms, and bases already appear through the frame system, and a fixed prop doesn't appear at all, which is one more reason to make fixed things obstacles.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Add the builtin world state store, named `world_state_store`:

```json
{
  "name": "world_state_store",
  "api": "rdk:service:world_state_store",
  "model": "rdk:builtin:builtin"
}
```

The world finds a store with that name on its own.
For a store with another name, set the world's `world_state_store` attribute to it.
Each prop appears as a box around it, or as the shape in its `collider` attribute.
To leave a prop out, such as the fixed prop half of an [obstacle](#add-obstacles), set `"world_state": false` on it.

{{% /tab %}}
{{< /tabs >}}

Save the config.
The props appear on the **3D SCENE** tab, and move there as they move in the simulation.
For every store attribute, see the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) or the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim#world-state-store).

## Plan around props that move {#plan-around-props}

The motion planner never reads the world state store, so it plans straight through props.
When the arm must avoid a prop that moves, such as a tote that a conveyor or another arm brings in, pass the prop to the motion request yourself, in its `WorldState`.
A `WorldState` applies only to the request it's in, and the prop can move between requests, so read its shape and pose again before each move.

The world state store already holds each prop's current shape and pose, so read them from there:

1. [Add a world state store](#show-props-on-the-3d-scene-tab).
1. Before each move, read the props the arm must avoid from the store, and pass them in the move's `world_state` as transforms:

   ```python
   from viam.proto.common import WorldState
   from viam.services.motion import MotionClient
   from viam.services.worldstatestore import WorldStateStoreClient


   async def prop_transforms(store, names):
       """The named props' current shapes and poses, from the world state store."""
       transforms = []
       for uuid in await store.list_uuids():
           transform = await store.get_transform(uuid)
           if transform.reference_frame in names:
               transforms.append(transform)
       return transforms


   store = WorldStateStoreClient.from_robot(machine, "<store-name>")
   motion = MotionClient.from_robot(machine, "builtin")
   transforms = await prop_transforms(store, {"tote"})
   await motion.move(
       component_name="pick-gripper",
       destination=goal,
       world_state=WorldState(transforms=transforms),
   )
   ```

   `<store-name>` is `world-state` in MuJoCo, or `world_state_store` in Isaac Sim, as [Show props on the 3D SCENE tab](#show-props-on-the-3d-scene-tab) names them.
   Each store entry is named after its prop and carries its shape, so the planner adds the shape at the prop's pose for this one request.

The planner then refuses a path through the prop, and names it in the error, such as `violation between pick-gripper:gripper_lite_body_c and tote_origin`.
The shape it avoids is the one the store holds:

- **MuJoCo:** a mesh prop's own shape, as the convex pieces the module splits it into, or a simple prop's exact shape.
  The store leaves out fixed props.
- **Isaac Sim:** a box around a `usd` prop, or the shape in the prop's `collider` attribute; a `cube` prop's exact box.
  With the world's `world_state_render` set to `"both"`, the store also holds a `usd` prop's mesh, as `<prop>_visual`, for the **3D SCENE** tab; `prop_transforms` leaves it out, because its name differs from the prop's.

Leave out a prop the gripper holds: it touches the gripper, so the planner finds no path.
To move a held object without hitting other obstacles, [attach it to the gripper](/motion-planning/obstacles/attach-detach-geometries/) instead.

## Add cameras {#add-cameras}

[Set up a simulation](/simulate/set-up-a-simulation/#add-a-scene-camera) shows how to add a camera and [aim it](/simulate/set-up-a-simulation/#aim-the-camera).
When you add cameras to your own cell, follow these rules so their images are useful and match what you get on real hardware:

- **Copy the real cameras.**
  If the simulation stands in for a real machine, give it one simulated camera for each real one, with the same name, frame, resolution, field of view, and depth setting, so your code and vision services see the same view in both.
  [Simulate a machine you already have](/simulate/simulate-an-existing-machine/#the-simulator-includes-the-hardware) shows how to read those values from the real camera.
- **Keep one camera on the whole work area**, even if the real cell has none there.
  It's how you watch the simulation, and how you see what went wrong when a run fails.
- **Mount a camera on whatever carries it.**
  A fixed camera has the frame parent `world`.
  A camera that moves with a component, such as a wrist camera on an arm, rides that component, as the tabs below show.
- **Aim with the frame, not `target`.**
  Both modules accept a `target` attribute that aims a camera at a point, but the frame system doesn't know about it, so the camera's point clouds land in the wrong place.
- **Turn on depth when something reads point clouds**, such as an obstacle detector or the **3D SCENE** tab.
  Set the camera's `depth` attribute to `true`.
- **Expect cleaner images than the real camera's.**
  Simulated depth has no noise or holes, so vision code that works in simulation can still need tuning on real hardware.

To mount a camera on a component that moves:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Make the component that carries the camera its frame parent, such as an arm, a gantry, or a base.
On an arm or a gantry, the camera rides the end effector, and with no orientation it looks along the tool axis:

```json
"frame": {
  "parent": "pick-arm",
  "translation": { "x": 0, "y": 60, "z": 30 }
},
"attributes": { "world": "sim-world" }
```

Mount the camera on the arm, not the gripper, and leave out `target`, which the module rejects on a camera that moves.
See the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) for field of view, resolution, and depth.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Set `parent_prim` to the part the camera rides and `local_position` to its offset from that part, in meters.
An arm's prim is `/World/` followed by its name with hyphens changed to underscores, so the last link of a UR arm named `pick-arm` is `/World/pick_arm/wrist_3_link`:

```json
"attributes": {
  "world": "sim-world",
  "parent_prim": "/World/pick_arm/wrist_3_link",
  "local_position": [0, 0, 0.06]
}
```

Changing a fixed camera's frame applies when you save.
Changing `parent_prim`, `width`, `height`, or `depth` needs a [reload](#reload-the-scene-after-you-edit-it).
See the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim) for field of view, depth, and orientation.

{{% /tab %}}
{{< /tabs >}}

Open each camera's card on the **CONTROL** tab and check that the image shows what you aimed it at.

## Set lighting and textures {#set-lighting-and-textures}

Lighting, colors, and textures change what a vision service detects in camera images.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

- The world's `lighting` attribute sets the lights and the sky.
- The world's `floor_texture` attribute tiles an image across the floor.
- A prop's or an obstacle's `texture` attribute puts an image on it.
  Cameras see the texture; the **3D SCENE** tab shows the `color`.

See the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) for each attribute.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

- The world's `dome_light` attribute adds even lighting.
- The world's `usd_stage` attribute opens your own USD stage of the cell.
- A `usd` prop brings an object with real materials.

Changes to the world and its props apply after you [reload the scene](#reload-the-scene-after-you-edit-it).
See the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim) for each attribute.

{{% /tab %}}
{{< /tabs >}}

## Set an arm's start pose {#set-an-arms-start-pose}

Give an arm a home pose so it starts clear of the table and objects.
A bundled arm starts in its own home pose, but an arm from your own model file starts with every joint at zero unless the file sets one, which can put the tool inside the table.
The arm also returns to its home pose when you [reset the world](#move-objects-back-to-their-starting-poses).

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Set the arm's `home_joints` attribute, one value per joint in radians:

```json
"attributes": {
  "world": "sim-world",
  "asset": "lite6",
  "home_joints": [0, 0.3, 1.2, 0, 0.9, 0]
}
```

An MJCF arm can instead use a keyframe from its file, named by `home_keyframe` (default `home`).

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Set the arm's `initial_joint_positions_deg` attribute, one value per joint in degrees:

```json
"attributes": {
  "world": "sim-world",
  "asset": "lite6",
  "initial_joint_positions_deg": [0, 20, 70, 0, 50, 0]
}
```

An arm from your own model file also needs `joint_names`, in the same order.
A new start pose applies only after you [reload the scene](#reload-the-scene-after-you-edit-it).

{{% /tab %}}
{{< /tabs >}}

The arm appears on the **3D SCENE** tab in its home pose.

## Use your own robot model {#use-your-own-robot-model}

If the simulator doesn't include your robot, load it from its own model files, such as a URDF, MJCF, or USD file.
[Simulate hardware the simulator doesn't include](/simulate/add-a-robot-model/) covers finding the files, packaging them, and adding the hardware to your machine.
Then [set its start pose](#set-an-arms-start-pose) so it starts clear of the scene.

## Import a scene from the 3D SCENE tab {#import-a-scene-from-the-3d-scene-tab}

Instead of adding each table and fixture to MuJoCo one at a time, you can export the cell from a machine's **3D SCENE** tab and load it as one scene file.
The export holds everything the tab draws, including obstacles you laid out in [Build mode](/visualization/3d-scene/build-mode/).
Viam Visualization has the same **File** menu export; see [Export a scene for simulation](/visualization/viam-visualization/#export-a-scene-for-simulation) for what it includes.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

1. On the machine's **3D SCENE** tab, hide the arms, grippers, and other components your simulation already has as their own components: select each one and turn off its visibility on the Details panel's **Appearance** tab.
   Do this outside Build mode, which saves visibility to the machine's config.
   The export leaves hidden objects out, so the scene doesn't hold a second copy of them.
1. Open the **File** menu in the toolbar and click **Export** next to **URDF + MJCF**, then unzip <file>scene-urdf-mjcf.zip</file> on the computer that runs the simulation.
1. Add a `viam-labs:mujoco-sim:scene` component that points at the export's <file>mjcf/scene.xml</file>.
   Its frame places the file's origin, must have parent `world`, and must have no `geometry`:

   ```json
   {
     "name": "cell",
     "api": "rdk:component:generic",
     "model": "viam-labs:mujoco-sim:scene",
     "frame": { "parent": "world" },
     "attributes": {
       "world": "sim-world",
       "mjcf": "/path/to/scene-urdf-mjcf/mjcf/scene.xml"
     }
   }
   ```

1. Save the config.

Cameras and physics see the whole scene, and the motion planner sees its fixed geometry.
Free bodies in the file become props named `cell/<body>`, which the world's prop commands move.
A scene file can't have actuators, so a robot with motors in it fails to load; read <file>export-notes.txt</file> and the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) if it does.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Importing a scene export into Isaac Sim isn't supported.

<!-- Q6 in DOCS-5142: add steps here if Isaac Sim can load the URDF export. -->

{{% /tab %}}
{{< /tabs >}}

The scene's fixed geometry appears on the **3D SCENE** tab, and the whole scene appears in camera images.

## Reload the scene after you edit it {#reload-the-scene-after-you-edit-it}

How a change reaches a running simulation depends on the simulator and on what you changed.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

A config change applies when you save: `viam-server` rebuilds each component you changed, and editing the world rebuilds every component that depends on it.
A rebuild resets that part of the cell, sending arms back home, so don't edit the config while your code is running.

A file you edit on disk, such as a scene or arm MJCF, isn't a config change, so restart the module to load it again:

1. On the **CONFIGURE** tab, find the `viam-labs_mujoco-sim` module.
1. Open its **...** menu and click **Restart**.

Mesh and texture URLs are downloaded only once.
To pick up a changed file at the same URL, change the URL, for example by adding `?v=2`.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Isaac Sim can't rebuild the scene while it runs.
Changes to the world, including its props, and to how a component spawns, such as its place, robot model, or camera resolution, apply only after you restart the module.
A component you add to the config spawns when you save, and a new arm resets the simulation as it spawns.

To restart the module:

1. On the **CONFIGURE** tab, find the Isaac Sim module.
1. Open its **...** menu and click **Restart**.

Isaac Sim takes minutes to start again, and in the cloud those minutes count toward your organization's usage like any other simulation time.

{{% /tab %}}
{{< /tabs >}}

When the module is running again, check the change in a camera image or on the **3D SCENE** tab.

## Move objects back to their starting poses {#move-objects-back-to-their-starting-poses}

Between test runs, put the cell back where it started, or move one object, without reloading the scene.
Moving props to different starting poses between runs keeps your code from working for only one layout.
Send these commands to the world component from the DoCommand box on its card on the **CONTROL** tab, or with `do_command` from your code.

To return to the starting poses:

```json
{ "command": "reset" }
```

To move one prop, with its position in meters:

```json
{
  "command": "set_prop_pose",
  "prop": "pick_block",
  "position": [0.3, 0.05, 0.02],
  "orientation_wxyz": [1, 0, 0, 0]
}
```

{{< tabs >}}
{{% tab name="MuJoCo" %}}

`reset` sends arms home and returns every prop that isn't fixed to its spawn pose.
`set_prop_pose` stops the prop moving, and rejects a fixed prop.
`park_props`, with a list of prop names in `props`, returns only those props to their spawn poses.
Obstacles never move.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

`reset` resets the simulation and returns each arm to its `initial_joint_positions_deg`.
To return props to their spawn poses, send `park_props` with a list of prop names in `props`.
`set_prop_pose` stops the prop moving.

{{% /tab %}}
{{< /tabs >}}

The prop is at its new pose in a camera image.
`get_prop_pose`, with the prop's name in `prop`, returns where it is now.

## Troubleshooting {#troubleshooting}

{{% expand "Scene changes don't show up" %}}

The simulation didn't load the change.
In Isaac Sim, world, prop, and spawn changes need a module restart; in MuJoCo, a file edited on disk does.
Follow [Reload the scene after you edit it](#reload-the-scene-after-you-edit-it).
Check the machine's **LOGS** tab for a warning that the change needs a restart, or for an error loading a file.

{{% /expand %}}

{{% expand "The arm starts inside the table or knocks objects over" %}}

The arm's start pose, all joints at zero for an arm with no home pose, puts it in the way.
Give the arm a home pose that's clear of the scene, as in [Set an arm's start pose](#set-an-arms-start-pose), or move the table and props away from the arm.

{{% /expand %}}

{{% expand "Moving one object launches another" %}}

`set_prop_pose` put the prop where another prop already is, and the physics engine pushed them apart.
Move the prop that's in the way first, with `set_prop_pose` or `park_props`, and then move the one you want.

{{% /expand %}}

## What's next {#whats-next}

- [Simulate a machine](/simulate/): learn how the world and frame system fit together, and how MuJoCo and Isaac Sim differ.
