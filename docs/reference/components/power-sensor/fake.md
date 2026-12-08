---
title: "fake"
linkTitle: "fake"
weight: 10
type: "docs"
description: "Reference for the fake power-sensor model. Fake power sensor to test software without the physical hardware."
capabilities: ["hw-sensing"]
diataxis: reference
tags: ["sensor", "power sensor"]
icon: true
images: ["/icons/components/sensor.svg"]
aliases:
  - "/operate/reference/components/power-sensor/fake/"
  - "/components/power-sensor/fake/"
  - "/reference/components/power-sensor/fake/"
component_description: "A model for testing, with no physical hardware."
# SME: #team-bucket
---

Configure a `fake` power sensor to test implementing a power sensor component on your machine without any physical hardware:

{{< tabs name="Configure a Fake Power Sensor" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "<your-sensor-name>",
  "model": "fake",
  "api": "rdk:component:power_sensor",
  "attributes": {
    "battery_percent": <float>,
    "is_charging": <boolean>
  }
}
```

{{% /tab %}}
{{< /tabs >}}

The following attributes are available for `fake` power sensors.
Both require `viam-server` v1.18.0 or later.

<!-- prettier-ignore -->
| Attribute | Type | Required? | Description |
| --------- | ---- | --------- | ----------- |
| `battery_percent` | float | Optional | The battery charge the sensor reports, from 0 to 100. Default: `76.5`. |
| `is_charging` | boolean | Optional | The charging state the sensor reports. If you omit it, the sensor reports that it doesn't support a charging state. |

{{< readfile "/static/include/components/test-control/power-sensor-control.md" >}}
