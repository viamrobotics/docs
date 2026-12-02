---
title: "Phase 2: Pose an arm as a segment"
linkTitle: "2. Pose an arm as a segment"
weight: 20
type: "docs"
layout: "docs"
slug: "pose-an-arm-as-a-segment"
description: "Find the joint positions that lay a wall-mounted arm flat in each direction, and see why arms turn only while upright."
capabilities: ["hw-arm"]
diataxis: workshop
date: "2026-12-01"
draft: true
workshop: "arm-clock"
phase: 2
phase_total: 6
time_estimate: "15 minutes"
prev: "/tutorials/arm-clock/put-an-arm-on-the-wall/"
next: "/tutorials/arm-clock/build-a-digit-with-ai/"
toc_hide: true
---

At the end of this phase, you know the five joint positions every arm in the clock uses: laid flat to the left, down, right or up, and pointing straight out at the camera.
A laid-flat arm is one segment of a seven-segment digit, and an arm pointing at the camera is a segment that's off.
You also see why an arm has to stand up before it turns, which is the rule the code in [Phase 4](/tutorials/arm-clock/draw-digits-from-python/) follows.

## Lay the arm in each direction {#lay-the-arm-in-each-direction}

A digit is six arms in a grid of two columns and three rows, numbered like this:

```text
1  2
3  4
5  6
```

Each arm draws a segment by lying flat toward one of its neighbors: arm 1 lying right draws the top of the digit, and arm 3 lying up draws its upper-left side.
Laying an arm flat takes two joints: joint 1 at `100.35` and joint 2 at `169.94` fold the arm along the wall.
Joint 0 then picks the direction, because it turns the whole arm about its mount.
Joints 3 to 5 stay near 0.

| Pose                            | Joint positions, joints 0 to 5        |
| ------------------------------- | ------------------------------------- |
| Laid left                       | `0, 100.35, 169.94, -0.10, 0.05, 0`   |
| Laid down                       | `90, 100.35, 169.94, -0.10, 0.05, 0`  |
| Laid right                      | `180, 100.35, 169.94, -0.10, 0.05, 0` |
| Laid up                         | `-90, 100.35, 169.94, -0.10, 0.05, 0` |
| Upright, pointing at the camera | `0, 0, 169.96, 0, -0.05, 0`           |

Move the arm to upright between poses so it doesn't sweep across the wall; the next section shows why.

1. On the **CONFIGURE** tab, open the `d1-arm-1` card's **TEST** section.
1. Under **MoveToJointPositions**, click **Joint Positions**.
1. Enter the upright position, `0, 0, 169.96, 0, -0.05, 0`, as joints 0 to 5, and click **Execute**.
1. Enter the laid-left position and click **Execute**.
1. Go back to upright, then enter the laid-down position and click **Execute**.
1. Repeat for laid right and laid up, going back to upright before each one.

{{< imgproc src="/tutorials/arm-clock/poses-strip.jpg" resize="1400x" declaredimensions=true alt="Five crops of the front camera's image of d1-arm-1 on the wall. With joint 0 at 0 the arm lies flat to the left of its mount; at 90 it lies flat below it; at 180 to the right; at -90 above it. Upright, the arm points at the camera and shows only as a short stub at its mount." >}}

Each laid-flat arm reaches about 500 mm from its mount.
Arms in the clock are 750 mm apart, so a laid arm stops short of its neighbor's mount and leaves a small gap, like the gaps between segments on a digital display.

{{< checkpoint >}}
Each pose matches its picture above, and **GetJointPositions** shows the values you entered, to within a degree.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Turn the arm only while it's upright {#turn-the-arm-only-while-its-upright}

When an arm changes direction while it's laid flat, joint 0 swings it across the wall in an arc about 500 mm long.
In a digit, that arc crosses the segments of the arms next to it.
Arm 1 turning from left to right while laid flat sweeps through the space below it, where arm 3 lies when it draws the upper-left side.
An arm standing upright turns in place instead, because it points away from the wall.

Every change of direction in this clock takes three moves: raise the arm to upright, turn joint 0, then lay it down.

1. In the `d1-arm-1` card, enter the laid-left position and click **Execute**.
1. Enter the laid-right position, `180, 100.35, 169.94, -0.10, 0.05, 0`, and click **Execute**, while you watch the camera image.
1. Enter the upright position and click **Execute**, then turn joint 0 by entering `180, 0, 169.96, 0, -0.05, 0`.
1. Enter the laid-right position again and click **Execute**.

{{< checkpoint >}}
In step 2, the arm sweeps through the space below its mount on its way from left to right.
In steps 3 and 4, it turns in place while it points at the camera, then lies down to the right.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "The arm stops before it reaches the position, with an error that it didn't reach the target" %}}
A move fails if the arm doesn't arrive within 30 seconds, which happens when something blocks it.
With one arm on the wall, check that the position has six values in the order shown, and that joint 2 is `169.94` or `169.96`.
Move the arm to upright, then try the position again.
{{% /expand %}}

{{% expand "The arm lies in a different direction from its picture" %}}
The directions depend on the arm's frame.
Click **JSON** and check that `d1-arm-1`'s orientation is `"x": 0, "y": -1, "z": 0, "th": -90`.
{{% /expand %}}

In the next phase, you add the other five arms of the first digit, and have AI write their configuration for you.

{{< workshop-nav >}}
