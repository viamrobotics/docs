---
title: "Simulate hardware the simulator doesn't include"
linkTitle: "Add your own hardware"
weight: 55
type: "docs"
layout: "docs"
description: "Load an arm, gripper, mobile base, or other hardware that MuJoCo and Isaac Sim don't bundle from its own model files, packaged in the Viam registry."
capabilities: ["simulation"]
diataxis: how-to
date: "2026-11-30"
---

Simulate hardware that the MuJoCo and Isaac Sim modules don't bundle, such as an arm, a gripper, a mobile base, or a robot with several limbs, from model files you find online.
You package the files once, upload them to the Viam registry, and load them on any machine in your organization, including a cloud Isaac Sim machine you can't copy files to.

The steps are the same for any hardware.
This page's examples load an SO-101 arm and its gripper.

## Prerequisites {#prerequisites}

- A running simulation with a world component.
  See [Set up a simulation](/simulate/set-up-a-simulation/).
- The Viam CLI, installed and logged in.
  See [Install](/cli/overview/#install) and [Authenticate](/cli/overview/#authenticate).
- Your organization ID.
  See [Find your IDs](/cli/manage-your-fleet/#find-your-ids).

## How model packages work {#how-model-packages-work}

A hardware model is a model file, which describes the hardware's links and joints, plus the mesh files it points to.
You upload them together as a [file item](/fleet/deploy-files/) in the Viam registry: a versioned `.tar.gz` archive stored in your organization, also called an `archive` package.

When a machine's config lists the package, `viam-server` downloads it and unpacks it on the machine.
Component attributes refer to the unpacked folder as `${packages.archive.<package-name>}`, and `viam-server` replaces that placeholder with the folder's path on that machine.
The same config therefore works on your laptop, on your own GPU computer, and on a cloud simulation.

## Hardware you can load from a model file {#hardware-you-can-load-from-a-model-file}

Each simulator loads model files into some of its component models.
Set the attribute in this table to a model file instead of setting `asset` to a bundled one:

<!-- prettier-ignore -->
| Hardware | MuJoCo | Isaac Sim |
| --- | --- | --- |
| Arm | `arm` model, `mjcf`: an MJCF or URDF file | `arm` model, `usd_path`: a USD or URDF file |
| Gripper | `gripper` model, `mjcf`: an MJCF or URDF file, or the jaw in the arm's MJCF | `gripper` model: the jaw joints in the arm's file, named in `joint_names` |
| Mobile base | `base` model, `mjcf`: an MJCF or URDF file | `base` model, `usd_path`: a USD or URDF file, with `wheel_joints`, `wheel_radius`, and `wheel_base` |
| Robot with several limbs, such as a bimanual cell or a torso with arms | `robot` model, `mjcf`: an MJCF file, with each limb an `arm` that names the robot | One `arm` that loads the file with `usd_path`, and an `arm` for each other limb that attaches to it with `prim_path` |
| Fixture or object | `obstacle` mesh, `mesh` prop, or `scene` MJCF | `usd` prop, or the world's `usd_stage` |

Cameras, LIDARs, and sensors don't need a model file: use the simulator's own model and set its attributes, such as resolution and field of view, to match the real device.
Hardware that isn't in this table, such as a gantry or a conveyor in MuJoCo, comes only from the simulator's own models.
For every model and attribute, see the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim#models) and the [Isaac Sim module's repository](https://github.com/viam-modules/viam-isaac-sim#models).

## 1. Find a model {#find-a-model}

Look for a model file of your hardware in a format your simulator reads:

- **URDF** (`.urdf`): both simulators.
  Most hardware vendors publish one in a description repository, often on GitHub.
  The SO-101's is in the `Simulation/SO101` folder of [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100).
- **xacro** (`.urdf.xacro`): many ROS description packages, such as UFactory's for the xArm6, publish a xacro instead of a URDF.
  Expand it to a URDF with [`viam xacro convert`](/cli/reference/#xacro), which runs xacro in Docker; see the [MuJoCo module's repository](https://github.com/viam-labs/viam-mujoco-sim) for how.
- **MJCF** (`.xml`): MuJoCo only.
  [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) has MJCF files tuned for MuJoCo, such as `robotstudio_so101`.
- **USD** (`.usd`): Isaac Sim only.

If your hardware has parts that move together, such as an arm and its gripper, decide whether to load them from one file or from separate ones.
For an arm with a gripper:

- **MuJoCo:** use an MJCF that includes the gripper's actuator.
  MuJoCo loads a URDF arm only as far as its flange, so a URDF gives you the arm but not its gripper.
  For a URDF arm, load the gripper as its own file: an MJCF with the gripper's actuator, or a URDF with one movable jaw joint that has an effort limit, whose other finger joints follow it as `<mimic>` joints.
- **Isaac Sim:** a URDF that includes the gripper's joints gives you both.

Check the license of the repository you take the files from, and keep a copy of it with the files.

This page's examples use the SO-101: Menagerie's `robotstudio_so101` MJCF in MuJoCo, and the SO-ARM100 repository's `so101_new_calib.urdf` in Isaac Sim.
Both include the SO-101's gripper.

## 2. Package the files {#package-the-files}

Put the model file and every mesh it uses in one folder, with the mesh paths in the model file relative to that folder.
Archive the files, not the folder that holds them, so the model file sits at the top level of the package.
On macOS, `COPYFILE_DISABLE=1` keeps `tar` from adding hidden `._` metadata files to the archive, which macOS's own `tar -t` doesn't list.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Menagerie's `robotstudio_so101` folder already has this layout: `so101.xml` finds its meshes in `assets/`.
Archive the model file, its meshes, and the license:

```sh {class="command-line" data-prompt="$"}
COPYFILE_DISABLE=1 tar -czf so101-mjcf.tar.gz -C mujoco_menagerie/robotstudio_so101 so101.xml assets LICENSE
```

With this layout, the MJCF's path in the package is `${packages.archive.so101-mjcf}/so101.xml`.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

The SO-ARM100 repository's `Simulation/SO101` folder already has this layout: the URDF refers to its meshes as `assets/<mesh-file>.stl`.
Copy the repository's license into the folder, and archive the folder's contents:

```sh {class="command-line" data-prompt="$"}
cp SO-ARM100/LICENSE SO-ARM100/Simulation/SO101/
COPYFILE_DISABLE=1 tar -czf so101-urdf.tar.gz -C SO-ARM100/Simulation/SO101 .
```

With this layout, the URDF's path in the package is `${packages.archive.so101-urdf}/so101_new_calib.urdf`.

{{% /tab %}}
{{< /tabs >}}

## 3. Upload the package {#upload-the-package}

Upload the archive as an `archive` package, with a name and a version.
For the MuJoCo package:

```sh {class="command-line" data-prompt="$"}
viam packages upload --path=so101-mjcf.tar.gz --org-id=<org-id> --name=so101-mjcf --version=1.0.0 --type=archive
```

For the Isaac Sim package, use `so101-urdf.tar.gz` and `--name=so101-urdf`.

The command prints `Successfully uploaded package` with the package's ID and version.
The package belongs to your organization, and any machine in the organization can use it.
It appears on the **FLEET** page's **FILES** tab, where you can see each version's contents.
The version must be a semantic version, such as `1.0.0`.

You can also upload the files from the **FILES** tab instead of the CLI, without archiving them first; see [Deploy files](/fleet/deploy-files/#upload-files).
For every flag, see [`packages upload`](/cli/reference/#packages-upload).

## 4. Add the package to your machine {#add-the-package-to-your-machine}

1. On your machine's **CONFIGURE** tab, switch to **JSON** mode.
1. Add a `packages` list at the top level of the config, or add to the one that's there:

   ```json
   "packages": [
     {
       "name": "so101-mjcf",
       "package": "<org-id>/so101-mjcf",
       "version": "1.0.0",
       "type": "archive"
     }
   ]
   ```

   For Isaac Sim, use `so101-urdf` for both `name` and the package name.

1. Click **Save**.

`name` is the name the placeholder uses on this machine, and `package` is the package's ID in the registry.
Pin a version, as here, so the model doesn't change under your code when you upload a new one.

## 5. Add the component {#add-the-component}

Add the simulator's component model for your hardware, and set its model file attribute from the [table above](#hardware-you-can-load-from-a-model-file) to a path in the package, instead of `asset`.
Write the placeholder with its `archive` type, as `${packages.archive.<package-name>}/<model-file>`.
Without the type, `viam-server` looks for an ML model package and fails.

Each model also needs to know which parts of the file it drives, such as an arm's joints, a base's wheels, or the link where an arm ends, when it can't work that out from the file.
The attributes differ by model; the SO-101 example shows them for an arm and a gripper.
For a mobile base, the MuJoCo `base` model reads the chassis and driven wheels from the file unless you set `chassis` and `wheels`, and the Isaac Sim `base` model needs `wheel_joints`, `wheel_radius`, and `wheel_base`.

### Example: an arm and its gripper {#example-an-arm-and-its-gripper}

This example adds the SO-101 arm from its model file, and then a gripper that drives the jaw in the same file.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

1. Add the arm, with `mjcf` set to the MJCF:

   ```json
   {
     "name": "so101-arm",
     "api": "rdk:component:arm",
     "model": "viam-labs:mujoco-sim:arm",
     "frame": { "parent": "world" },
     "attributes": {
       "world": "sim-world",
       "mjcf": "${packages.archive.so101-mjcf}/so101.xml",
       "flange_site": "gripperframe"
     }
   }
   ```

   `flange_site` is the site at the end of the arm, where its kinematics end.
   The module looks for a site named `attachment_site` unless you set it; open the `.xml` file and look for the `<site>` in the arm's last link.
   The module serves kinematics that match the MJCF, so the motion planner can plan for the arm.

1. Add the gripper, mounted on the arm:

   ```json
   {
     "name": "so101-gripper",
     "api": "rdk:component:gripper",
     "model": "viam-labs:mujoco-sim:gripper",
     "frame": { "parent": "so101-arm" },
     "attributes": {
       "world": "sim-world",
       "mount": "so101-arm",
       "open": 1.74533,
       "closed": -0.17453
     }
   }
   ```

   With no `asset` or `mjcf` of its own, the gripper drives the actuator in the arm's MJCF that moves none of the arm's joints: here, the SO-101's jaw.
   `open` and `closed` are the jaw actuator's targets, from its `ctrlrange` in the MJCF.
   Unless you set them, the module takes the low end of the range as open, but the SO-101's jaw opens toward the high end, so **Grab** opens the jaw.
   For another robot, set them if **Grab** opens the jaw instead of closing it.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

1. Add the arm, with `usd_path` set to the URDF.
   The module imports it into a USD the first time, which can take minutes, and reuses the import after that:

   ```json
   {
     "name": "so101-arm",
     "api": "rdk:component:arm",
     "model": "viam-labs:isaac-sim:arm",
     "frame": { "parent": "world" },
     "attributes": {
       "world": "sim-world",
       "usd_path": "${packages.archive.so101-urdf}/so101_new_calib.urdf",
       "urdf_fix_base": true,
       "joint_names": [
         "shoulder_pan",
         "shoulder_lift",
         "elbow_flex",
         "wrist_flex",
         "wrist_roll"
       ],
       "end_effector_prim": "/World/so101_arm/gripper_frame_link"
     }
   }
   ```

   - `urdf_fix_base` pins the robot's base link in place; without it, the imported robot floats free.
   - `joint_names` lists the arm's joints in order, from base to wrist, so the arm doesn't also drive the gripper joint.
   - `end_effector_prim` is the link at the end of the arm.
     Each URDF link is a prim under the arm's prim, which is `/World/` followed by the arm's name with hyphens changed to underscores.

   With no `kinematics_url`, the module derives kinematics for the motion planner from the imported robot.
   For a USD file, set `kinematics_url` to the arm's Viam kinematics file in the package, as `file://${packages.archive.<package-name>}/<kinematics-file>`.

1. Add the gripper, on the arm:

   ```json
   {
     "name": "so101-gripper",
     "api": "rdk:component:gripper",
     "model": "viam-labs:isaac-sim:gripper",
     "frame": { "parent": "so101-arm" },
     "attributes": {
       "world": "sim-world",
       "arm": "so101-arm",
       "joint_names": ["gripper"],
       "open_position": 1.74533,
       "closed_position": -0.17453,
       "position_unit": "rad"
     }
   }
   ```

   `joint_names` names the jaw joint in the arm's URDF, which the arm's own `joint_names` leaves out.
   `open_position` and `closed_position` are the joint's positions when open and closed, from its `<limit>` in the URDF, in the unit `position_unit` sets.

A new model file applies only after you [restart the module](/simulate/build-a-scene/#reload-the-scene-after-you-edit-it).

{{% /tab %}}
{{< /tabs >}}

Save the config.

The SO-101 starts with every joint at zero, its arm straight out.
To start an arm in another pose, set a home pose; see [Set an arm's start pose](/simulate/build-a-scene/#set-an-arms-start-pose).

The same placeholder works in any attribute that takes a file path, so you can package an obstacle's mesh, a prop's file, or a MuJoCo scene the same way.
To set where the hardware stands, see [Place a component](/simulate/build-a-scene/#place-a-component).

## 6. Verify the hardware {#verify-the-hardware}

1. On the **LOGS** tab, check that there are no errors for the components you added.
1. Open the **3D SCENE** tab.
   The hardware stands where its frame puts it.
1. On the **CONTROL** tab, open each component's card and move it a little, watching a camera stream that sees it:
   - **Arm:** change the first joint's position by 30 degrees.
     The arm turns about its base, on the **3D SCENE** tab and in the camera stream.
   - **Gripper:** click **Grab**, then **Open**.
     The jaw closes on **Grab** and opens on **Open**.
     Check the stream rather than the result: with nothing in the jaw, **Grab** reports success in MuJoCo and failure in Isaac Sim.
   - **Mobile base:** drive it forward a short distance.
     The base moves forward, not backward or in a circle, which would mean its wheels are swapped or reversed.

## Manage model packages {#manage-model-packages}

### Update a model package {#update-a-model-package}

1. Change the files, and archive them again as in [Package the files](#package-the-files).
1. Upload the archive with the same `--name` and a new `--version`, such as `1.0.1`.
1. Change the package's `version` in each machine's config to the new version, and save.
   Instead of an exact version, a machine can follow new versions with `latest` or a range such as `~1.0`; see [Deploy files](/fleet/deploy-files/#choose-how-the-machine-follows-new-versions).

The **LOGS** tab shows each component that uses the package reconfiguring with no errors.
In Isaac Sim, restart the module to load the new version.
The module imports a URDF again only when the URDF file itself changes, so if you changed only meshes, also change the URDF, for example with a comment.

### Reuse a model package on other machines {#reuse-a-model-package-on-other-machines}

Add the `packages` entry and the components that use it to a fragment, and add the fragment to each machine that simulates the hardware.
Each machine then downloads the package and configures the hardware with one change to its config, and updating the fragment's package version updates every machine.
See [Reuse configuration with fragments](/fleet/reuse-configuration/).

The hardware appears on the **3D SCENE** tab of each machine you added the fragment to.

## Troubleshooting {#troubleshooting}

{{% expand "The logs say a placeholder is looking for a package of type ml_model" %}}

**Cause:** the placeholder has no type, as in `${packages.so101-mjcf}`, and a placeholder with no type refers to an ML model package.

**Fix:** add the type: `${packages.archive.so101-mjcf}`.

{{% /expand %}}

{{% expand "The logs say failed to find a package named so101-mjcf" %}}

**Cause:** the machine's config has no `packages` entry with that `name`.

**Fix:** add the package to the machine as in [Add the package to your machine](#add-the-package-to-your-machine), and check that the placeholder uses the entry's `name`.

{{% /expand %}}

{{% expand "MuJoCo says the gripper's mount has no gripper actuator" %}}

**Cause:** the arm's model file has no actuator for a jaw.
An arm loaded from a URDF never has one: MuJoCo loads a URDF arm only as far as its flange, which leaves out the gripper.

**Fix:** load the arm from an MJCF that includes the gripper's actuator, such as Menagerie's.
Or give the gripper its own model file in its `mjcf` attribute.

{{% /expand %}}

{{% expand "MuJoCo: Grab opens the gripper and Open closes it" %}}

**Cause:** the module takes the low end of the jaw actuator's `ctrlrange` as open, and this jaw opens toward the high end.

**Fix:** set the gripper's `open` and `closed` attributes to the actuator's targets, as in [Example: an arm and its gripper](#example-an-arm-and-its-gripper).

{{% /expand %}}

{{% expand "MuJoCo says a mesh is not found and to set mesh_dir" %}}

**Cause:** for a URDF arm, the module looks for meshes in `meshes/` beside the URDF, or in the URDF's own folder, and the meshes are somewhere else in the package.

**Fix:** set `mesh_dir` to the folder that holds them, relative to the URDF, such as `assets`.

{{% /expand %}}

{{% expand "MuJoCo says the URDF has end links and to set flange_link" %}}

**Cause:** the URDF ends in more than one link, often a gripper frame and a finger, so the module can't tell where the arm ends.

**Fix:** set `flange_link` to the link where the arm ends, from the list in the error.

{{% /expand %}}

{{% expand "MuJoCo says the MJCF has no site attachment_site" %}}

**Cause:** the MJCF names its flange site something else.

**Fix:** set `flange_site` to the site at the arm's flange; open the `.xml` file and look for the `<site>` in the last link of the arm.

{{% /expand %}}

{{% expand "MuJoCo says a joint has no effort limit" %}}

**Cause:** the module drives each joint of a URDF arm or gripper with a position servo sized from the joint's effort limit, and the URDF has none.
A driver module's URDF often describes only the kinematics and collision shapes the motion planner needs.

**Fix:** add `<limit effort="...">` to each joint, from the vendor's specifications, or use the vendor's description repository, whose URDF usually has them.

{{% /expand %}}

{{% expand "MuJoCo says inertia must satisfy A + B >= C" %}}

**Cause:** a link's `<inertial>` tensor isn't physically possible.
Vendor URDFs sometimes have one that ROS tools accept and MuJoCo doesn't.

**Fix:** correct the link's `<inertial>` values.
Or save the URDF as an MJCF, as the MuJoCo module's [Bring your own robot](https://github.com/viam-labs/viam-mujoco-sim/blob/main/docs/bring-your-own-robot.md) guide shows, set `balanceinertia="true"` on the `.xml` file's `<compiler>` element, and point `mjcf` at it.
Balancing is safe for a link that never moves, such as a fixed base, but changes how a moving link responds to forces.

{{% /expand %}}

## What's next {#whats-next}

- [Build a simulated scene](/simulate/build-a-scene/): place the hardware, and add obstacles, props, and cameras around it.
- [Simulate a machine you already have](/simulate/simulate-an-existing-machine/): use your packaged hardware in a simulated copy of a real machine.
