---
title: "Simulate a machine you already have"
linkTitle: "Simulate an existing machine"
weight: 25
type: "docs"
layout: "docs"
description: "Make a simulated copy of a Viam machine that keeps its resource names and frames, so its code runs unchanged."
capabilities: ["simulation", "machine-config", "frame-system"]
diataxis: how-to
date: "2026-11-24"
aliases:
  - "/set-up-a-machine/simulate/simulate-an-existing-machine/"
  - "/simulate/simulated-models/"
---

Make a second machine that runs a simulation of one you already have, with the same resource names and frames as the original.
Your code then connects to the simulated copy by changing only the address and credentials, so you can test it without risk to the real hardware.

For MuJoCo, the `mujoco-sim` Claude Code plugin in the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) can make the copy and check its resource names, frames, and arm kinematics against the original's.

## Prerequisites {#prerequisites}

- A configured Viam machine to copy, with real hardware or with fake components.
  The checks in steps 4 and 7 need it online: check its status in the Viam app, or check that `read_part_status` returns `online`.
- A computer or GPU to run the simulator:
  - For MuJoCo, an Apple Silicon Mac or a Linux x86_64 computer.
    Check with `uname -sm`, which prints `Darwin arm64` or `Linux x86_64`.
    See the prerequisites in [Set up a simulation](/simulate/set-up-a-simulation/#prerequisites).
  - For Isaac Sim, a Viam cloud GPU, which counts toward your organization's usage by the minute, or your own RTX Linux computer.
    See the prerequisites in [Set up a simulation](/simulate/set-up-a-simulation/#prerequisites), or, for your own GPU, the machine requirements in the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim).
- For hardware the simulator doesn't include, the [Viam CLI](/cli/overview/#install), installed and logged in, to upload its model files.
- If a coding agent does any of the setup, the [Viam MCP server](/reference/mcp/) connected to the agent, and the [Viam CLI](/cli/overview/#install) installed where it runs.

## How a simulated copy works {#how-a-simulated-copy-works}

The simulated copy is a separate machine whose config matches the original's, except for each hardware component's `model` and `attributes`.
Every simulated component names a world component in its `world` attribute, and the world runs the simulator.
For each piece of hardware, the simulator either includes a model of it, which you pick by name, or loads one from a model file that you find and check against the real hardware.
To learn why only the models change, see [How a simulated machine works](/simulate/#how-a-simulated-machine-works).

## 1. Create the simulated machine {#create-the-simulated-machine}

Create a new machine for the simulation, in the original's location or in one you keep for testing.
Never add the simulation to the original machine: a separate machine keeps simulated commands away from the real hardware and simulated images out of the real machine's data.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On the location's page in the Viam app, click **Add machine**.
2. Enter a name that marks it as the copy, such as `<original-name>-sim`, and click **Add machine**.

{{% /tab %}}
{{% tab name="CLI" %}}

```sh {class="command-line" data-prompt="$"}
viam machines create --name=<original-name>-sim --location=<location-id>
```

{{% /tab %}}
{{% tab name="MCP" %}}

Ask your MCP client something like:

> Create a new machine named `<original-name>-sim` in the same location as my machine `<original-name>`.

The client calls `create_machine`.
It takes a `location_id`, either the original's, which `read_machine_config` returns for the original, or another from `list_organization_locations`, and a `name` that's unique in the location, such as `<original-name>-sim`.
The new machine imports your organization's default fragments, if it has any.

{{% /tab %}}
{{< /tabs >}}

The new machine appears on the location's page and hasn't connected yet: `read_part_status` returns `awaiting_setup`.
If its config has a `fragments` array, remove each fragment that configures real hardware.

## 2. Start the simulated machine {#start-the-simulated-machine}

{{< tabs >}}
{{% tab name="MuJoCo" %}}

On the Mac or Linux computer that will run the simulation, install `viam-server` as the new machine.
See [Set up your first machine](/set-up-a-machine/first-machine/), or [Set up a machine with the CLI](/set-up-a-machine/with-cli/#5-install-and-start-viam-on-the-device) from a shell.
This step runs on that computer, so the Viam MCP server can't do it.
A coding agent running on that computer can, but the install command needs `sudo`, so the agent may need to ask you to run it.
If that computer already runs the original machine, see [Troubleshooting](#troubleshooting) first.

The machine shows as online in the Viam app, `viam machines status --machine=<machine-id>` reports it online, and `read_part_status` returns `online`.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Start the new machine in the Viam cloud, as in [Start the simulation](/simulate/set-up-a-simulation/#start-the-simulation), or on your own GPU, as the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim) describes.

A cloud simulation counts toward the usage of the machine's organization by the minute until it stops or goes idle, so decide on starting it yourself.
The CLI and the SDKs can't start one.
With the Viam MCP server, ask your MCP client something like:

> Start a cloud Isaac Sim simulation on my machine `<original-name>-sim`, and tell me when it's online.

The client calls `start_simulation`, which starts it with no confirmation prompt.
It takes the new machine's `machine_id` and uses the main part if you leave out `part_name`.
If a simulation is already starting or running, it returns that one with `created` set to `false`.

Startup takes a few minutes, and longer when it waits for a GPU.
`read_simulation` reports `pending` or `provisioning` while it starts and `started` once it's up.
Then `read_part_status` returns `online`.

{{% /tab %}}
{{< /tabs >}}

## 3. Add the simulator's world {#add-the-world}

The world owns the simulated scene and steps its physics, and every simulated component names it, so add it before anything else.
The original has nothing that corresponds to it, and what you set on it differs by simulator.

Add a world component named `sim-world` to the new machine, as [Add the simulator's world](/simulate/set-up-a-simulation/#add-the-world) describes.
Adding it also adds the simulator's module to the config.
Then fit it to the original's frames:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

- **Floor:** the original's frames often put the world origin above the floor, such as at an arm's base on a table.
  Set the world's `floor_z` to the floor's height below the origin, in meters, such as `-0.9` for a workbench, so the simulated floor doesn't cut through the table.
  Leave it at `0` if the origin is on the floor.
- **Tables and fixtures:** obstacle components in the original's config carry over in step 5 for the motion planner.
  Step 5 makes them solid in MuJoCo too, through the world's `import_geometry` attribute.
  For tables and fixtures the original's config doesn't describe, export the original's scene from its **3D SCENE** tab and load it as a scene component.
  See [Import a scene from the 3D SCENE tab](/simulate/build-a-scene/#import-a-scene-from-the-3d-scene-tab).

The MuJoCo module rebuilds each component when you change the world, so you can change these settings at any time.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

- **Module version:** use version 0.0.7 or later of the `viam-labs_isaac-sim` module, as [Add the simulator's world](/simulate/set-up-a-simulation/#add-the-world) describes.
- **Floor:** the default stage has a ground plane at the world origin.
  If the original's frames put the origin on a tabletop, the simulated floor is at the tabletop's height.
- **Tables and fixtures:** obstacles in the original's config carry over in step 5 for the motion planner.
  Isaac Sim can't import them, so to make them solid in the simulation and visible to cameras, add a fixed prop for each; see [Add obstacles](/simulate/build-a-scene/#add-obstacles).
  Importing a Viam visualization export isn't supported in Isaac Sim.

Changes to the world take effect after the module restarts.
See [Reload the scene after you edit it](/simulate/build-a-scene/#reload-the-scene-after-you-edit-it).

{{% /tab %}}
{{< /tabs >}}

The **LOGS** tab shows no errors for `sim-world`, and the world appears in the new machine's config with the simulator's module.

## 4. Choose a simulated model for each piece of hardware {#choose-a-simulated-model-for-each-piece-of-hardware}

List the original's hardware components: each arm, gripper, camera, base, and sensor whose model drives real hardware, including those in its fragments.
Each one needs a simulated model.
Which flow you follow depends on whether the simulator includes the hardware:

- [The simulator includes the hardware](#the-simulator-includes-the-hardware): pick the bundled model and set its attributes.
- [The simulator doesn't include the hardware](#the-simulator-doesnt-include-the-hardware): build a model from the hardware's model files, load it, and check that it moves like the real one.

The simulators' own repositories list what they include, and they change faster than these docs:

- **MuJoCo:** the models table in the [MuJoCo module's README](https://github.com/viam-labs/viam-mujoco-sim#models), with the bundled robots for each model on its page, such as the [arm](https://github.com/viam-labs/viam-mujoco-sim/blob/main/docs/models/arm.md) and the [gripper](https://github.com/viam-labs/viam-mujoco-sim/blob/main/docs/models/gripper.md).
- **Isaac Sim:** the models table and known robot assets in the [Isaac Sim module's README](https://github.com/viam-modules/viam-isaac-sim#models).

### The simulator includes the hardware {#the-simulator-includes-the-hardware}

Use this flow for an arm or gripper the simulator bundles, for a camera, and for hardware you don't need to simulate.

- **Arm or gripper the simulator bundles:** use the simulator's `arm` or `gripper` model, and set its `asset` attribute to the robot's name from the repository's list, such as `ur5e`.
  Match the exact variant: a UR20 isn't a UR5e, so if the simulator bundles only a different variant, use the [next flow](#the-simulator-doesnt-include-the-hardware).
  A gripper also names the arm it's on: `mount` in MuJoCo, `arm` in Isaac Sim.
- **Camera:** use the simulator's `camera` model, and set `width`, `height`, and `fov_deg` to match the real camera, and `depth` to `true` for a depth camera.
  `fov_deg` is the vertical field of view in MuJoCo and the horizontal one in Isaac Sim.
  The real camera's `GetProperties` returns its intrinsics, from which the field of view is `2 × atan(height / (2 × fy))` for the vertical one, or `2 × atan(width / (2 × fx))` for the horizontal.
  If the real camera returns no intrinsics, as many webcams don't, take the field of view from its datasheet.
  If it has no frame, measure where it is relative to the world origin and give the copy's camera that frame.
  Either way, the copy's images only approximate the real camera's until you compare the two.
- **Hardware you don't need to simulate**, such as a motor or a sensor your code reads but the simulation doesn't depend on: use `rdk:builtin:fake` with no attributes, so your code can still call it.

For example, a real UR5e named `arm-1` becomes:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

```json
{
  "name": "arm-1",
  "api": "rdk:component:arm",
  "model": "viam-labs:mujoco-sim:arm",
  "frame": { "parent": "world" },
  "attributes": { "world": "sim-world", "asset": "ur5e" }
}
```

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

```json
{
  "name": "arm-1",
  "api": "rdk:component:arm",
  "model": "viam-labs:isaac-sim:arm",
  "frame": { "parent": "world" },
  "attributes": { "world": "sim-world", "asset": "ur5e" }
}
```

{{% /tab %}}
{{< /tabs >}}

MuJoCo's bundled arms, and Isaac Sim's `lite6`, `ur3e`, `ur5e`, and `ur20`, serve the Viam kinematics files their real drivers use, so the motion planner plans the same motions on the copy as on the original.
For another bundled Isaac Sim arm, compare it with the real arm as the [next flow](#the-simulator-doesnt-include-the-hardware) does.
Step 6 checks that the copy's frames match the original's.

### The simulator doesn't include the hardware {#the-simulator-doesnt-include-the-hardware}

Use this flow for an arm, gripper, or base that the simulator doesn't bundle, such as an SO-101.
You find a model file that describes the same hardware, load it from a registry package, and check it against the real machine, so a motion that works in the copy also works on the original.

1. **Collect what the real machine knows about the hardware.**
   With the original online, record, for each arm:

   - Its kinematics: the joints in order, their limits, and the end effector.
     Call the arm's [`GetKinematics`](/motion-planning/reference/kinematics/#the-getkinematics-method) method, or find the kinematics file in the arm's driver module's repository.
   - A few pairs of joint positions and end positions: on the original's **CONTROL** tab, the arm's card shows both.
     Reading them doesn't move the arm.
     Record the arm's current pose, and any saved poses your code moves to.

   For a gripper, record how far apart its jaws are when open and closed, and where its tool center point is.

2. **Find a model file for the same hardware.**
   Look for one in a format your simulator reads, in this order:

   - The arm's driver module repository, which sometimes includes the URDF and meshes the driver's kinematics come from.
   - The vendor's ROS description repository, as a URDF or a xacro you expand to a URDF.
   - For MuJoCo, [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie), whose MJCF files are tuned for MuJoCo.

   Pick the file for the exact model and variant you have.
   A driver's URDF often describes only the kinematics and collision shapes the motion planner needs.
   MuJoCo also needs an effort limit on every arm joint and an `<inertial>` on every moving link, and a gripper needs a jaw joint that moves.
   If the driver's file lacks them, use the vendor's description repository instead.
   For the formats each simulator reads, and what a gripper needs, see [Find a model](/simulate/add-a-robot-model/#find-a-model).

3. **Load it on the new machine.**
   Package the files, upload them to the registry, add the package to the new machine, and add the components, as steps 2 through 5 of [Simulate hardware the simulator doesn't include](/simulate/add-a-robot-model/#package-the-files) describe.
   Keep the original's component names.
   Then point the simulated arm at the real arm's kinematics, so the motion planner plans for the copy with the same kinematics it uses for the original:

   {{< tabs >}}
   {{% tab name="MuJoCo" %}}

   For an MJCF arm, set `kinematics_url` to the real arm's kinematics file, as a URL or a path in the package.
   When the arm configures, the module checks that the MJCF's flange lands within 5 mm and 2 degrees of the kinematics file's end effector at three joint positions.
   If it doesn't, the **LOGS** tab shows how far apart they are, and, when one fixed offset explains it, the `flange_offset` to set.

   For a URDF arm, set `kinematics_url` the same way, and also set `joints` to the URDF's joint names, in order from base to flange.
   The planner then uses the real driver's joint limits and collision shapes, and MuJoCo moves the URDF's links.
   Without `kinematics_url`, the module serves the URDF itself: its end positions can match the real arm's while its joint limits and collision shapes differ.

   {{% /tab %}}
   {{% tab name="Isaac Sim" %}}

   Set `kinematics_url` to the real arm's kinematics file, as `file://${packages.archive.<package-name>}/<kinematics-file>` or a URL.
   Without it, the module derives kinematics from the imported robot.
   Isaac Sim doesn't check the two against each other, so the next step does.

   {{% /tab %}}
   {{< /tabs >}}

4. **Check that the copy's arm moves like the real one.**
   For each pair of joint positions and end position you recorded:

   1. On the new machine's **CONTROL** tab, open the arm's card and move it to the same joint positions.
   2. Compare the end position on the card with the one you recorded.
      They match within about 2 mm and 1 degree.

   With the Viam MCP server, ask your MCP client something like:

   > Read the joint positions and end position of `<arm-name>` on `<original-name>`, move `<arm-name>` on `<original-name>-sim` to the same joint positions, and compare the end positions.

   The client reads the original with `read_machine_api`, which doesn't move it, and moves the copy's arm with `call_machine_api`.
   Check that it moves the copy, not the original, before you approve the call.

   If the end positions differ:

   - **By the same offset at every pose:** the simulated arm's end effector is in a different place from the real driver's.
     For example, the SO-101's MJCF ends at the tip of the jaw, but `devrel:so101:arm` ends 99 mm back, at the wrist's gripper mount.
     In MuJoCo, set `flange_offset`, or pick a different `flange_site` or `flange_link`.
     In Isaac Sim, set `end_effector_prim` to the link where the real arm ends.
   - **By different amounts at different poses:** the file describes a different arm, or its joints differ from the real ones in order, zero position, or direction.
     Compare the joints and limits in the simulated arm's `GetKinematics` response with the real arm's, and fix the model file, or find one that matches the variant you have.

5. **Check the gripper.**
   On the copy's **CONTROL** tab, open the gripper's card, click **Grab**, then **Open**, and watch it in a camera stream.
   The jaws close and open as the real ones do.
   If **Grab** opens the jaws, set the gripper's open and closed positions, as [Example: an arm and its gripper](/simulate/add-a-robot-model/#example-an-arm-and-its-gripper) describes.

For MuJoCo, the `mujoco-sim` Claude Code plugin in the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) can find model files from trusted sources and compare the copy's arm kinematics with the original's.

## 5. Copy the config and swap in the simulated models {#copy-the-config-and-replace-each-hardware-model-with-a-simulated-one}

Your code finds each component and service by its name, so keep every `name`, `api`, and `frame` from the original, and change only each hardware component's `model` and `attributes` to the ones you chose in step 4.
Make the changes before you save: a hardware model saved on the new machine would try to reach the real hardware from the computer that runs the simulation.

Carries over unchanged: every resource's `name` and `api`, frames (with the MuJoCo exceptions below), obstacle components, and services that don't drive hardware, such as the motion service.

Doesn't carry over:

- `fragments` and `fragment_mods`: the copy holds the fragments' resources instead, so it never loads the real hardware's config.
- The data manager service, any shell service, and every component's `service_configs`, so simulated images never mix with the original machine's data.
- Services whose model comes from a hardware driver module.
- API keys, tokens, passwords, and webhook URLs in module `env` values or attributes.
- The arm's current pose: a simulated arm starts in its home pose.

Some frames need a change in the simulator:

- **Gripper TCP:** some real grippers, such as `devrel:so101:gripper`, put their tool center point in their own kinematics, so the original's gripper frame has no translation.
  A simulated gripper has no kinematics, so give the copy's gripper frame a `translation` to the same point, such as `{ "x": 6.835, "y": 0, "z": 99.9 }` for the SO-101.
  Keep the original's tool center point even if the MuJoCo gripper's `measure` command reports a different `tcp_mm`, since your code and saved poses use the real one.
  A difference means the model's fingertips sit somewhere other than the real ones, so grasps can land short or deep.
- **MuJoCo arm frames:** a MuJoCo arm's frame parent must be `world` or a simulated base.
  For an arm mounted on another component, set its parent to `world` and its pose relative to the world.
- **MuJoCo home pose:** if the arm's home pose puts the gripper into a table, set `home_joints` to the real arm's stow pose, as [Set an arm's start pose](/simulate/build-a-scene/#set-an-arms-start-pose) shows.
- **MuJoCo camera frames:** a MuJoCo camera can ride an arm but not a gripper.
  For a camera whose frame parent is a gripper, change the parent to the arm and add the gripper's offset to the camera's translation.

Copy the config and change it:

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On the original machine's **CONFIGURE** tab, click **JSON**, and copy the `components` and `services` arrays.
2. On the new machine's **CONFIGURE** tab, click **JSON**.
   Paste the components into its `components` array after `sim-world`, and the services into its `services` array.
3. If the original's JSON has a `fragments` array, copy the resources from each fragment's own **JSON** view, and replace any fragment variables with their values.
   If it has a `fragment_mods` array, apply each override to the resources you copied.
   Don't copy the `fragments` or `fragment_mods` arrays.
4. Change each hardware component's `model` and `attributes` to the ones you chose in step 4.
   If you loaded a model file in step 4, replace the arm and gripper you added there with the copied ones, keeping the copied names and frames and the attributes from step 4.
5. Remove what doesn't carry over, and change the frames the simulator needs.
6. If a copied service comes from a module that runs your control logic, add that module to the new machine.
   For a registry module, copy its entry from the original's `modules` array.
   For an inline module, open it in the code editor, click **Add to machine**, and select the new machine.
7. If no camera sees the whole cell, add a simulated camera that does, so you can watch the copy.
   See [Add a scene camera](/simulate/set-up-a-simulation/#add-a-scene-camera).
8. Click **Save**.

{{% /tab %}}
{{% tab name="MCP" %}}

Ask your MCP client something like:

> Copy the components and services of my machine `<original-name>` to `<original-name>-sim`, which already has a `<simulator>` world named `sim-world`.
> Keep every name, API, and frame.
> Replace each hardware component's model and attributes with these simulated ones: `<your choices from step 4>`.
> Leave out fragments, the data manager, and any secrets.

Replace `<simulator>` with `MuJoCo` or `Isaac Sim`.

`read_machine_config` on the original returns `rendered_config`, the config the machine runs, with fragments already resolved and robot credentials removed.
Copy its components and services from there, not from `config`, which holds only fragment references.
Module `env` values and attributes can still hold secrets, so remove them as the list above says.
`read_machine_config` returns binary data, such as a mesh geometry's `mesh_data` or a kinematics file's `original_file.bytes`, as a placeholder: `[omitted: <n> KB of base64 binary data, sha256 <hash>; a config saved with this placeholder keeps the stored value]`.
A placeholder saves only into the part whose `config` it was read from, so a copy from `rendered_config` that includes one is refused.
Leave those fields out of the copy, and copy their values on the new machine's **CONFIGURE** tab in **JSON** mode.

Write the copy with `add_machine_config_item`, one call per resource.
It doesn't take a `frame`, so set each resource's frame afterward with `update_machine_config_item` and a patch such as `{"frame": {"parent": "world"}}`.
Each call saves at once, validates registry models and resource references, and adds a missing module with its component.
Alternatively, `set_machine_config` replaces the new machine's whole config in one call, using the `revision` that `read_machine_config` returns for the new machine; it's experimental.

{{% /tab %}}
{{< /tabs >}}

The new machine's config lists every component and service name from the original, plus `sim-world`, and has no `fragments` array.
Check it on the **CONFIGURE** tab, or with `read_machine_config` on the new machine.
Obstacle components carry over, so the motion planner avoids the same shapes it does on the original.

In MuJoCo, make those obstacles solid as well: add their names to the `sim-world` component's `import_geometry` attribute, such as `"import_geometry": ["table", "wall-front"]`, and save.
The world reads each one's geometry and pose from the machine and adds it as fixed geometry, so the original's names and frames stay as they are and each shape is configured once.
A component that reports no geometry is imported from the `geometry` in its frame.
The world's `reimport` command lists what it imported, with `missing` empty when it found every component.
See [Importing geometry from other modules](https://github.com/viam-labs/viam-mujoco-sim/blob/main/docs/models/world.md#importing-geometry-from-other-modules).

Step 6 adds the tables and objects the original's config doesn't describe.

## 6. Match the real cell {#match-the-real-cell}

The copy has the original's hardware and obstacle components, but not the rest of the real cell: the objects your code handles, fixtures the config doesn't describe, and how the cell looks to the cameras.
Code that works in a scene that differs from the real cell, in where things stand or in how they look to the cameras, can fail when you run it on the original.
To keep the two close:

- **Measure from the original's world origin.**
  The copy has the original's frames, so measure each table, fixture, and object from the same origin, such as the arm's base.
  The same measurements then hold on both machines.
- **Add everything the arm can hit.**
  Add each table, wall, bin, and fixture in reach that the original's config doesn't have, at its real size, so the cameras and the motion planner both see it.
  See [Add obstacles](/simulate/build-a-scene/#add-obstacles).
  In MuJoCo, you can instead export the cell from the original's **3D SCENE** tab and [import it](/simulate/build-a-scene/#import-a-scene-from-the-3d-scene-tab).
- **Match the objects.**
  Add a prop for each object your code handles, the size of the real one, and start it where the real one starts.
  See [Add props](/simulate/build-a-scene/#add-props).
  Between runs, move the props to different starting poses with `set_prop_pose`, so your code doesn't work for only one layout; see [Move objects back to their starting poses](/simulate/build-a-scene/#move-objects-back-to-their-starting-poses).
- **Match what the cameras see.**
  Set the lighting, colors, and textures to look like the real cell's, so a vision service detects the same things in both.
  See [Set lighting and textures](/simulate/build-a-scene/#set-lighting-and-textures).

## 7. Verify the copy {#verify-the-copy}

Compare the frames on both machines:

{{< tabs >}}
{{% tab name="Viam app" %}}

Open the original machine's **3D SCENE** tab and the new machine's **3D SCENE** tab side by side.
Each component appears in the same place on both.
Then, on the new machine's **CONTROL** tab, open each camera's card and turn on its stream.
The arm, gripper, and objects appear where that camera sees them on the original machine.

{{% /tab %}}
{{% tab name="MCP" %}}

Ask your MCP client something like:

> Compare the frames of my machines `<original-name>` and `<original-name>-sim`, and list any frame whose parent or pose differs.

The client calls `get_world_state` on both machines.
Each frame in the original appears in the copy with the same `parent`, and each frame whose `movable` is `false` has the same `pose_in_world`.
Frames on an arm differ until both arms are in the same pose.
To compare them, move the copy's arm to the original's joint positions, as step 4 does, then compare the arm's and the gripper's `pose_in_world` on both machines.
If they differ, see step 4 for the arm, and **Gripper TCP** in step 5.
`get_world_state` connects to each machine with its default API key, and creates the key if the machine has none.

{{% /tab %}}
{{% tab name="CLI" %}}

Print the frame system config of each machine's main part, with each frame's parent and offset, and compare them:

```sh {class="command-line" data-prompt="$"}
viam machines part motion print-config --part=<original-part-id>
viam machines part motion print-config --part=<copy-part-id>
```

Each frame in the original appears in the copy with the same parent and offset.

{{% /tab %}}
{{< /tabs >}}

Then run your code against the copy:

1. On the new machine's **CONNECT** tab, select **SDK code sample**, and copy the machine address, API key, and API key ID.
   The Viam MCP server doesn't return API keys.
   From a shell, `viam machines api-key create --machine-id=<machine-id>` creates a key for the copy instead; the address is still on the **CONNECT** tab.
2. Replace the original machine's address and credentials in your code with these values, and run it.

Your code runs against the simulated copy, and the moves it makes appear in the camera streams.
If your code asks a camera for an image by source name, note that simulated depth cameras serve images named `color` and `depth`.

## Replace fake components with simulated ones {#replace-fake-components-with-simulated-ones}

A machine built from fake components, such as one from a motion planning quickstart, can run the simulation itself instead of through a copy, since there's no real hardware to protect.
The machine must run the simulator: for MuJoCo, it's a Mac or Linux computer, and for Isaac Sim, a cloud GPU or your own RTX machine.

1. On the machine's **CONFIGURE** tab, add the simulator's world component, named `sim-world`, as [step 3](#add-the-world) does for a copy.
2. Click **JSON**.
3. For each fake arm, gripper, and camera, change `model` from `rdk:builtin:fake` to its simulated model, and replace `attributes` with the simulated attributes, as [step 4](#choose-a-simulated-model-for-each-piece-of-hardware) describes.
   Keep each `name` and `frame`.
4. Click **Save**.

With the Viam MCP server, ask your MCP client something like:

> On my machine `<machine-name>`, add a `<simulator>` world named `sim-world`, and replace each fake arm, gripper, and camera with its simulated model, keeping each name and frame.

The client makes the change with `set_machine_config`, which replaces the whole config.
`update_machine_config_item` can't change a component's `model`.

Check the machine as [step 7](#verify-the-copy) does, without the side-by-side comparison.

## Troubleshooting {#troubleshooting}

{{% expand "The copy won't start on the computer that runs the original machine" %}}

**Cause:** the copy and the original share one computer, as they often do for an arm on USB, and two things clash:

- The `viam-agent` install command writes the machine's credentials to `/etc/viam.json`, which holds one machine per computer, and offers to overwrite the original's.
- A machine whose config sets no `network` serves on port 8080, and only one machine on a computer can.

**Fix:** don't run the `viam-agent` install command for the copy.
On a Mac, follow the macOS steps in the new machine's setup wizard instead: they download the copy's credentials file and run `viam-server -config ~/Downloads/<file>`.
To get the file from a shell instead, and to keep the two machines' modules apart, see **MuJoCo: the module fails to start when another machine runs on the same computer** in [Set up a simulation](/simulate/set-up-a-simulation/#troubleshooting).
Then add a free port to the top level of the copy's JSON config, such as `"network": { "bind_address": ":8081" }`, and save.

{{% /expand %}}

## What's next {#whats-next}

- [Build a simulated scene](/simulate/build-a-scene/): add the tables, objects, and camera angles of your real cell to the copy.
