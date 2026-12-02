---
title: "Phase 1: Put an arm on the wall"
linkTitle: "1. Put an arm on the wall"
weight: 10
type: "docs"
layout: "docs"
slug: "put-an-arm-on-the-wall"
description: "Run a MuJoCo simulation on your machine and mount a simulated robot arm on a wall, facing a camera."
capabilities: ["hw-arm", "frame-system", "machine-config"]
diataxis: workshop
date: "2026-12-01"
draft: true
workshop: "arm-clock"
phase: 1
phase_total: 6
time_estimate: "20 minutes"
prev: "/tutorials/arm-clock/"
next: "/tutorials/arm-clock/pose-an-arm-as-a-segment/"
toc_hide: true
---

At the end of this phase, a simulated robot arm hangs on a wall in a MuJoCo world on your computer, and a camera shows it.
You move the arm from the [Viam app](https://app.viam.com) the same way you would move a real one.
The wall and camera are the full size of the finished clock, so nothing in this phase changes later.

## Add the simulation world {#add-the-simulation-world}

The simulation comes from the [`mujoco-sim` module](https://app.viam.com/module/viam-labs/mujoco-sim) in the Viam registry.
It runs [MuJoCo](https://mujoco.org), a physics engine, inside `viam-server` on your computer, and gives you simulated components that use the same APIs as real hardware.
The world component owns the simulation: the floor, the lighting, gravity, and loose objects called props.
Every other simulated component names the world it belongs to.

1. On your machine's **CONFIGURE** tab, click **+** and select **Blocks**.
1. Search for `mujoco-sim world` and select the `viam-labs:mujoco-sim:world` model.
1. Name it `sim-world` and click **Add to machine**.
1. Click **Save**.

Saving adds the `mujoco-sim` module to your machine, and `viam-server` downloads it and installs its Python dependencies.
The first start takes longer than later ones.

{{< checkpoint >}}
The `sim-world` card shows no error, and the **LOGS** tab shows no errors from `mujoco-sim`.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Add the wall, the arm and the camera {#add-the-wall-the-arm-and-the-camera}

The rest of this phase's configuration is easier to paste as JSON than to enter field by field, because every component needs a frame.
A frame places a component in the world: a `translation` in millimeters from the world's origin, and an `orientation`.
In this world, the origin is on the floor at the front face of the wall, x runs along the wall to the right, y points into the wall, and z points up.

The paste also lights the world, and adds three components:

- `sim-world` gets a `lighting` attribute with one directional light that shines from the camera straight at the wall.
  It replaces the world's default light, which shines straight down and leaves the front of the arms dim.
  A light's `direction` is the way it travels, here +y into the wall, and its `position` is in meters, here at the camera.
- `wall`, a fixed box from the module's `obstacle` model, 6 m wide and 2.8 m tall, with its front face at y = 0.
- `d1-arm-1`, the first arm of the first digit: a simulated UFactory Lite6 from the module's `arm` model.
  Its frame mounts it on the wall at x = -2500 mm, 2 m up, the top-left corner of the clock's first digit.
  The orientation `"x": 0, "y": -1, "z": 0` points the arm's base out of the wall toward the camera, instead of up from the floor.
  `"th": -90` turns the arm about that axis so that its joint 0 angles match the directions in [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/).
  `max_joint_deg_s` limits each joint to 60 degrees a second.
- `front-camera`, a simulated camera 6.8 m in front of the wall, aimed at its middle.
  It's far away with a narrow 35-degree field of view so that all 24 arms fit in the picture without much perspective.

1. On the **CONFIGURE** tab, click **JSON** in the left-hand menu.
1. Find the `components` list, which holds the `sim-world` entry, and replace the whole list with this one:

   ```json
   "components": [
     {
       "name": "sim-world",
       "api": "rdk:component:generic",
       "model": "viam-labs:mujoco-sim:world",
       "attributes": {
         "lighting": {
           "lights": [
             {
               "type": "directional",
               "direction": [0, 1, 0],
               "position": [0, -6.8, 1.25]
             }
           ]
         }
       }
     },
     {
       "name": "wall",
       "api": "rdk:component:generic",
       "model": "viam-labs:mujoco-sim:obstacle",
       "frame": {
         "parent": "world",
         "translation": { "x": 0, "y": 0, "z": 0 },
         "geometry": {
           "type": "box",
           "x": 6000,
           "y": 100,
           "z": 2800,
           "translation": { "x": 0, "y": 50, "z": 1400 }
         }
       },
       "attributes": { "world": "sim-world", "color": [0.15, 0.17, 0.22] }
     },
     {
       "name": "d1-arm-1",
       "api": "rdk:component:arm",
       "model": "viam-labs:mujoco-sim:arm",
       "frame": {
         "parent": "world",
         "translation": { "x": -2500, "y": 0, "z": 2000 },
         "orientation": {
           "type": "ov_degrees",
           "value": { "x": 0, "y": -1, "z": 0, "th": -90 }
         }
       },
       "attributes": {
         "world": "sim-world",
         "asset": "lite6",
         "max_joint_deg_s": 60
       }
     },
     {
       "name": "front-camera",
       "api": "rdk:component:camera",
       "model": "viam-labs:mujoco-sim:camera",
       "frame": {
         "parent": "world",
         "translation": { "x": 0, "y": -6800, "z": 1250 }
       },
       "attributes": {
         "world": "sim-world",
         "target": [0, 0, 1.25],
         "fov_deg": 35,
         "width": 1280,
         "height": 720
       }
     }
   ]
   ```

1. Click **Save**.

The camera's `target` and the light's `position` are in meters, not millimeters: the module reads them as points in the simulation, which uses meters.

Lit from the camera, the arms show up bright white against the wall and cast no shadows, which keeps the digits easy to read.
If you'd rather see the arms' shadows on the wall for more depth, raise the light a little: set its `direction` to `[0, 1, -0.35]` and its `position` to `[0, -6.8, 3.6]`.
The shadows also make the thin ledges you add in [Phase 4](/tutorials/arm-clock/draw-digits-from-python/) visible as lines on the wall, and light the floor where the seconds block lands in [Phase 6](/tutorials/arm-clock/tell-the-time/).
The pictures in this workshop use the light from the camera.

{{< checkpoint >}}
On the **CONFIGURE** tab, the `front-camera` card's **TEST** section shows a grey wall filling most of the picture, with one white arm near its top-left corner, bent out from the wall in its home position.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Move the arm {#move-the-arm}

The simulated arm is an arm component like any other, so its card has the same test controls as a real arm.
Each joint is a position servo in MuJoCo: you set a target angle in degrees, and the joint turns toward it at up to `max_joint_deg_s`.
Joint 0 is the base, the joint closest to the wall, so turning it swings the whole arm around the mount.

1. On the **CONFIGURE** tab, open the `d1-arm-1` card's **TEST** section.
1. Under **MoveToJointPositions**, click **Jogging**.
1. Click the button that increases joint 0 by 5 degrees six times.
1. Watch the arm in the `front-camera` card's **TEST** section.

{{< checkpoint title="Milestone" >}}
The arm swings about its mount on the wall in the camera image, and **GetJointPositions** shows joint 0 at `30.00`.
You're controlling a simulated arm from the Viam app.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "The sim-world card shows an error about the module" %}}
The module runs only on Apple silicon Macs and 64-bit x86 Linux computers.
On any other computer, `viam-server` can't download a build of it.
Open the **LOGS** tab and filter for `mujoco` to see the error.
{{% /expand %}}

{{% expand "The camera image is black or doesn't load" %}}
The camera renders only after `sim-world` and the other components are running.
Wait a few seconds after saving, then reopen the camera's **TEST** section.
If it still doesn't load, check the **LOGS** tab for an error from `front-camera`.
{{% /expand %}}

{{% expand "Saving the JSON shows an error" %}}
The pasted list has to replace the whole `components` list, including its square brackets, with a comma after it if another section such as `modules` follows.
Click **JSON** again and check that the file has one `components` list.
{{% /expand %}}

In the next phase, you find the joint positions that lay the arm flat against the wall in each direction.

{{< workshop-nav >}}
