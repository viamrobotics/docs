---
title: "fake"
linkTitle: "fake"
weight: 20
type: "docs"
description: "Reference for the fake base model. Fake base to use for testing without physical hardware."
capabilities: ["hw-mobility"]
diataxis: reference
images: ["/icons/components/base.svg"]
tags: ["base", "components"]
aliases:
  - "/operate/reference/components/base/fake/"
  - "/components/base/fake/"
  - "/reference/components/base/fake/"
component_description: "A model used for testing, with no physical hardware."
# SMEs: Steve B
---

Configure a `fake` base to test implementing a base component on your machine without any physical hardware:

{{< tabs name="Configure a Fake Base" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-base-name>",
  "api": "rdk:component:base",
  "model": "fake",
  "attributes": {}
}
```

{{% /tab %}}
{{< /tabs >}}

No attributes are available for `fake` bases.

{{% alert title="Info" color="info" %}}

A `fake` base accepts every movement command and does nothing. It never moves and has no position:

- [`MoveStraight()`](/reference/apis/components/base/#movestraight), [`Spin()`](/reference/apis/components/base/#spin), [`SetPower()`](/reference/apis/components/base/#setpower), [`SetVelocity()`](/reference/apis/components/base/#setvelocity), and [`Stop()`](/reference/apis/components/base/#stop) return immediately without an error.
- [`IsMoving()`](/reference/apis/components/base/#ismoving) always returns `false`.
- [`GetProperties()`](/reference/apis/components/base/#getproperties) returns a width of `0.6` meters, a turning radius of `0` meters, and a wheel circumference of `0` meters.
- [`GetGeometries()`](/reference/apis/components/base/#getgeometries) returns the collision geometry from the component's `frame`, or no geometries if the frame has none.
- [`DoCommand()`](/reference/apis/components/base/#docommand) returns an error because the fake base doesn't implement it.

Because movement commands have no effect, a `fake` base doesn't move in the 3D scene or in motion and navigation tests.
To test how a base drives, use a mobile base in a [simulation](/simulate/) instead.

For details, see the [source code on GitHub](https://github.com/viamrobotics/rdk/blob/main/components/base/fake/fake.go).

{{% /alert %}}

## Add a collision geometry through the frame

The `fake` base has no attribute for its size.
To give it a collision geometry, for example to test that the motion planner avoids it, set `geometry` in the component's `frame` field:

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-base-name>",
  "api": "rdk:component:base",
  "model": "fake",
  "attributes": {},
  "frame": {
    "parent": "world",
    "geometry": {
      "type": "box",
      "x": 600,
      "y": 400,
      "z": 200
    }
  }
}
```

Box dimensions are in millimeters.
`GetGeometries()` then returns this box, and the frame system places it at the base's frame.

## Test the base

After you configure the base, open its **TEST** panel on the **CONFIGURE** or [**CONTROL**](/monitor/default-interface/#web-ui) tab.
The base card accepts keyboard and discrete movement commands without errors, but nothing moves.
Use it to check that your code or controls send base commands, not to see how a base drives.
