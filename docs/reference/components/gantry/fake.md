---
title: "fake"
linkTitle: "fake"
weight: 10
type: "docs"
description: "Reference for the fake gantry model. Fake gantry."
capabilities: ["hw-gantry"]
diataxis: reference
tags: ["gantry", "components"]
icon: true
images: ["/icons/components/gantry.svg"]
aliases:
  - "/operate/reference/components/gantry/fake/"
  - "/components/gantry/fake/"
  - "/reference/components/gantry/fake/"
component_description: "A model used for testing, with no physical hardware."
# SME: Rand
---

Configure a `fake` gantry to test implementing a gantry component on your machine without any physical hardware.

{{< tabs name="Configure a Fake Gantry" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-fake-gantry-name>",
  "model": "fake",
  "api": "rdk:component:gantry",
  "attributes": {
    "length_mm": <float>,
    "model_path": "<path_to_gantry_model>"
  }
}
```

{{% /tab %}}
{{% tab name="JSON Example" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "my-fake-gantry",
  "model": "fake",
  "api": "rdk:component:gantry",
  "attributes": {
    "length_mm": 1000
  }
}
```

{{% /tab %}}
{{< /tabs >}}

The following attributes are available for `fake` gantries:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `length_mm` | float | Optional | Travel length of the single axis in millimeters. Defaults to `100` when omitted. Cannot be set together with `model_path`. |
| `model_path` | string | Optional | Path to a [kinematic configuration file](/motion-planning/frame-system/) for a single-DoF prismatic gantry. This path should point to the exact location where the file is located on your computer running `viam-server`. Cannot be set together with `length_mm`. |

{{% alert title="Info" color="info" %}}

A `fake` gantry has a single axis and keeps its position in memory. Nothing moves, so every call returns immediately:

- [`GetLengths()`](/reference/apis/components/gantry/#getlengths) returns `[<length>]`, where the length is `length_mm`, the maximum of the joint in `model_path`, or `100` by default.
- [`GetPosition()`](/reference/apis/components/gantry/#getposition) starts at half the axis length, for example `[50]` for the default 100 mm axis.
- [`MoveToPosition()`](/reference/apis/components/gantry/#movetoposition) stores the position you send, and later calls to `GetPosition()` return it. A position below `0` or beyond the axis length returns an error and leaves the stored position unchanged. The speeds you send are stored but have no effect.
- [`Home()`](/reference/apis/components/gantry/#home) returns `true` without changing the position.
- [`IsMoving()`](/reference/apis/components/gantry/#ismoving) always returns `false`, and [`Stop()`](/reference/apis/components/gantry/#stop) does nothing.
- [`GetKinematics()`](/reference/apis/components/gantry/#getkinematics) returns the gantry's kinematic model, and [`GetGeometries()`](/reference/apis/components/gantry/#getgeometries) returns its collision geometry at the stored position, so you can [plan motion](/motion-planning/) with a fake gantry.

For details, see the [source code on GitHub](https://github.com/viamrobotics/rdk/blob/main/components/gantry/fake/gantry.go).

{{% /alert %}}

{{< readfile "/static/include/components/test-control/gantry-control.md" >}}
