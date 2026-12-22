---
title: "Navigation service API"
linkTitle: "Navigation"
weight: 70
type: "docs"
tags: ["navigation", "services", "base", "rover"]
description: "Save locations, routes, and zones on a map, navigate a mobile robot to them, and track navigation goals."
capabilities: ["sdks", "navigation"]
diataxis: reference
date: "2022-01-01"
aliases:
  - /appendix/apis/services/navigation/
---

The navigation service API allows you to save named locations, routes, and zones on a map, and to navigate a mobile robot to a location, a point, or along a route.
You can also plan a path without moving, suspend, resume, or cancel the current goal, and track its progress.

The navigation service supports the following methods:

{{< readfile "/static/include/services/apis/generated/navigation-table.md" >}}

## API

{{< readfile "/static/include/services/apis/generated/navigation.md" >}}
