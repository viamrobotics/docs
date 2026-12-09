---
title: "Vision service configuration"
linkTitle: "Vision"
weight: 10
type: "docs"
layout: "docs"
no_list: true
description: "Configuration reference for the built-in mlmodel and color_detector vision service models and the Viam-maintained detections-to-segments module."
capabilities: ["vision-service", "section-index"]
diataxis: reference
date: "2026-04-14"
aliases:
  - /operate/reference/services/vision/
---

The vision service has two built-in models, `mlmodel` and `color_detector`, that ship with `viam-server`. The `viam:vision:detections-to-segments` model comes from a Viam-maintained registry module. Each has its own configuration shape:

{{< cards >}}
{{% card link="/reference/services/vision/mlmodel/" %}}
{{% card link="/reference/services/vision/color_detector/" %}}
{{% card link="/reference/services/vision/detections-to-segments/" %}}
{{< /cards >}}

For API method reference (`GetDetections`, `GetClassifications`, `GetObjectPointClouds`, `GetDetections3D`, `CaptureAllFromCamera`, `GetProperties`), see [Vision service API](/reference/apis/services/vision/).
