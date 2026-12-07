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
workshop: "arm-clock"
phase: 1
phase_total: 7
time_estimate: "25 minutes"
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
Every other simulated component names the world it belongs to in its `world` attribute.

The world's default light shines straight down, which leaves the front of anything on a wall dim.
You replace it with one light that shines from where the camera will be, straight at the wall.

1. On your machine's **CONFIGURE** tab, click **+** and select **Blocks**.
1. Search for `mujoco-sim world` and select the `viam-labs:mujoco-sim:world` model.
1. Name it `sim-world` and click **Add to machine**.
1. In the `sim-world` card, replace the attributes with:

   ```json
   {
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
   ```

1. Click **Save**.

What each attribute means:

- `lighting.lights` lists the world's lights, and replaces the default light.
- `type` `directional` is a light with parallel rays, like the sun, so the whole wall is lit evenly.
- `direction` is the way the light travels: +y, from the camera's side into the wall.
- `position` is where the light sits, in meters: 6.8 m in front of the wall and 1.25 m up, where you'll put the camera.
  The simulation measures in meters, while frames, which you set next, measure in millimeters.

Lit from the camera, the arms show up bright white against the wall and cast no shadows, which keeps the digits easy to read.
If you'd rather see the arms' shadows on the wall for more depth, raise the light a little: set its `direction` to `[0, 1, -0.35]` and its `position` to `[0, -6.8, 3.6]`.
The shadows also make the thin ledges you add in [Phase 5](/tutorials/arm-clock/draw-any-digit/) visible as lines on the wall, and light the floor where the seconds block lands in [Phase 7](/tutorials/arm-clock/tell-the-time/).
The pictures in this workshop use the light from the camera.

Saving adds the `mujoco-sim` module to your machine, and `viam-server` downloads it and installs its Python dependencies.
The first save takes longer than later ones.

{{< checkpoint >}}
The `sim-world` card shows no error, and the **LOGS** tab shows no errors from `mujoco-sim`.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Add the camera {#add-the-camera}

Add the camera next, so you can watch the wall and the arm appear as you add them.
Every component in this world needs a frame, which places it in the world: a `parent`, a `translation` in millimeters from the parent's origin, and an optional `orientation`.
In this world, the origin is on the floor at the front face of the wall, x runs along the wall to the right, y points into the wall, and z points up.

1. On the **CONFIGURE** tab, click **+** and select **Blocks**.
1. Search for `mujoco-sim camera` and select the `viam-labs:mujoco-sim:camera` model.
1. Name it `front-camera` and click **Add to machine**.
1. In the `front-camera` card, replace the attributes with:

   ```json
   {
     "world": "sim-world",
     "target": [0, 0, 1.25],
     "fov_deg": 35,
     "width": 1280,
     "height": 720
   }
   ```

1. On the card, click **Frame**, you can enter these values with the UI or switch to the json tab and replace the frame with:

   ```json
   {
     "orientation": {
       "type": "ov_degrees",
       "value": {
         "th": -90,
         "x": 0,
         "y": 1,
         "z": 0
       }
     },
     "parent": "world",
     "translation": {
       "x": 0,
       "y": -6800,
       "z": 1250
     }
   }
   ```

1. Click **Save**.

What each attribute means:

- `world` is the name of the world component the camera renders.
- `target` is the point the camera aims at, in meters: the middle of the wall, 1.25 m up.
  It sets the camera's direction, so the frame needs no orientation.
- `fov_deg` is the camera's vertical field of view in degrees.
  The default is 60; 35 degrees, from 6.8 m away, fits all 24 arms of the finished clock in the picture without much perspective.
- `width` and `height` are the image size in pixels.

The frame puts the camera 6.8 m in front of the wall, at the same height as its target, so it looks straight at the wall.

{{< imgproc src="/tutorials/arm-clock/checkpoint-nothing.png" resize="1200x" declaredimensions=true alt="A simulated black sky on a simulated black floor" >}}

{{< checkpoint >}}
The `front-camera` card's **TEST** section shows an almost black image: a black sky above a very dark floor, with a faint horizon across the middle. The horizon might be very hard to see or near impossible depending on frame rate.
The floor is dark because the light shines level with it; the wall you add next catches the light.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Add the wall {#add-the-wall}

The wall is a fixed box from the module's `obstacle` model.
An obstacle takes its shape from its frame's `geometry`, and MuJoCo makes it solid, so nothing passes through it.
It's 6 m wide and 2.8 m tall, the size of the finished clock, with its front face at y = 0.

1. On the **CONFIGURE** tab, click **+** and select **Blocks**.
1. Search for `mujoco-sim obstacle` and select the `viam-labs:mujoco-sim:obstacle` model.
1. Name it `wall` and click **Add to machine**.
1. In the `wall` card, replace the attributes with:

   ```json
   {
     "world": "sim-world",
     "color": [0.15, 0.17, 0.22]
   }
   ```

1. On the card, click **Frame**, you can enter these values with the UI or switch to the json tab and replace the frame with:

   ```json
   {
     "parent": "world",
     "translation": { "x": 0, "y": 0, "z": 0 },
     "geometry": {
       "type": "box",
       "x": 6000,
       "y": 100,
       "z": 2800,
       "translation": { "x": 0, "y": 50, "z": 1400 }
     }
   }
   ```

1. Click **Save**.

What each attribute means:

- `world` is the name of the world component the wall belongs to.
- `color` is the wall's color as red, green and blue values from 0 to 1: a dark blue-grey, which the light from the camera brightens.

In the frame, `geometry` is the wall's shape: a box 6000 mm wide along x, 100 mm thick along y, and 2800 mm tall along z.
A box is centered on its position, so the geometry's own `translation` moves it 50 mm back and 1400 mm up.
That puts the wall's front face at y = 0 and its bottom on the floor.

{{< imgproc src="/tutorials/arm-clock/checkpoint-wall.png" resize="1200x" declaredimensions=true alt="A simulated black sky and floor with a grey wall" >}}

{{< checkpoint >}}
The camera image shows a grey wall filling most of the picture.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Mount the arm on the wall {#mount-the-arm-on-the-wall}

The arm is a simulated UFactory Lite6 from the module's `arm` model.
It's `d1-arm-1`, the first arm of the clock's first digit (d1), at the digit's top-left corner.
An arm normally stands on the floor with its base pointing up; its frame's orientation turns it to stand out from the wall instead.

1. On the **CONFIGURE** tab, click **+** and select **Blocks**.
1. Search for `mujoco-sim arm` and select the `viam-labs:mujoco-sim:arm` model.
1. Name it `d1-arm-1` and click **Add to machine**.
1. In the `d1-arm-1` card, replace the attributes with:

   ```json
   {
     "world": "sim-world",
     "asset": "lite6",
     "max_joint_deg_s": 30
   }
   ```

1. In the card's **Frame** section, click **Set defaults**, you can enter these values with the UI or switch to the json tab then replace the frame with:

   ```json
   {
     "parent": "world",
     "translation": { "x": -2500, "y": 0, "z": 2000 },
     "orientation": {
       "type": "ov_degrees",
       "value": { "x": 0, "y": -1, "z": 0, "th": -90 }
     }
   }
   ```

1. Click **Save**.

What each attribute means:

- `world` is the name of the world component the arm belongs to.
- `asset` picks one of the arms bundled with the module: `lite6` is the UFactory Lite6 with its gripper.
- `max_joint_deg_s` limits how fast each joint turns, in degrees per second.
  The default is 180; 30 is slow enough to watch each arm rise, turn and lie down, and a digit still redraws in under 20 seconds.

In the frame, the `translation` mounts the arm on the wall's face, 2500 mm left of center and 2 m up.
The `orientation` is an orientation vector in degrees.
`"x": 0, "y": -1, "z": 0` points the arm's base out of the wall toward the camera, instead of up from the floor.
`"th": -90` turns the arm about that direction, so that its joint 0 angles match the directions in [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/).

{{< imgproc src="/tutorials/arm-clock/checkpoint-arm.png" resize="1200x" declaredimensions=true alt="A simulated black sky and floor with a grey wall and one arm on the top left" >}}

{{< checkpoint >}}
The camera image shows one white arm near the top-left corner of the wall, bent out from the wall in its home position.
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

{{% expand "Saving shows an error about the attributes or the frame" %}}
The pasted JSON has to replace everything in the editor, including the outer curly braces.
Check that the editor holds exactly one `{` at the start and one `}` at the end, and that every key is in double quotes.
{{% /expand %}}

{{% expand "A component doesn't show up in the camera image" %}}
Check that its attributes have `"world": "sim-world"`, and that its frame's numbers match the step.
Frames are in millimeters, so a translation such as `"z": 2` instead of `"z": 2000` puts a component on the floor.
{{% /expand %}}

In the next phase, you find the joint positions that lay the arm flat against the wall in each direction.

{{< workshop-nav >}}
