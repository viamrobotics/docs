---
title: "Set up a simulation"
linkTitle: "Set up a simulation"
weight: 15
type: "docs"
layout: "docs"
description: "Run simulated hardware on a Viam machine, with MuJoCo on your own computer or Isaac Sim on a Viam cloud GPU."
capabilities: ["simulation", "machine-config", "billing"]
diataxis: how-to
date: "2026-12-01"
aliases:
  - "/simulate/mujoco/"
  - "/simulate/isaac-sim/"
  - "/set-up-a-machine/simulate/mujoco/"
  - "/set-up-a-machine/simulate/isaac-sim/"
  - "/set-up-a-machine/simulate-a-machine/"
---

Run simulated hardware on a Viam machine, and control it from the Viam app and your code as you would real hardware.

Viam supports two simulators: MuJoCo, which runs free on your own Mac or Linux computer, and NVIDIA Isaac Sim, which renders realistic camera images on a Viam cloud GPU, which counts toward your organization's usage by the minute.
To choose between them, see [Choose a simulator](/simulate/#choose-a-simulator).

You set up either one the same way: create a machine, add the simulator's world, your hardware, and a camera to its config, start the simulation, and check it from the Viam app or your code.
The steps apply to any hardware the simulators model.
The example on this page builds a UFactory Lite6 arm with its gripper and a camera, the same cell in both simulators, so you can compare them side by side.

To run Isaac Sim on your own NVIDIA GPU instead of in the cloud, see the machine requirements and automatic setup in the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim).

## Prerequisites {#prerequisites}

{{< tabs >}}
{{% tab name="MuJoCo on your computer" %}}

- An Apple Silicon Mac or a Linux x86_64 computer, with about 250MB of free disk.
  The MuJoCo module is built for these two platforms only.

{{% /tab %}}
{{% tab name="Isaac Sim in the Viam cloud" %}}

- A Viam account and an organization you can create machines in.

{{% /tab %}}
{{< /tabs >}}

If using a coding agent:

- The [Viam MCP server](/reference/mcp/) connected to the agent, and the [Viam CLI](/cli/overview/#install) installed where it runs.

With a coding agent or a script, you can skip the Viam app steps:

- Add the [complete configuration](#the-complete-configuration) in one change, or add components one at a time with the Viam MCP server's `add_machine_config_item` tool, which also adds the simulator's module.
  `add_machine_config_item` takes no frame, so set each component's frame after adding it, with `set_machine_config_properties` and the path `components.<name>.frame`.
- For MuJoCo, the module's [Claude Code plugin](https://github.com/viam-labs/viam-mujoco-sim) builds a cell from a description, then runs a pick-and-place task in it until the task works.

## 1. Create a machine {#create-a-machine}

{{< tabs >}}
{{% tab name="MuJoCo on your computer" %}}

Create a new machine in the [Viam app](https://app.viam.com) and install `viam-server` on your computer.
See [Set up your first machine](/set-up-a-machine/first-machine/) for the Viam app, or [Set up a machine with the CLI](/set-up-a-machine/with-cli/) from a shell.
The install command needs `sudo`, so a coding agent following these steps may need to ask you to run it.

In the machine's setup wizard, don't choose **No hardware yet • Simulate it**: that option starts an Isaac Sim simulation on a Viam cloud GPU, which counts toward your organization's usage by the minute.

**Done when:** the machine shows as live in the Viam app.

{{% /tab %}}
{{% tab name="Isaac Sim in the Viam cloud" %}}

Create a new machine in the [Viam app](https://app.viam.com).
Don't install anything: Viam runs `viam-server` for you when you start the simulation in step 5.

{{< alert title="Tip" color="tip" >}}
Don't start the simulation until you've finished the config, to save GPU time.
If the setup wizard opens, close it without choosing **No hardware yet • Simulate it**.
{{< /alert >}}

**Done when:** the machine exists, and its **CONFIGURE** tab shows the **Set up your machine** banner.

{{% /tab %}}
{{< /tabs >}}

## 2. Add the simulator's world {#add-the-world}

The world component owns the simulated scene and steps the physics.
A machine has one world, and every other simulated component names it, so add it first.

1. On your machine's **CONFIGURE** tab, click **+**, then select **Blocks**.
2. Search for your simulator's module, `mujoco-sim` or `isaac-sim`, and click the **world** result by `viam-labs`.
   Click **Add to machine**.
3. Name the component `sim-world` and click **Add to machine**.
   The Viam app also adds the simulator's module to your machine's config.
   **Isaac Sim only:** this page needs version 0.0.7 or later of the Isaac Sim module.
   If your config pins an earlier version, find the `viam-labs_isaac-sim` module on the **CONFIGURE** tab and set its version to `latest`.
4. Leave the attributes empty.
   Every world attribute is optional; the defaults give you a floor and lighting.
5. Click **Save**.

On your computer, `viam-server` downloads the MuJoCo module and runs its first-run script, which installs MuJoCo and the module's other Python dependencies, about 250MB in all, and the [uv](https://docs.astral.sh/uv/) Python package manager if it's missing.
On Linux, the script also installs `libegl1` if it's missing, so cameras can render on the GPU.
In the Viam cloud, nothing runs yet: you're editing the machine's saved config, which the simulation loads when you start it.

## 3. Add simulated hardware {#add-simulated-hardware}

Add a simulated model for each piece of hardware your robot has.
For example, a pick-and-place cell might have an arm, the gripper on its end, and a wrist camera; a mobile robot might have a wheeled base and a LIDAR.
Each one names the world in its `world` attribute and is placed by its frame, in millimeters from the world origin.

### Find a model for your hardware {#find-a-model-for-your-hardware}

Each simulator module includes models for common component types, such as arms, grippers, cameras, and bases.
A model's `asset` attribute picks which bundled robot it loads.

- To list a module's models, search for `mujoco-sim` or `isaac-sim` in **+** > **Blocks** on the **CONFIGURE** tab.
- To list the robots each model bundles, and every attribute, see the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) or the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim).
- To simulate hardware you already have on a Viam machine, see [Choose a simulated model for each piece of hardware](/simulate/simulate-an-existing-machine/#choose-a-simulated-model-for-each-piece-of-hardware).

If your hardware isn't bundled:

- **Hardware with a model file**, such as an arm, a gripper, or a mobile base with a URDF from its vendor: package the file and point the simulated model at it.
  See [Simulate hardware the simulator doesn't include](/simulate/add-a-robot-model/).
- **Hardware with no simulated model**, such as a motor or a sensor the simulator doesn't model: add it as a `rdk:builtin:fake` component with no attributes, so your code can still call it.
  Each component API has a fake model, such as the [fake motor](/reference/components/motor/fake/) and the [fake sensor](/reference/components/sensor/fake/).

### Example: Add a UFactory Lite6 arm and gripper {#add-the-arm-and-gripper}

This example adds a UFactory Lite6 arm and its gripper, which both simulators include.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

1. On the **CONFIGURE** tab, click **+**, then select **Blocks**.
2. Search for `mujoco-sim` and click the **mujoco-sim/arm** result, by `viam-labs`.
   Click **Add to machine**.
3. Name the component `pick-arm` and click **Add to machine**.
4. In the arm's attributes, enter:

   ```json
   {
     "world": "sim-world",
     "asset": "lite6",
     "max_joint_deg_s": 30
   }
   ```

5. Find the **Frame** section on the arm's card and click **Set defaults**.
6. Click **+**, select **Blocks**, search for `mujoco-sim`, and click the **mujoco-sim/gripper** result.
   Click **Add to machine**, name the component `pick-gripper`, and click **Add to machine** again.
7. In the gripper's attributes, enter:

   ```json
   {
     "world": "sim-world",
     "mount": "pick-arm",
     "sensorless": true
   }
   ```

8. Find the **Frame** section on the gripper's card and click **Set defaults**.
   The section opens in **Builder** mode; click **JSON** to switch to the JSON editor.
   Replace the whole frame with:

   ```json
   {
     "parent": "pick-arm",
     "translation": { "x": 0, "y": 0, "z": 81.1 },
     "orientation": {
       "type": "ov_degrees",
       "value": { "x": 0, "y": 0, "z": 1, "th": 0 }
     }
   }
   ```

9. Click **Save**.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

1. On the **CONFIGURE** tab, click **+**, then select **Blocks**.
2. Search for `isaac-sim` and click the **isaac-sim/arm** result, by `viam-labs`.
   Click **Add to machine**.
3. Name the component `pick-arm` and click **Add to machine**.
4. In the arm's attributes, enter:

   ```json
   {
     "world": "sim-world",
     "asset": "lite6",
     "max_joint_deg_s": 30
   }
   ```

5. Find the **Frame** section on the arm's card and click **Set defaults**.
6. Click **+**, select **Blocks**, search for `isaac-sim`, and click the **isaac-sim/gripper** result, by `viam-labs`.
   Click **Add to machine**, name the component `pick-gripper`, and click **Add to machine** again.
7. In the gripper's attributes, enter:

   ```json
   {
     "world": "sim-world",
     "arm": "pick-arm",
     "asset": "lite6_gripper",
     "sensorless": true
   }
   ```

8. Find the **Frame** section on the gripper's card and click **Set defaults**.
   The section opens in **Builder** mode; click **JSON** to switch to the JSON editor.
   Replace the whole frame with:

   ```json
   {
     "parent": "pick-arm",
     "translation": { "x": 0, "y": 0, "z": 83.6 },
     "orientation": {
       "type": "ov_degrees",
       "value": { "x": 0, "y": 0, "z": 1, "th": 0 }
     }
   }
   ```

9. Click **Save**.

{{% /tab %}}
{{< /tabs >}}

This config sets:

- **`pick-arm`**: the bundled Lite6 arm.
  Its default frame, with parent `world` and no translation or rotation, stands it at the world origin.
  `max_joint_deg_s` limits each joint to 30 degrees per second, so you can watch it move.
- **`pick-gripper`**: the Lite6's own gripper, on `pick-arm`.
  `sensorless` makes it report whether it's holding something the way the real Lite6 gripper does, from its last command rather than from contact.
  Its frame's `z` puts the motion planner's tool point at the center of the fingertips: it's the distance from the arm's flange, where the gripper mounts, to that point, which differs slightly between the two simulators' gripper models.
  For another bundled gripper, use its value from the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim): 155.8 mm for the Robotiq 2F-85 on a UR5e, or 130 mm for the Robotiq ePick.
  For a gripper of your own, use the TCP (tool center point) offset from the vendor's datasheet, or measure from the mounting face to the fingertip center.

The arm starts in a pose set by the simulator, and returns there when you send the world the `{"command": "reset"}` DoCommand.
A real arm stays wherever it last stopped instead, so start your programs by moving the arm to a known pose rather than relying on where it starts.

## 4. Add a scene camera {#add-a-scene-camera}

A scene camera renders the simulated scene from a fixed viewpoint.
It's how you see the simulation in the Viam app, and it's what vision services and data capture read from, so add one even if your real cell has no camera in that spot.
If your real robot has cameras, add a simulated camera for each of them as well, placed where the real one sits.

1. On the **CONFIGURE** tab, click **+**, select **Blocks**, search for your simulator's module, and click its **camera** result by `viam-labs`.
   Click **Add to machine**, name the component `scene-cam`, and click **Add to machine** again.
2. In the camera's attributes, enter:

   ```json
   {
     "world": "sim-world"
   }
   ```

3. Find the **Frame** section on the camera's card and click **Set defaults**.
   Click **JSON**, and replace the whole frame with:

   ```json
   {
     "parent": "world",
     "translation": { "x": 1200, "y": 1200, "z": 1000 },
     "orientation": {
       "type": "ov_degrees",
       "value": { "x": -0.522, "y": -0.696, "z": -0.493, "th": -90 }
     }
   }
   ```

4. Click **Save**.

`scene-cam` sits 1.2 meters along both the x and y axes from the arm, and 1 meter up, aimed at a point 300 mm in front of the arm and 150 mm up, where the arm works.

### Aim the camera {#aim-the-camera}

Both simulators read a fixed camera's frame as Viam cameras do, with +Z out of the lens and +Y down.
Isaac Sim module versions before 0.0.7 read it in Isaac's camera axes instead, with +X out of the lens and +Z up, so on those versions this frame points the camera away from the arm.
To place a camera for your own cell, choose its frame values this way:

- **`translation`**: where the camera sits, in millimeters from the world origin, which is the arm's base here.
  Put it far enough back to see the whole work area; at a 60-degree vertical field of view, a camera 2 meters away sees an area about 2.3 meters tall.
- **`orientation` `x`, `y`, `z`**: the direction the lens points, from the camera toward what it looks at.
  Subtract the camera's position from the point to look at, and divide by the result's length.
  Here, the point (300, 0, 150) minus the position (1200, 1200, 1000) is (-900, -1200, -850), which divides by its length of about 1724 to give (-0.522, -0.696, -0.493).
- **`orientation` `th`**: the camera's roll about that direction, in degrees.
  A `th` of -90 keeps this camera's image level.
  If your image comes out tilted or upside down, change `th` in steps of 90 until it's level.

Both modules also accept a `target` attribute that aims a camera at a point, in meters, but aim a fixed camera with its frame's orientation instead.
In MuJoCo, the frame system doesn't know about `target`, so the camera's point clouds appear rotated on the **3D SCENE** tab and in anything else that places them by the camera's frame, such as obstacle detection.
In Isaac Sim, `target` is a legacy field that the module rejects alongside a frame pose.

## Example: The complete configuration {#the-complete-configuration}

This is the same example cell that steps 2 to 4 add: the world, the Lite6 arm and gripper, and `scene-cam`.
If you followed those steps, your config already has these entries, so skip ahead to [start the simulation](#start-the-simulation).
To add them in one change instead, for example from a script or a coding agent, save the entries for your simulator as `sim-cell.json`:

{{< tabs >}}
{{% tab name="MuJoCo" %}}

```json
{
  "components": [
    {
      "name": "sim-world",
      "api": "rdk:component:generic",
      "model": "viam-labs:mujoco-sim:world",
      "attributes": {}
    },
    {
      "name": "pick-arm",
      "api": "rdk:component:arm",
      "model": "viam-labs:mujoco-sim:arm",
      "frame": { "parent": "world" },
      "attributes": {
        "world": "sim-world",
        "asset": "lite6",
        "max_joint_deg_s": 30
      }
    },
    {
      "name": "pick-gripper",
      "api": "rdk:component:gripper",
      "model": "viam-labs:mujoco-sim:gripper",
      "frame": {
        "parent": "pick-arm",
        "translation": { "x": 0, "y": 0, "z": 81.1 }
      },
      "attributes": {
        "world": "sim-world",
        "mount": "pick-arm",
        "sensorless": true
      }
    },
    {
      "name": "scene-cam",
      "api": "rdk:component:camera",
      "model": "viam-labs:mujoco-sim:camera",
      "frame": {
        "parent": "world",
        "translation": { "x": 1200, "y": 1200, "z": 1000 },
        "orientation": {
          "type": "ov_degrees",
          "value": { "x": -0.522, "y": -0.696, "z": -0.493, "th": -90 }
        }
      },
      "attributes": {
        "world": "sim-world"
      }
    }
  ],
  "modules": [
    {
      "type": "registry",
      "name": "viam-labs_mujoco-sim",
      "module_id": "viam-labs:mujoco-sim",
      "version": "latest"
    }
  ]
}
```

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

```json
{
  "components": [
    {
      "name": "sim-world",
      "api": "rdk:component:generic",
      "model": "viam-labs:isaac-sim:world",
      "attributes": {}
    },
    {
      "name": "pick-arm",
      "api": "rdk:component:arm",
      "model": "viam-labs:isaac-sim:arm",
      "frame": { "parent": "world" },
      "attributes": {
        "world": "sim-world",
        "asset": "lite6",
        "max_joint_deg_s": 30
      }
    },
    {
      "name": "pick-gripper",
      "api": "rdk:component:gripper",
      "model": "viam-labs:isaac-sim:gripper",
      "frame": {
        "parent": "pick-arm",
        "translation": { "x": 0, "y": 0, "z": 83.6 }
      },
      "attributes": {
        "world": "sim-world",
        "arm": "pick-arm",
        "asset": "lite6_gripper",
        "sensorless": true
      }
    },
    {
      "name": "scene-cam",
      "api": "rdk:component:camera",
      "model": "viam-labs:isaac-sim:camera",
      "frame": {
        "parent": "world",
        "translation": { "x": 1200, "y": 1200, "z": 1000 },
        "orientation": {
          "type": "ov_degrees",
          "value": { "x": -0.522, "y": -0.696, "z": -0.493, "th": -90 }
        }
      },
      "attributes": {
        "world": "sim-world"
      }
    }
  ],
  "modules": [
    {
      "type": "registry",
      "name": "viam-labs_isaac-sim",
      "module_id": "viam-labs:isaac-sim",
      "version": "latest"
    }
  ]
}
```

{{% /tab %}}
{{< /tabs >}}

Then add its entries to the part's existing `components` and `modules`:

{{< tabs >}}
{{% tab name="Viam app" %}}

On the **CONFIGURE** tab, switch to **JSON** mode, add each entry to its array, and click **Save**.

{{% /tab %}}
{{% tab name="MCP server" %}}

Your MCP client can read the part's config with `read_machine_config`, add the entries, and save it with `set_machine_config`.
`set_machine_config` replaces the whole config, and refuses the change if the config changed since it was read.

{{% /tab %}}
{{% tab name="Python SDK" %}}

```python
import asyncio
import json

from viam.app.viam_client import ViamClient
from viam.rpc.dial import DialOptions

PART_ID = "<part-id>"


async def main():
    opts = DialOptions.with_api_key(api_key="<api-key>", api_key_id="<api-key-id>")
    viam_client = await ViamClient.create_from_dial_options(opts)
    app = viam_client.app_client

    part = await app.get_robot_part(robot_part_id=PART_ID)
    config = dict(part.robot_config or {})
    with open("sim-cell.json") as f:
        cell = json.load(f)
    for key in ("components", "modules"):
        config[key] = list(config.get(key, [])) + cell[key]

    await app.update_robot_part(
        robot_part_id=PART_ID, name=part.name, robot_config=config
    )
    viam_client.close()


asyncio.run(main())
```

`update_robot_part` replaces the part's whole config, so the script reads the current config and adds the cell's entries to it.

{{% /tab %}}
{{< /tabs >}}

The CLI can't add these entries for you: `viam machines part add-resource` adds a component without its frame or the module that provides it, and `viam resource update` sets only attributes.

## 5. Start the simulation (Isaac Sim only) {#start-the-simulation}

With MuJoCo on your computer, skip to [Wait for the world](#wait-for-the-world): `viam-server` is already running, and the world started when you saved the config.

With Isaac Sim in the Viam cloud, start the simulation once the config is done.
Once started, it counts toward your organization's usage by the minute, after any monthly cloud credit, so decide on it yourself even when a coding agent does the rest of the setup.

1. On the machine's **CONFIGURE** tab, in the **Set up your machine** banner, click **Simulate**.
2. Read the notes about usage and limits, then click **Start simulation**.
   The notes show your organization's per-minute rate.

Viam starts a container on a GPU-enabled machine that runs `viam-server` as your machine's part, from its saved config, with Isaac Sim already installed.
The wizard shows two statuses: **Simulation container** and `viam-server`.
Most simulations are ready in a few minutes.
When many simulations start at once, waiting for a GPU can take 10 to 20 minutes, and Viam keeps trying for up to an hour.
You can leave the page: if the container takes longer than a warm start, Viam emails you when it's up.
When `viam-server` comes online, the machine shows as live.
If a simulation is already running for the machine, the wizard offers **View running simulation** instead of starting a second one.

A coding agent starts a simulation with the Viam MCP server's `start_simulation` tool, which doesn't ask for confirmation, so approve the start before the agent calls it.
The per-minute rate appears only in the Viam app's start dialog: the MCP server's simulation tools don't return it, so check it there before you approve.
The CLI and the SDKs have no command to start one.

Before the first start, `read_machine_config` can show `failed to parse platform ""` in the Isaac Sim module's status, because no computer runs the part yet.
It clears when the simulation starts.

## 6. Wait for the world {#wait-for-the-world}

The other simulated components wait for the world to start the simulator.
Until it's ready, their cards on the **CONTROL** tab may show errors.
On the machine's **LOGS** tab, look for:

- **MuJoCo:** `first run script succeeded`, the first time the module starts.
  The world and the other components start right after it, and later starts take seconds.
  While the script runs, `viam-server` logs each line of its install progress as a warning that says `got stderr`; this is normal.
- **Isaac Sim:** `booting isaac sim` from the module.
  While Isaac Sim boots, `viam-server` logs `Waiting for resource to complete (re)configuration` warnings for `sim-world`; this is normal.
  The world is ready when an `rdk.activity` line shows `"activity": "resource_construct"` and `"event": "complete"` for `sim-world`.
  The first boot can take several minutes while Isaac Sim builds its caches.

To check from a shell instead, search the logs for `first run script succeeded` (MuJoCo) or `sim-world` (Isaac Sim):

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine=<machine-id> --keyword="<log-line>"
```

You can also check that the world is ready by calling a component, as in [Verify the cell](#verify-the-cell): once the arm returns its joint positions, the world is running.

## 7. Verify the cell {#verify-the-cell}

The cell is the same in both simulators, so these checks work for either.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On the **CONTROL** tab, open the `scene-cam` card and turn on its stream.
   The image shows the arm standing on the ground, with the gripper's fingers at its end.

   {{<imgproc src="/simulate/mujoco-scene-cam.png" resize="640x" declaredimensions=true alt="The scene-cam stream on the camera's card in MuJoCo: a white UFactory Lite6 arm with its two-finger gripper, standing on a gray floor and casting a shadow." style="max-width:500px" class="imgzoom shadow">}}

   In Isaac Sim, the same view shows the arm on a blue grid floor:

   {{<imgproc src="/simulate/isaac-scene-cam.png" resize="640x" declaredimensions=true alt="The scene-cam image in Isaac Sim: the same white UFactory Lite6 arm with its gripper, from the same viewpoint, standing on a blue floor with a white grid." style="max-width:500px" class="imgzoom shadow">}}

2. Open the **3D SCENE** tab.
   The arm appears at the origin, with the gripper on its end, and `scene-cam`'s frame appears where the camera sits.
   In MuJoCo, the camera's point cloud also covers the floor and the arm in the area the camera sees:

   {{<imgproc src="/simulate/mujoco-3d-scene.png" resize="640x" declaredimensions=true alt="The 3D SCENE tab: the Lite6 arm at the origin of the grid, the scene-cam frustum drawn in blue from the camera's position, and the camera's point cloud covering the floor and the arm." style="max-width:500px" class="imgzoom shadow">}}

   In Isaac Sim, the camera serves a point cloud only with depth turned on.
   To see one:

   1. On the **CONFIGURE** tab, add `"depth": true` to `scene-cam`'s attributes, and click **Save**.
   1. Restart the module: find the Isaac Sim module, open its **...** menu, and click **Restart**.
      The camera can't turn on depth while the module runs, so until you restart it, `scene-cam` reports `requires a module restart to change: depth` and serves no images.
   1. When the module is running again, on the **3D SCENE** tab, open **Settings**, select **Cameras**, and check that `scene-cam` is turned on under **Enabled cameras**.
      If you opened the scene while the camera had no depth, the scene turned its point cloud off, and it keeps that setting in your browser after a reload.

3. On the **CONTROL** tab, open the `pick-arm` card and change the first joint's position by 30 degrees.
   The arm turns about its base in the camera stream.
4. Open the `pick-gripper` card, click **Grab** to close the fingers, then click **Open** to open them.
   The fingers are only a few pixels wide in the stream, so check that each click completes without an error.

{{< alert title="Tip" color="tip" >}}
To keep the camera stream in view while you move the arm, click **Add to quick test** in the header of the camera card's **Control** section.
The stream then stays in the **Quick test** tray at the bottom of the machine page, on every tab.
For more, see [Configure hardware](/hardware/configure-hardware/).
{{< /alert >}}

{{% /tab %}}
{{% tab name="CLI" %}}

Call each component's API, with the part ID from `viam machines part list --machine=<machine-id>`.

1. Read the arm's joint positions, in degrees:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part run --part=<part-id> --component=pick-arm --method=GetJointPositions
   ```

   The Lite6 returns six values.

2. Move the first joint 30 degrees.
   Pass all six values from step 1, with 30 added to the first:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part run --part=<part-id> --component=pick-arm --method=MoveToJointPositions \
     --data='{"positions": {"values": [<j1 + 30>, <j2>, <j3>, <j4>, <j5>, <j6>]}}'
   ```

3. Read the joint positions again.
   The first value is 30 degrees greater than in step 1.
4. Close the gripper, then open it:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part run --part=<part-id> --component=pick-gripper --method=Grab
   viam machines part run --part=<part-id> --component=pick-gripper --method=Open
   ```

5. Get an image from the camera:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part run --part=<part-id> --component=scene-cam --method=GetImages
   ```

   Each image's `image` field is base64-encoded.
   Decode it to a file and open it: it shows the arm turned about its base.

{{% /tab %}}
{{% tab name="MCP server" %}}

Your MCP client can run these checks from a prompt such as:

> On my machine `<machine-name>`, read `pick-arm`'s joint positions, move its first joint 30 degrees, read them again, close and open `pick-gripper`, and show me an image from `scene-cam`.

The client reads with `read_machine_api` and changes the machine with `call_machine_api`, naming each component in `resource_name`:

1. `GetJointPositions` on `pick-arm` returns six values, in degrees.
2. `MoveToJointPositions` on `pick-arm`, with `{"positions": {"values": [...]}}` holding all six values and 30 added to the first, moves the arm.
   A second `GetJointPositions` returns a first value 30 degrees greater.
3. `Grab`, then `Open`, on `pick-gripper` close and open the fingers.
4. `GetImages` on `scene-cam` returns the camera's image attached to the result, showing the arm turned about its base.

{{% /tab %}}
{{< /tabs >}}

A simulated gripper's grab can report success even when the fingers close on nothing, so don't use it to check for an object.

If all the checks pass, the simulation is running and responds to the same component APIs as real hardware.

### Watch the simulation in Isaac Sim's own viewer {#watch-in-the-isaac-sim-viewer}

The scene camera shows one view of the simulation.
If you run Isaac Sim on your own GPU, you can also open the simulator's interactive viewport from another computer:

1. On the computer you want to watch from, install NVIDIA's [Isaac Sim WebRTC Streaming Client](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/manual_livestream_clients.html).
2. Make sure that computer can reach TCP port 49100 and UDP port 47998 on the computer that runs the simulation.
3. In the client, enter the IP address of the computer that runs the simulation, with no port.

Two attributes of the `sim-world` component control the viewport, and both are `true` by default:

- `livestream` streams the viewport to the client.
  It applies only while `headless` is `true`.
- `headless` runs Isaac Sim without a window on its own computer.
  To see the simulator in a window there instead, set `headless` to `false`; the computer needs a display.

If the computer has more than one network interface, set `livestream_public_ip` on `sim-world` to the IP address the client connects to.

A simulation in the Viam cloud doesn't expose these ports, so watch it through the scene camera.

## 8. Build out the scene {#build-out-the-scene}

The cell now has hardware and a camera on an empty floor.
To make it match your real workcell, add what isn't hardware:

- **Objects the arm picks up or pushes**, such as blocks or parcels.
  These are props in the world's attributes.
  They exist only in the simulation: on the real machine, they're real objects that your code finds at runtime, for example with a vision service.
- **Fixed things the arm must avoid**, such as a table, a bin, or a wall.
  The motion planner avoids only what's in the frame system, and props aren't, so each of these needs an obstacle there too.
  Add it as the simulator's `obstacle` component, which the simulation and the planner both use.
  A real machine needs these obstacles too, as [obstacle components](/motion-planning/obstacles/configure-workspace-obstacles/) in its config.

Props don't appear on the **3D SCENE** tab on their own.
To see them there, [add a world state store service](/simulate/build-a-scene/#show-props-on-the-3d-scene-tab).
The 3D scene draws what's in the store, but the motion planner never reads it.

MuJoCo applies a scene change when you save it.
Isaac Sim applies changes to the world, or to where a component spawns, only after the module restarts, which takes minutes and, in the cloud, counts toward your organization's usage.
See [Reload the scene after you edit it](/simulate/build-a-scene/#reload-the-scene-after-you-edit-it).

[Build a simulated scene](/simulate/build-a-scene/) covers each task for both simulators:

- [Add obstacles](/simulate/build-a-scene/#add-obstacles) to avoid and [props](/simulate/build-a-scene/#add-props) to pick up.
- [Place a component](/simulate/build-a-scene/#place-a-component) where it sits in your cell.
- [Import a scene from the 3D SCENE tab](/simulate/build-a-scene/#import-a-scene-from-the-3d-scene-tab) (MuJoCo).
- [Set lighting and textures](/simulate/build-a-scene/#set-lighting-and-textures), or [start from an example cell](/simulate/build-a-scene/#start-from-an-example-cell).
- [Move objects back to their starting poses](/simulate/build-a-scene/#move-objects-back-to-their-starting-poses) between test runs.

## 9. Manage the simulation {#manage-the-simulation}

With MuJoCo on your computer, the simulation runs as long as `viam-server` runs the module, and costs nothing to leave running.

**Isaac Sim in the Viam cloud only:** a cloud simulation keeps running, and counting toward your organization's usage, until you stop it or it sits idle for an hour in which no component moves.
A lifetime limit doesn't always apply, so stop a simulation when you're done with it.

- **Check its status:** on the machine's page, open the status menu at the top.
  It shows the simulation's state, such as **Simulation provisioning**, **Simulation starting up**, **Simulation started**, or **Simulation terminated**, and why a stopped simulation stopped.
- **Stop it:** on the machine's page, click **Stop sim**.
  The status changes to **Simulation terminated**, and the simulation stops counting toward usage.
  On a machine with more than one simulated part, the button is **Stop all sims**; to stop one part, use **Stop sim** in that part's actions menu.
  Deleting the machine also ends its simulation.
- **Restart it:** after a simulation stops, click **Restart sim** on the machine's page.
  The simulation starts again from the machine's saved config, and counts toward your organization's usage by the minute again.
  As with the first start, approve a restart yourself before a coding agent makes one with the MCP server's `start_simulation`.

You can also check, start, and stop a simulation from the Config AI assistant or the Viam MCP server.
See the simulation tools in [MCP server](/reference/mcp/#simulation-tools).

## Troubleshooting {#troubleshooting}

{{% expand "Isaac Sim: the simulation fails to start" %}}

The wizard shows **Couldn't start the simulation** with the reason, and a **Try again** button.
Common reasons:

- No GPU capacity is available right now, or no GPU-enabled machine was found within an hour.
  Click **Try again** in a few minutes.
- Your organization has reached its limit of active simulations.
  Stop a simulation on another machine, then try again.

{{% /expand %}}

{{% expand "Isaac Sim: the simulation stopped on its own" %}}

A cloud simulation stops automatically after an hour in which no component moves, to stop that usage.
It can also be shut down by its cloud host, for example after a maximum run time.
The status menu says which happened.
Click **Restart sim** to start it again.

{{% /expand %}}

{{% expand "Isaac Sim: the world doesn't become ready" %}}

If the logs show `isaac sim did not boot within`, Isaac Sim took longer to boot than the world allows.
Raise `boot_timeout_sec` on the world component; it defaults to 300 seconds.

{{% /expand %}}

{{% expand "MuJoCo on Linux: the camera shows no image" %}}

**Cause:** the MuJoCo module's first-run script couldn't install `libegl1`, which cameras need to render.
It installs the package only when `viam-server` runs as root or the user has passwordless `sudo`.
The **LOGS** tab shows `libEGL.so.1 missing and no root or passwordless sudo; cameras will not render` or `libegl1 install failed; cameras will not render`.

**Fix:** install the package yourself, then restart `viam-server`:

```sh {class="command-line" data-prompt="$"}
sudo apt-get install -y libegl1
```

{{% /expand %}}

{{% expand "MuJoCo: the module fails to start when another machine runs on the same computer" %}}

**Cause:** every `viam-server` on a computer keeps its modules in the same directory, `~/.viam/packages`, unless told otherwise.
Each time a `viam-server` applies a config change, it deletes the modules its own config doesn't use, including ones another machine is running.
It also deletes a module's files before installing it again.
The **LOGS** tab shows `failed to unzip archive`, a Python `ModuleNotFoundError` from the module, or `not registered` errors for the simulated models.

**Fix:** don't run the `viam-agent` install command for the new machine.
It writes its credentials to `/etc/viam.json`, which holds one machine per computer, and offers to overwrite the other machine's.
Instead, start each `viam-server` on the computer with its own [`VIAM_HOME`](/reference/viam-server/#environment-variables) directory, so each machine keeps its own copy of its modules:

```sh {class="command-line" data-prompt="$"}
VIAM_HOME=$HOME/.viam-<machine-name> viam-server -config <path-to-machine-config>.json
```

The first start downloads the module again into that directory.

To get the machine config file for a new machine:

- **In the Viam app:** follow the macOS steps in the machine's setup wizard, which download the file to `~/Downloads`.
- **From a shell:** create an API key for the machine with `viam machines api-key create --machine-id=<machine-id>`, then download the file with it:

  ```sh {class="command-line" data-prompt="$"}
  curl -fsSL -H "key_id:<key-id>" -H "key:<key>" "https://app.viam.com/api/json1/config?id=<part-id>&client=true" -o <path-to-machine-config>.json
  ```

Only one `viam-server` on a computer can serve on the default port, 8080.
If the new one exits with `listen tcp :8080: bind: address already in use`, add a free port to the top level of the new machine's JSON config, such as `"network": { "bind_address": ":8081" }`, and save.

{{% /expand %}}

## What's next {#whats-next}

With the simulation running, build on it as you would on a real machine:

- [Build a simulated scene](/simulate/build-a-scene/): add objects and cameras, make the scene match your real cell, and reload the scene after you change it.
- [Motion planning](/motion-planning/): plan collision-free arm moves with the motion service, starting with [Move your first arm](/motion-planning/quickstarts/first-arm/).
- [Computer vision](/vision/): detect and classify objects in the scene camera's images.
- [Manage data](/data/): capture images and readings from the simulated components and sync them to the cloud.
- [Train and deploy ML models](/train/): train a model on the images you capture from the simulation.
- [Build and deploy modules](/build-modules/): write the logic that runs your robot's task, and test it against the simulation.
