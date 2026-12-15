---
title: "fake"
linkTitle: "fake"
weight: 10
type: "docs"
description: "Reference for the fake servo model. Fake servo."
capabilities: ["hw-actuation"]
diataxis: reference
tags: ["servo", "components"]
icon: true
images: ["/icons/components/servo.svg"]
aliases:
  - "/operate/reference/components/servo/fake/"
  - "/components/servo/fake/"
  - "/reference/components/servo/fake/"
component_description: "A model used for testing, with no physical hardware."
# SME: Rand
---

Configure a `fake` servo to test implementing a servo component on your machine without any physical hardware:

{{< tabs name="Configure a Fake Servo" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-fake-servo-name>",
  "model": "fake",
  "api": "rdk:component:servo",
  "attributes": {}
}
```

{{% /tab %}}
{{< /tabs >}}

No attributes are available for fake servos.

{{% alert title="Info" color="info" %}}

A `fake` servo keeps its angle in memory. Nothing moves, so every call returns immediately:

- [`Move()`](/reference/apis/components/servo/#move) stores the angle you send, and later calls to [`GetPosition()`](/reference/apis/components/servo/#getposition) return it.
- `GetPosition()` returns `0` until the first `Move()`.
- [`IsMoving()`](/reference/apis/components/servo/#ismoving) always returns `false`, and [`Stop()`](/reference/apis/components/servo/#stop) does nothing.

For details, see the [source code on GitHub](https://github.com/viamrobotics/rdk/blob/main/components/servo/fake/servo.go).

{{% /alert %}}

{{< readfile "/static/include/components/test-control/servo-control.md" >}}
