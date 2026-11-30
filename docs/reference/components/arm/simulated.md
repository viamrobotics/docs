---
title: "simulated"
linkTitle: "simulated"
weight: 35
type: "docs"
description: "Reference for the simulated arm model. An arm with no physical hardware that moves through its trajectories at a set speed."
capabilities: ["hw-arm"]
diataxis: reference
images: ["/icons/components/arm.svg"]
tags: ["arm", "components"]
component_description: "A model used for testing, with no physical hardware, that moves over time at a set speed."
# SMEs: Motion
---

Configure a `simulated` arm to test motion code without any physical hardware.
Like the [`fake`](../fake/) arm, it emulates the kinematics of a real arm model.
Unlike the `fake` arm, which jumps to each new position, a `simulated` arm moves through a planned trajectory over time, limited by its speed and acceleration, so you can watch it move in the **3D scene** tab and test code that waits for a move to finish or calls `Stop` partway through one.

The `simulated` arm doesn't simulate physics, objects, or cameras.
It only reports the joint positions a real arm would pass through.

{{< tabs name="Configure a Simulated Arm" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<arm_name>",
  "model": "simulated",
  "api": "rdk:component:arm",
  "attributes": {
    "arm-model": "<your_arm_model>",
    "simulate-time": true
  },
  "depends_on": []
}
```

{{% /tab %}}
{{% tab name="JSON Example" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "my-simulated-arm",
  "model": "simulated",
  "api": "rdk:component:arm",
  "attributes": {
    "arm-model": "ur5e",
    "simulate-time": true,
    "speed": 0.5
  },
  "depends_on": []
}
```

{{% /tab %}}
{{< /tabs >}}

The following attributes are available for `simulated` arms:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `arm-model` | string | **Required** unless you set `model-path` | Model name of the robotic arm model you want your simulated arm to act as. One of `ur5e`, `ur7e`, `ur20`, `xarm6`, `xarm7`, `lite6`, or `dofbot`, or `fake` for generic kinematics with one degree of freedom and no spatial transformation. Can't be combined with `model-path`. |
| `model-path` | string | **Required** unless you set `arm-model` | The path to the [kinematic configuration file](/motion-planning/frame-system/) of the arm you want your simulated arm to act as. This path should point to the exact location where the file is located on your computer running `viam-server`. Can't be combined with `arm-model`. |
| `simulate-time` | boolean | Optional | Whether the arm advances its position in real time. Set this to `true`: when it is `false`, the arm never moves, and move commands block until they're canceled. Default: `false`. |
| `speed` | float | Optional | Maximum speed of each joint, in radians per second. The same limit applies to every joint. Default: `1.0`. |
| `acceleration` | float | Optional | Maximum acceleration of each joint, in radians per second squared. The same limit applies to every joint. Default: 10 times `speed`, so each joint reaches full speed in about 0.1 seconds. |
| `path-tolerance` | float | Optional | How far, in radians, a move through several joint positions can deviate from each intermediate position to round the corner without stopping. Default: `0`, which makes the arm pass through every intermediate position exactly, slowing to a stop at each one. |

A `simulated` arm moves at its configured `speed` and `acceleration` and ignores per-move speed or timing options.
It doesn't support manual mode.

{{< readfile "/static/include/components/test-control/arm-control.md" >}}
