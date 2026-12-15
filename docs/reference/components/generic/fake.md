---
title: "fake"
linkTitle: "fake"
weight: 10
type: "docs"
description: "Reference for the fake generic model. Fake generic component."
capabilities: ["hw-generic"]
diataxis: reference
tags: ["generic", "components"]
aliases:
  - "/operate/reference/components/generic/fake/"
  - "/components/generic/fake/"
  - "/reference/components/generic/fake/"
component_description: "A model used for testing, with no physical hardware."
---

Configure a `fake` generic component to test implementing a generic component on your machine without any physical hardware:

{{< tabs >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-fake-generic-component-name>",
  "model": "fake",
  "api": "rdk:component:generic",
  "attributes": {}
}
```

{{% /tab %}}
{{< /tabs >}}

No attributes are available for the `fake` generic component.

{{% alert title="Info" color="info" %}}

A call to [`DoCommand()`](/reference/apis/components/generic/#docommand) on a `fake` generic component returns the command map you sent, unchanged.
It has no other behavior.
Use it to check that your code sends and receives `DoCommand()` maps correctly before you write your own generic component.

For details, see the [source code on GitHub](https://github.com/viamrobotics/rdk/blob/main/components/generic/fake/generic.go).

{{% /alert %}}

{{< readfile "/static/include/components/test-control/generic-control.md" >}}
