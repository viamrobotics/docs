---
title: "Add your own robot model to a simulation"
linkTitle: "Add your own robot model"
weight: 55
type: "docs"
layout: "docs"
description: "Package a robot's model files, upload them to the Viam registry, and load the robot in a MuJoCo or Isaac Sim simulation."
capabilities: ["simulation"]
diataxis: how-to
date: "2026-11-30"
---

Simulate a robot that the MuJoCo and Isaac Sim modules don't bundle, such as an SO-101 or an xArm6, from model files you find online.
You package the files once, upload them to the Viam registry, and load them on any machine in your organization, including a cloud Isaac Sim machine you can't copy files to.

## Prerequisites {#prerequisites}

- A running simulation with a world component.
  See [Run a MuJoCo simulation on your computer](/simulate/mujoco/) or [Run an Isaac Sim simulation](/simulate/isaac-sim/).
- The Viam CLI, installed and logged in.
  See [Install](/cli/overview/#install) and [Authenticate](/cli/overview/#authenticate).
- Your organization ID.
  See [Find your IDs](/cli/manage-your-fleet/#find-your-ids).

## How robot model packages work {#how-robot-model-packages-work}

A robot model is a model file, which describes the robot's links and joints, plus the mesh files it points to.
You upload them together as an archive package: a versioned `.tar.gz` file stored in your organization in the Viam registry.

When a machine's config lists the package, `viam-server` downloads it and unpacks it on the machine.
Component attributes refer to the unpacked folder as `${packages.archive.<package-name>}`, and `viam-server` replaces that placeholder with the folder's path on that machine.
The same config therefore works on your laptop, on your own GPU computer, and on a cloud simulation.

## 1. Find a model {#find-a-model}

Look for a model file in a format your simulator reads:

- **URDF** (`.urdf`): both simulators.
  Most robot vendors publish one in a description repository, often on GitHub.
  The SO-101's is in the `Simulation/SO101` folder of [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100).
- **xacro** (`.urdf.xacro`): many ROS description packages, such as UFactory's for the xArm6, publish a xacro instead of a URDF.
  Expand it to a URDF with [`viam xacro convert`](/cli/reference/#xacro), which runs xacro in Docker; the MuJoCo module's README shows how in [Bring your own robot](https://github.com/viam-labs/viam-mujoco-sim#bring-your-own-robot).
- **MJCF** (`.xml`): MuJoCo only.
  [MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie) has MJCF files tuned for MuJoCo, such as `robotstudio_so101`.
- **USD** (`.usd`): Isaac Sim only.

Check the license of the repository you take the files from, and keep a copy of it with the files.

This page uses the SO-101's URDF, `so101_new_calib.urdf`, which loads in both simulators.

## 2. Package the files {#package-the-files}

Put the model file and every mesh it uses in one folder, with the mesh paths in the model file relative to that folder.
The SO-101's folder already has this layout: the URDF refers to its meshes as `assets/<mesh-file>.stl`.

Archive the folder's contents, not the folder itself, so the model file sits at the top level of the package:

```sh {class="command-line" data-prompt="$"}
cp SO-ARM100/LICENSE SO-ARM100/Simulation/SO101/
tar -czf so101-arm.tar.gz -C SO-ARM100/Simulation/SO101 .
```

With this layout, the URDF's path in the package is `${packages.archive.so101-arm}/so101_new_calib.urdf`.

## 3. Upload the package {#upload-the-package}

Upload the archive as an `archive` package, with a name and a version:

```sh {class="command-line" data-prompt="$"}
viam packages upload --path=so101-arm.tar.gz --org-id=<org-id> --name=so101-arm --version=1.0.0 --type=archive
```

The command prints `Successfully uploaded package` with the package's ID and version.
The package belongs to your organization, and any machine in the organization can use it.
For every flag, see [`packages upload`](/cli/reference/#packages-upload).

## 4. Add the package to your machine {#add-the-package-to-your-machine}

1. On your machine's **CONFIGURE** tab, switch to **JSON** mode.
1. Add a `packages` list at the top level of the config, or add to the one that's there:

   ```json
   "packages": [
     {
       "name": "so101-arm",
       "package": "<org-id>/so101-arm",
       "version": "1.0.0",
       "type": "archive"
     }
   ]
   ```

1. Click **Save**.

`name` is the name the placeholder uses on this machine, and `package` is the package's ID in the registry.
Pin a version, as here, so the robot doesn't change under your code when you upload a new one.

## 5. Point the arm at the package {#point-the-arm-at-the-package}

Set the arm's model file attribute to a path in the package, instead of `asset`.
Write the placeholder with its `archive` type, as `${packages.archive.so101-arm}`.
Without the type, `viam-server` looks for an ML model package and fails.

{{< tabs >}}
{{% tab name="MuJoCo" %}}

Set `mjcf` to the URDF:

```json
{
  "name": "so101-arm",
  "api": "rdk:component:arm",
  "model": "viam-labs:mujoco-sim:arm",
  "frame": { "parent": "world" },
  "attributes": {
    "world": "sim-world",
    "mjcf": "${packages.archive.so101-arm}/so101_new_calib.urdf",
    "mesh_dir": "assets",
    "flange_link": "gripper_frame_link"
  }
}
```

- `mesh_dir` is the folder, relative to the URDF, where the module looks up each mesh by file name.
- `flange_link` is the link at the end of the arm.
  The SO-101's URDF ends in two links, the gripper frame and the moving jaw, so name the one the arm's kinematics end at.

The module serves kinematics that match the URDF, so the motion planner can plan for the arm.
For a Menagerie MJCF, set `mjcf` to the `.xml` file instead, and set `flange_site` to the site at the arm's flange if the file has no `attachment_site`; for Menagerie's SO-101, that's `gripperframe`.
See the README's [Your own arm](https://github.com/viam-labs/viam-mujoco-sim#your-own-arm) section for every arm attribute.

{{% /tab %}}
{{% tab name="Isaac Sim" %}}

Set `usd_path` to the URDF.
The module imports it into a USD the first time, which can take minutes, and reuses the import after that:

```json
{
  "name": "so101-arm",
  "api": "rdk:component:arm",
  "model": "viam-labs:isaac-sim:arm",
  "frame": { "parent": "world" },
  "attributes": {
    "world": "sim-world",
    "usd_path": "${packages.archive.so101-arm}/so101_new_calib.urdf",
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
See the README's [arm attributes](https://github.com/viam-modules/viam-isaac-sim#arm-attributes) for every arm attribute.
A new robot model applies only after you [restart the module](/simulate/build-a-scene/#reload-the-scene-after-you-edit-it).

{{% /tab %}}
{{< /tabs >}}

Save the config.

The same placeholder works in any attribute that takes a file path, such as a gripper's or base's `mjcf`, an obstacle's `mesh`, or a scene's `mjcf` in MuJoCo, so you can package those files the same way.
To set the arm's start pose and where it stands, see [Use your own robot model](/simulate/build-a-scene/#use-your-own-robot-model) and [Place a component](/simulate/build-a-scene/#place-a-component).

## 6. Verify the arm {#verify-the-arm}

1. On the **LOGS** tab, check that there are no errors for `so101-arm`.
1. Open the **3D SCENE** tab.
   The SO-101 stands where its frame puts it.
1. On the **CONTROL** tab, open the `so101-arm` card and change the first joint's position by 30 degrees.
   The arm turns about its base, on the **3D SCENE** tab and in any camera that sees it.

## Manage robot models {#manage-robot-models}

### Update a robot model {#update-a-robot-model}

1. Change the files, and archive the folder again as in [Package the files](#package-the-files).
1. Upload it with the same `--name` and a new `--version`, such as `1.0.1`.
1. Change the package's `version` in each machine's config to the new version, and save.

The **LOGS** tab shows the arm reconfiguring with no errors.
In Isaac Sim, restart the module to load the new version.
The module imports a URDF again only when the URDF file itself changes, so if you changed only meshes, also change the URDF, for example with a comment.

### Reuse a robot model on other machines {#reuse-a-robot-model-on-other-machines}

Add the `packages` entry and the arm component to a fragment, and add the fragment to each machine that simulates the robot.
Each machine then downloads the package and configures the arm with one change to its config, and updating the fragment's package version updates every machine.
See [Reuse configuration with fragments](/fleet/reuse-configuration/).

The arm appears on the **3D SCENE** tab of each machine you added the fragment to.

## Troubleshooting {#troubleshooting}

{{% expand "The logs say a placeholder is looking for a package of type ml_model" %}}

**Cause:** the placeholder has no type, as in `${packages.so101-arm}`, and a placeholder with no type refers to an ML model package.

**Fix:** add the type: `${packages.archive.so101-arm}`.

{{% /expand %}}

{{% expand "The logs say failed to find a package named so101-arm" %}}

**Cause:** the machine's config has no `packages` entry with that `name`.

**Fix:** add the package to the machine as in [Add the package to your machine](#add-the-package-to-your-machine), and check that the placeholder uses the entry's `name`.

{{% /expand %}}

{{% expand "MuJoCo says a mesh is not found and to set mesh_dir" %}}

**Cause:** the module looks for meshes in `meshes/` beside the URDF, or in the URDF's own folder, and the meshes are somewhere else in the package.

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

## What's next {#whats-next}

- [Build a simulated scene](/simulate/build-a-scene/): set the arm's start pose, and add objects and cameras around it.
- [Simulate a machine you already have](/simulate/simulate-an-existing-machine/): use your packaged robot in a simulated copy of a real machine.
- [Move a simulated machine to real hardware](/simulate/move-to-real-hardware/): run the code you tested against the simulated robot on the real one.
