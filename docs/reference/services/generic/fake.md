---
title: "Configure a Fake Generic Service"
linkTitle: "fake"
weight: 10
type: "docs"
description: "Configure a fake generic service using the generic service API."
capabilities: ["hw-generic"]
diataxis: reference
service_description: "A model used for testing a generic service."
tags: ["generic", "services"]
aliases:
  - "/operate/reference/services/generic/fake/"
  - /registry/advanced/generic/fake/
  - /services/generic/fake/
toc_hide: true
---

Configure a `fake` generic service to test implementing a generic service on your machine:

{{< tabs >}}
{{% tab name="Config Builder" %}}

Navigate to the **CONFIGURE** tab of your machine's page.
Click the **+** button and select **Blocks**.
Select the `generic` type, then select the `fake` model.
Enter a name or use the suggested name for your generic service and click **Add to machine**.

![An example configuration for a fake generic service.](/services/fake-generic-service-config.png)

{{% /tab %}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-fake-generic-service-name>",
  "model": "fake",
  "api": "rdk:component:generic",
  "attributes": {}
}
```

{{% /tab %}}
{{< /tabs >}}

No attributes are available for the `fake` generic service.

{{% alert title="Info" color="info" %}}

A call to [`DoCommand()`](/reference/apis/services/generic/#docommand) on a `fake` generic service returns the command map you sent, unchanged.
It has no other behavior.
Use it to check that your code sends and receives `DoCommand()` maps correctly before you write your own generic service.

For details, see the [source code on GitHub](https://github.com/viamrobotics/rdk/blob/main/services/generic/fake/generic.go).

{{% /alert %}}
