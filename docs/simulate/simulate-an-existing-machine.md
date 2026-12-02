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
---

Make a second machine that runs a simulation of one you already have, with the same resource names and frames as the original.
Your code then connects to the simulated copy by changing only the address and credentials, so you can test it without risk to the real hardware.

For MuJoCo, the `mujoco-sim` Claude Code plugin in the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) can make the copy and check its resource names, frames, and arm kinematics against the original's.

## Prerequisites {#prerequisites}

- A configured Viam machine to copy, with real hardware or with fake components.
  The comparison in step 4 needs it online: check its status in the Viam app, or check that `read_part_status` returns `online`.
- A computer or GPU to run the simulator:
  - For MuJoCo, an Apple Silicon Mac or a Linux x86_64 computer.
    Check with `uname -sm`, which prints `Darwin arm64` or `Linux x86_64`.
    See the prerequisites in [Set up a simulation](/simulate/set-up-a-simulation/#prerequisites).
  - For Isaac Sim, a Viam cloud GPU, billed per minute, or your own RTX Linux computer.
    See the prerequisites in [Set up a simulation](/simulate/set-up-a-simulation/#prerequisites), or, for your own GPU, the machine requirements in the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim).
- If a coding agent does any of the setup, the [Viam MCP server](/reference/mcp/) connected to the agent, and the [Viam CLI](/cli/overview/#install) installed where it runs.

## How a simulated copy works {#how-a-simulated-copy-works}

The simulated copy is a separate machine whose config matches the original's, except for each hardware component's `model` and `attributes`.
Every simulated component names a world component in its `world` attribute, and the world runs the simulator.
To learn why only the models change, see [How a simulated machine works](/simulate/#how-a-simulated-machine-works).

## 1. Create the simulated machine {#create-the-simulated-machine}

Create a new machine for the simulation, in the same location as the original.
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
It takes the original's `location_id`, which `read_machine_config` returns for the original, and a `name` that's unique in the location, such as `<original-name>-sim`.
The new machine imports your organization's default fragments, if it has any.

{{% /tab %}}
{{< /tabs >}}

The new machine appears on the location's page and hasn't connected yet: `read_part_status` returns `awaiting_setup`.
If its config has a `fragments` array, remove each fragment that configures real hardware.

## 2. Start the simulated machine {#start-the-simulated-machine}

{{< tabs >}}
{{% tab name="MuJoCo" %}}

On the Mac or Linux computer that will run the simulation, install `viam-server` as the new machine.
See [Set up your first machine](/set-up-a-machine/first-machine/), or [Set up a machine with the CLI](/set-up-a-machine/with-cli/#4-install-viam-agent-on-the-device) from a shell.
This step runs on that computer, so the Viam MCP server can't do it.
A coding agent running on that computer can, but the install command needs `sudo`, so the agent may need to ask you to run it.

The machine shows as online in the Viam app, `viam machines status --machine=<machine-id>` reports it online, and `read_part_status` returns `online`.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Start the new machine in the Viam cloud, as in [Start the simulation](/simulate/set-up-a-simulation/#start-the-simulation), or on your own GPU, as the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim) describes.

A cloud simulation is billed per minute to the machine's organization until it stops or goes idle, so decide on starting it yourself.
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

## 3. Copy the config and replace each hardware model with a simulated one {#copy-the-config-and-replace-each-hardware-model-with-a-simulated-one}

Your code finds each component and service by its name, so keep every `name`, `api`, and `frame` from the original, and change only each hardware component's `model` and `attributes`.
Every simulated component names the world in its `world` attribute, so add the world first, named `sim-world`.

Each hardware component in the original maps to one simulated model.
For the model and attributes that replace each one, see [Simulated and hardware models](/simulate/simulated-models/).

Carries over unchanged: every resource's `name` and `api`, frames (with the MuJoCo exceptions in step 3), obstacle components, and services that don't drive hardware, such as the motion service.

Doesn't carry over:

- `fragments` and `fragment_mods`: the copy holds the fragments' resources instead, so it never loads the real hardware's config.
- The data manager service, any shell service, and every component's `service_configs`, so simulated images never mix with the original machine's data.
- Services whose model comes from a hardware driver module.
- API keys, tokens, passwords, and webhook URLs in module `env` values or attributes.
- The arm's current pose: a simulated arm starts in its home pose.

For every attribute of each simulated model, see the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) or the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim).

Each simulator has its own limits on frames and cameras:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

- **Floor:** if the original's frames put the origin above the floor, such as at an arm's base on a table, set the world's `floor_z` to the floor's height below the origin, in meters, such as `-0.9` for a workbench.
  Otherwise the simulated floor cuts through the table.
- **Arm frames:** a MuJoCo arm's frame parent must be `world` or a simulated base.
  For an arm mounted on another component, set its parent to `world` and its pose relative to the world.
- **Home pose:** if the arm's home pose puts the gripper into a table, set `home_joints` to the real arm's stow pose, as [Use your own robot model](/simulate/build-a-scene/#use-your-own-robot-model) shows.
- **End effector:** an arm from your own model file ends at its `flange_site`, which may not be where the real arm's driver ends it.
  For example, the SO-101's `gripperframe` site is at the tip of the jaw, but `devrel:so101:arm` ends 99 mm back, at the wrist's gripper mount.
  If step 4 shows the copy's arm frame offset from the original's, set `flange_offset` to move the end effector to where the original's is.
- **Gripper TCP:** some real grippers, such as `devrel:so101:gripper`, put their tool center point in their own kinematics, so the original's gripper frame has no translation.
  A simulated gripper has no kinematics, so give the copy's gripper frame a `translation` to the same point, such as `{ "x": 6.835, "y": 0, "z": 99.9 }` for the SO-101.
- **Camera frames:** a MuJoCo camera can ride an arm but not a gripper.
  For a camera whose frame parent is a gripper, change the parent to the arm and add the gripper's offset to the camera's translation.
- **Camera settings:** set `width`, `height`, and `fov_deg` (the vertical field of view) to match the real camera, and `depth` to `true` for a depth camera.

For example, a real UR5e named `arm-1` becomes:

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

- **Camera settings:** set `width`, `height`, and `fov_deg` (the horizontal field of view) to match the real camera, and `depth` to `true` for a depth camera.

For example, a real UR5e named `arm-1` becomes:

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

Copy the config and change it:

{{< tabs >}}
{{% tab name="Viam app" %}}

1. Add the simulator's world component to the new machine, named `sim-world`, and save.
   See [Add the simulator's world](/simulate/set-up-a-simulation/#add-the-world).
   Adding the world also adds the simulator's module to the config.
2. On the original machine's **CONFIGURE** tab, click **JSON**, and copy the `components` and `services` arrays.
3. On the new machine's **CONFIGURE** tab, click **JSON**.
   Paste the components into its `components` array after `sim-world`, and the services into its `services` array.
4. If the original's JSON has a `fragments` array, copy the resources from each fragment's own **JSON** view, and replace any fragment variables with their values.
   If it has a `fragment_mods` array, apply each override to the resources you copied.
   Don't copy the `fragments` or `fragment_mods` arrays.
5. Change each hardware component's model as [Simulated and hardware models](/simulate/simulated-models/) shows, and remove what doesn't carry over.
6. If a copied service comes from a module that runs your control logic, add that module to the new machine.
   For a registry module, copy its entry from the original's `modules` array.
   For an inline module, open it in the code editor, click **Add to machine**, and select the new machine.
7. If no camera sees the whole cell, add a simulated camera that does, so you can watch the copy.
   See [Add a scene camera](/simulate/set-up-a-simulation/#add-a-scene-camera).
8. Click **Save**.

{{% /tab %}}
{{% tab name="MCP" %}}

Ask your MCP client something like:

> Copy the components and services of my machine `<original-name>` to `<original-name>-sim`.
> Keep every name, API, and frame.
> Add a `<simulator>` world named `sim-world` first, replace each hardware model with its simulated model from the Viam docs page "Simulated and hardware models", and leave out fragments, the data manager, and any secrets.

Replace `<simulator>` with `MuJoCo` or `Isaac Sim`.

`read_machine_config` on the original returns `rendered_config`, the config the machine runs, with fragments already resolved and robot credentials removed.
Copy its components and services from there, not from `config`, which holds only fragment references.
Module `env` values and attributes can still hold secrets, so remove them as the list above says.

Write the copy with `add_machine_config_item`, one call per resource, starting with `sim-world`.
It doesn't take a `frame`, so set each resource's frame afterward with `update_machine_config_item` and a patch such as `{"frame": {"parent": "world"}}`.
Each call saves at once, validates registry models and resource references, and adds a missing module with its component.
Alternatively, `set_machine_config` replaces the new machine's whole config in one call, using the `revision` that `read_machine_config` returns for the new machine; it's experimental.

{{% /tab %}}
{{< /tabs >}}

The new machine's config lists every component and service name from the original, plus `sim-world`, and has no `fragments` array.
Check it on the **CONFIGURE** tab, or with `read_machine_config` on the new machine.
Obstacle components carry over, so the motion planner avoids the same shapes it does on the original.
To make the simulated arm collide with them too, and to add tables and objects the original's config doesn't describe, see [Build a simulated scene](/simulate/build-a-scene/).

## 4. Verify the copy {#verify-the-copy}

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
To compare them, read the original arm's joint positions and move the copy's arm to the same ones, then compare the arm's and the gripper's `pose_in_world` on both machines.
If they differ, see **End effector** and **Gripper TCP** in step 3.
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

1. On the machine's **CONFIGURE** tab, add the simulator's world component, named `sim-world`, as step 3 of this page does for a copy.
2. Click **JSON**.
3. For each fake arm, gripper, and camera, change `model` from `rdk:builtin:fake` to the simulated model in [Simulated and hardware models](/simulate/simulated-models/), and replace `attributes` with the simulated attributes.
   Keep each `name` and `frame`.
4. Click **Save**.

With the Viam MCP server, ask your MCP client something like:

> On my machine `<machine-name>`, add a `<simulator>` world named `sim-world`, and replace each fake arm, gripper, and camera with its simulated model, keeping each name and frame.

The client makes the change with `set_machine_config`, which replaces the whole config.
`update_machine_config_item` can't change a component's `model`.

Check the machine as step 4 of this page does, without the side-by-side comparison.

## Troubleshooting {#troubleshooting}

{{% expand "The copy won't start on the computer that runs the original machine" %}}

**Cause:** the copy and the original share one computer, as they often do for an arm on USB, and two things clash:

- The `viam-agent` install command writes the machine's credentials to `/etc/viam.json`, which holds one machine per computer, and offers to overwrite the original's.
- A machine whose config sets no `network` serves on port 8080, and only one machine on a computer can.

**Fix:** don't run the `viam-agent` install command for the copy.
On a Mac, follow the macOS steps in the new machine's setup wizard instead: they download the copy's credentials file and run `viam-server -config ~/Downloads/<file>`.
Then add a free port to the top level of the copy's JSON config, such as `"network": { "bind_address": ":8081" }`, and save.

{{% /expand %}}

## What's next {#whats-next}

- [Build a simulated scene](/simulate/build-a-scene/): add the tables, objects, and camera angles of your real cell to the copy.
- [Move a simulated machine to real hardware](/simulate/move-to-real-hardware/): take code you develop against the copy back to the real machine.
