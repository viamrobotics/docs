---
title: Model Namespace Triplet
capabilities: ["glossary", "docs"]
id: model-namespace-triplet
short_description: namespace:module-name:name or rdk:builtin:name
aliases:
  - /dev/reference/glossary/model-namespace-triplet/
---

{{< glossary_tooltip term_id="model" text="Models" >}} are uniquely namespaced as colon-delimited-triplets.
Modular resource model names have the form `namespace:module-name:model-name`, for example `esmeraldaLabs:sensors:moisture`.
Built-in model names have the form `rdk:builtin:name`, for example `rdk:builtin:gpio`.
A bare model name with no colons, such as `fake`, resolves to `rdk:builtin:<name>`, so `fake` and `rdk:builtin:fake` name the same model.
See [Write your module](/build-modules/write-a-driver-module/#2-implement-the-resource-api) for more information.
