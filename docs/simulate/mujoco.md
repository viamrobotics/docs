---
title: "Run a MuJoCo simulation on your computer"
linkTitle: "MuJoCo on your computer"
weight: 20
type: "docs"
layout: "docs"
description: "Run the MuJoCo simulator module on your own Mac or Linux computer to build and test a robot cell at no cost."
capabilities: ["simulation", "machine-config"]
diataxis: how-to
date: "2026-11-24"
aliases:
  - "/set-up-a-machine/simulate/mujoco/"
---

Run a simulated arm, gripper, and camera in MuJoCo on your own computer, and control them from the Viam app and your code as you would real hardware.
MuJoCo runs on your computer's CPU, so the simulation costs nothing.
To learn how a simulated machine works and how MuJoCo compares with Isaac Sim, see [Simulate a machine](/simulate/).

To have Claude Code build a cell from a description instead, and run a pick-and-place task in it until the task works, install the module's [Claude Code plugin](https://github.com/viam-labs/viam-mujoco-sim#build-a-cell-with-an-agent).

## Prerequisites {#prerequisites}

- An Apple Silicon Mac or a Linux x86_64 computer, with about 250MB of free disk.
  The MuJoCo module is built for these two platforms only.
  The first time the module starts, it downloads MuJoCo and its other Python dependencies onto this computer, and installs the [uv](https://docs.astral.sh/uv/) Python package manager if it's missing.
- `viam-server` installed on that computer as a Viam machine, online in the Viam app.
  See [Set up your first machine](/set-up-a-machine/first-machine/), or [Set up a machine with the CLI](/set-up-a-machine/with-cli/) from a shell.
  A coding agent running on the same computer can follow the CLI page, but the install command needs `sudo`, so the agent may need to ask you to run it.

  {{< alert title="Don't click Simulate it" color="note" >}}
  MuJoCo runs on your own computer, not in the Viam cloud.
  In the machine's setup wizard, don't choose **No hardware yet • Simulate it**: that option starts an Isaac Sim simulation on a Viam cloud GPU, billed per minute.
  Follow the wizard's steps to install `viam-server` on your computer instead.
  {{< /alert >}}

- If a coding agent does any of the setup, the [Viam MCP server](/reference/mcp/) connected to the agent, and the [Viam CLI](/cli/overview/#install) installed where it runs.

## 1. Add the MuJoCo world {#add-the-mujoco-world}

The world component owns the MuJoCo scene and runs the simulation.
Every other simulated component names it, so add it first.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On your machine's **CONFIGURE** tab, click **+**, then select **Blocks**.
2. Search for `mujoco-sim` and click the **mujoco-sim/world** result, by `viam-labs`.
   Click **Add to machine**.
3. Name the component `sim-world` and click **Add to machine**.
   The Viam app also adds the `viam-labs:mujoco-sim` module to your machine's config.
4. Leave the attributes empty.
   Every world attribute is optional; the defaults give you a floor and lighting.
5. Click **Save**.

{{% /tab %}}
{{% tab name="MCP server" %}}

With the [Viam MCP server](/reference/mcp/) connected, ask your MCP client something like:

> On my machine `<machine-name>`, add a generic component named `sim-world` with the model `viam-labs:mujoco-sim:world` from the `viam-labs:mujoco-sim` module, with no attributes.

The client calls the `add_machine_config_item` tool, which saves the change right away and adds the `viam-labs:mujoco-sim` module along with the component.

{{% /tab %}}
{{< /tabs >}}

`viam-server` downloads the module and runs its first-run script, which installs MuJoCo and the module's other Python dependencies, about 250MB in all.
On Linux, the script also installs `libegl1` if it's missing, so cameras can render on the GPU.
The first start takes longer than later ones.

## 2. Add simulated hardware {#add-simulated-hardware}

Add a simulated model for each piece of hardware your robot has.
Each one names the world in its `world` attribute and is placed by its frame, in millimeters.
This example adds a UFactory Lite6 arm and its gripper.

{{< tabs >}}
{{% tab name="Viam app" %}}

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
   The default frame, with parent `world` and no translation or rotation, stands the arm at the world origin.
6. Click **+**, select **Blocks**, search for `mujoco-sim`, and click the **mujoco-sim/gripper** result.
   Click **Add to machine**, name the component `pick-gripper`, and click **Add to machine** again.
7. In the gripper's attributes, enter:

   ```json
   {
     "world": "sim-world",
     "mount": "pick-arm"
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

   Only `parent` and `z` change from the defaults; the orientation stays as it is.

9. Click **Save**.

{{% /tab %}}
{{% tab name="MCP server" %}}

Ask your MCP client something like:

> On my machine `<machine-name>`, add two components from the `viam-labs:mujoco-sim` module:
>
> - An arm named `pick-arm` with the model `viam-labs:mujoco-sim:arm`, the attributes `{"world": "sim-world", "asset": "lite6", "max_joint_deg_s": 30}`, and a frame with parent `world`.
> - A gripper named `pick-gripper` with the model `viam-labs:mujoco-sim:gripper`, the attributes `{"world": "sim-world", "mount": "pick-arm"}`, and a frame with parent `pick-arm` and translation `{"x": 0, "y": 0, "z": 81.1}`.

The client adds each component with `add_machine_config_item`, then sets its frame with `update_machine_config_item`.

{{% /tab %}}
{{< /tabs >}}

This config sets:

- **`pick-arm`**: the bundled UFactory Lite6 arm, standing at the world origin.
  `max_joint_deg_s` limits each joint to 30 degrees per second, so you can watch it move.
- **`pick-gripper`**: the Lite6's own gripper, on `pick-arm`.
  Its frame's `z` of 81.1 mm puts the motion planner's tool point at the center of the fingertips: it's the distance from the arm's flange, where the gripper mounts, to that point.
  For another gripper, use its value from the gripper table in the [module README](https://github.com/viam-labs/viam-mujoco-sim#model-viam-labsmujoco-simgripper): 155.8 mm for the Robotiq 2F-85 on a UR5e, or 130 mm for the Robotiq ePick.
  For a gripper of your own, use the TCP (tool center point) offset from the vendor's datasheet, or measure from the mounting face to the fingertip center.

The arm starts at its home pose, which comes from its model file: `[0, 0, 90, 0, 90, 0]` degrees for the Lite6, and `[-90, -90, 90, -90, -90, 0]` for the UR5e.
It returns there whenever the module rebuilds it, which happens when you save a change to the arm or the world, and when you send the world the `{"command": "reset"}` DoCommand.
A real arm stays wherever it last stopped instead, so start your programs by moving the arm to a known pose, such as these home joint positions, rather than relying on where it starts.

For other bundled arms, grippers, bases, and sensors, and every attribute of each model, see the [MuJoCo module README](https://github.com/viam-labs/viam-mujoco-sim#models).

## 3. Add a camera {#add-a-camera}

A simulated camera renders the MuJoCo scene from its own viewpoint.
It's how you see the simulation in the Viam app, and it's what vision services and data capture read from, so add one whatever hardware your robot has.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On the **CONFIGURE** tab, click **+**, then select **Blocks**.
2. Search for `mujoco-sim` and click the **mujoco-sim/camera** result, by `viam-labs`.
   Click **Add to machine**.
3. Name the component `scene-cam` and click **Add to machine**.
4. In the camera's attributes, enter:

   ```json
   {
     "world": "sim-world"
   }
   ```

5. Find the **Frame** section on the camera's card and click **Set defaults**.
   Click **JSON** to switch from the builder to the JSON editor, and replace the whole frame with:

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

6. Click **Save**.

{{% /tab %}}
{{% tab name="MCP server" %}}

Ask your MCP client something like:

> On my machine `<machine-name>`, add a camera named `scene-cam` with the model `viam-labs:mujoco-sim:camera` from the `viam-labs:mujoco-sim` module, the attributes `{"world": "sim-world"}`, and a frame with parent `world`, translation `{"x": 1200, "y": 1200, "z": 1000}`, and orientation `{"type": "ov_degrees", "value": {"x": -0.522, "y": -0.696, "z": -0.493, "th": -90}}`.

{{% /tab %}}
{{< /tabs >}}

`scene-cam` is a fixed camera 1.2 meters along both the x and y axes from the arm, and 1 meter up, aimed at a point 300 mm in front of the arm and 150 mm up, where the arm works.
To place a camera for your own cell, choose its frame values this way:

- **`translation`**: where the camera sits, in millimeters from the world origin, which is the arm's base here.
  Put it far enough back to see the whole work area; at the default 60-degree vertical field of view, a camera 2 meters away sees an area about 2.3 meters tall.
- **`orientation` `x`, `y`, `z`**: the direction the lens points.
  The module reads a camera's orientation as Viam cameras do, with +Z out of the lens and +Y down, so this vector points from the camera toward what it looks at.
  Subtract the camera's position from the point to look at, and divide by the result's length.
  Here, the point (300, 0, 150) minus the position (1200, 1200, 1000) is (-900, -1200, -850), which divides by its length of about 1724 to give (-0.522, -0.696, -0.493).
- **`orientation` `th`**: the camera's roll about that direction, in degrees.
  A `th` of -90 keeps this camera's image level.
  If your image comes out tilted or upside down, change `th` in steps of 90 until it's level.

The module's `target` attribute also aims a camera, at a point in meters, but the frame system doesn't know about it.
The camera's point clouds then appear rotated in the **3D SCENE** tab, and in anything else that places them by the camera's frame, such as obstacle detection.
Aim a fixed camera with its frame's orientation instead.

## The complete configuration {#the-complete-configuration}

Steps 1 to 3 add these entries to the machine's config.
To add them in one change instead, for example from a script or a coding agent, save this as `mujoco-cell.json`:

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
        "mount": "pick-arm"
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

Then add its entries to the part's existing `components` and `modules`:

{{< tabs >}}
{{% tab name="Viam app" %}}

On the **CONFIGURE** tab, switch to **JSON** mode, add each entry to its array, and click **Save**.

{{% /tab %}}
{{% tab name="MCP server" %}}

Ask your MCP client to read the part's config with `read_machine_config`, add the entries, and save it with `set_machine_config`.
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
    with open("mujoco-cell.json") as f:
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

## 4. Verify the cell {#verify-the-cell}

{{< tabs >}}
{{% tab name="Viam app" %}}

Check each simulated component from the Viam app, watching through the camera.

1. On the **CONTROL** tab, open the camera's card and turn on its stream.
   The image shows your simulated hardware in the scene.
   In the example, `scene-cam` shows the arm standing on the floor, with the gripper's fingers at its end:

   {{<imgproc src="/simulate/mujoco-scene-cam.png" resize="640x" declaredimensions=true alt="The scene-cam stream on the camera's card: a white UFactory Lite6 arm with its two-finger gripper, standing on a gray floor and casting a shadow." style="max-width:500px" class="imgzoom shadow">}}

2. Open the **3D SCENE** tab.
   Each component appears where its frame puts it.
   In the example, the arm is at the origin, with the gripper on its end, and `scene-cam`'s frame is drawn where the camera sits.
   Its point cloud covers the floor and the arm in the area the camera sees:

   {{<imgproc src="/simulate/mujoco-3d-scene.png" resize="640x" declaredimensions=true alt="The 3D SCENE tab: the Lite6 arm at the origin of the grid, the scene-cam frustum drawn in blue from the camera's position, and the camera's point cloud covering the floor and the arm." style="max-width:500px" class="imgzoom shadow">}}

3. On the **CONTROL** tab, move a component from its card, and watch it move in the camera stream.
   In the example, open the `pick-arm` card and change the first joint's position by 30 degrees; the arm turns about its base.

{{< alert title="Tip" color="tip" >}}
To keep the camera stream in view while you move the arm, click **Add to quick test** in the header of the camera card's **Control** section.
The stream then stays in the **Quick test** tray at the bottom of the machine page, on every tab.
For more, see [Configure hardware](/hardware/configure-hardware/).
{{< /alert >}}

{{% /tab %}}
{{% tab name="CLI" %}}

Check each simulated component by calling its API, with the part ID from `viam machines part list --machine=<machine-id>`.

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
4. Get an image from the camera:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part run --part=<part-id> --component=scene-cam --method=GetImages
   ```

   Each image's `image` field is base64-encoded.
   Decode it to a file and open it: in the example, it shows the arm turned about its base, with the gripper on its end.

{{% /tab %}}
{{< /tabs >}}

If all the checks pass, the simulation is running and responds to the same component APIs as real hardware.

## Troubleshooting {#troubleshooting}

{{% expand "On Linux, the camera shows no image" %}}

**Cause:** the module's first-run script couldn't install `libegl1`, which cameras need to render.
It installs the package only when `viam-server` runs as root or the user has passwordless `sudo`.
The **LOGS** tab shows `libEGL.so.1 missing and no root or passwordless sudo; cameras will not render` or `libegl1 install failed; cameras will not render`.

**Fix:** install the package yourself, then restart `viam-server`:

```sh {class="command-line" data-prompt="$"}
sudo apt-get install -y libegl1
```

{{% /expand %}}

{{% expand "The logs show warnings that say got stderr when the module first starts" %}}

**Cause:** the module's first-run script writes its Python install progress to stderr, and `viam-server` logs each line of a first-run script's stderr as a warning.
This is normal.

**Fix:** none needed.
Wait for the log line `first run script succeeded`; the world and the other components start after it.
To check for it from a shell:

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine=<machine-id> --keyword="first run script succeeded"
```

{{% /expand %}}

{{% expand "The module fails to start when another machine runs on the same computer" %}}

**Cause:** every `viam-server` on a computer keeps its modules in the same directory, `~/.viam/packages`, unless told otherwise.
Each time a `viam-server` applies a config change, it deletes the modules its own config doesn't use, including ones another machine is running.
It also deletes a module's files before installing it again.
The **LOGS** tab shows `failed to unzip archive`, a Python `ModuleNotFoundError` from the module, or `not registered` errors for the simulated models.

**Fix:** start each `viam-server` on the computer with its own [`VIAM_HOME`](/reference/viam-server/#environment-variables) directory, so each machine keeps its own copy of its modules:

```sh {class="command-line" data-prompt="$"}
VIAM_HOME=$HOME/.viam-<machine-name> viam-server -config <path-to-machine-config>.json
```

The first start downloads the module again into that directory.

{{% /expand %}}

## What's next {#whats-next}

- [Build a simulated scene](/simulate/build-a-scene/): add objects and cameras, use your own robot model, and reload the scene after you change it.
- [Move your first arm](/motion-planning/quickstarts/first-arm/): plan arm moves with the motion service, which plans for `pick-arm` as it would for a real arm.
- [Move a simulated machine to real hardware](/simulate/move-to-real-hardware/): run the code you write against this simulation on a real robot.
