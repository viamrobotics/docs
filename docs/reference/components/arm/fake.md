---
title: "fake"
linkTitle: "fake"
weight: 34
type: "docs"
description: "Reference for the fake arm model. Fake arm to use for testing."
capabilities: ["hw-arm"]
diataxis: reference
images: ["/icons/components/arm.svg"]
tags: ["arm", "components"]
aliases:
  - "/operate/reference/components/arm/fake/"
  - "/components/arm/fake/"
  - "/reference/components/arm/fake/"
component_description: "A model used for testing, with no physical hardware."
# SMEs: Bucket, Motion
---

Configure a `fake` arm to test different models of robotic arms without any physical hardware:

{{< tabs name="Configure a Fake Arm" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<arm_name>",
  "model": "fake",
  "api": "rdk:component:arm",
  "attributes": {
    "arm-model": "<your_arm_model>"
  },
  "depends_on": []
}
```

{{% /tab %}}
{{% tab name="JSON Example" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "my-fake-arm",
  "model": "fake",
  "api": "rdk:component:arm",
  "attributes": {
    "arm-model": "ur5e"
  },
  "depends_on": []
}
```

{{% /tab %}}
{{< /tabs >}}

A `fake` arm jumps straight to each new position.
To test code that depends on how long a move takes, such as waiting for a move to finish or calling `Stop` partway through one, use the [`simulated`](../simulated/) arm instead.

The following attributes are available for `fake` arms:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `arm-model` | string | Optional | Model name of the robotic arm model you want your fake arm to act as. One of `ur5e`, `ur7e`, `ur20`, `xarm6`, `xarm7`, `lite6`, or `dofbot`. If you set neither `arm-model` nor `model-path`, the fake arm uses the built-in `fake` kinematics model: a single joint that rotates about the z-axis, with its end 500 mm along the x-axis and 300 mm above the arm's origin. Can't be combined with `model-path`. |
| `model-path` | string | Optional | The path to the [kinematic configuration file](/motion-planning/frame-system/) of the arm driver you want your fake arm to act as. This path should point to the exact location where the file is located on your computer running `viam-server`. Can't be combined with `arm-model`. |

{{< readfile "/static/include/components/test-control/arm-control.md" >}}
