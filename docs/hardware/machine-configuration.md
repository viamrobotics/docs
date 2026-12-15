---
linkTitle: "Machine configuration"
title: "Machine configuration"
weight: 10
layout: "docs"
type: "docs"
description: "Understand the JSON configuration that defines your machine's components and services, and how to edit it."
capabilities: ["machine-config"]
diataxis: explanation
date: "2025-03-07"
aliases:
  - /hardware-components/configure-components/
  - /hardware/configure-components/
---

When you add components and services through the Viam app, you're building a
JSON configuration that tells `viam-server` what hardware is attached and how
to talk to it. Understanding this configuration structure helps you work faster.
You can edit JSON directly, copy configurations between machines, and debug
issues by reading the raw config.

## Configuration blocks

Every component and service in your machine's configuration is a JSON block
with these fields:

| Field        | Required | What it does                                                                                                                                                                                                |
| ------------ | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`       | Yes      | A name for this resource, unique across the machine ([details](/hardware/configure-hardware/#resource-names)). Your code references the resource by this name.                                              |
| `api`        | Yes      | The resource type, in the form `rdk:component:<type>` or `rdk:service:<type>` (for example, `rdk:component:arm`). For a [composite model](/build-modules/composite-models/), any one of the APIs it serves. |
| `model`      | Yes      | The specific implementation, in the form `namespace:family:name` (for example, `viam:ufactory:xArm6`). Built-in models use `rdk:builtin:name` (for example, `rdk:builtin:gpio`).                            |
| `attributes` | No       | Model-specific settings, such as how to connect to hardware and how the resource should behave. Many models require certain attributes.                                                                     |
| `depends_on` | No       | Other resources this one requires (for example, a motor depends on a board).                                                                                                                                |
| `frame`      | No       | Spatial relationship to a parent frame, used by the motion service.                                                                                                                                         |
| `ui_folder`  | No       | Puts the resource in a folder in the **Resources** sidebar, for example `{ "name": "hardware" }`. Display only: `viam-server` ignores it.                                                                   |

### Example: a motor controlled by a board

Here's a simple configuration with a Raspberry Pi board and a DC motor
connected to its GPIO pins:

```json
{
  "components": [
    {
      "name": "my-board",
      "api": "rdk:component:board",
      "model": "viam:raspberry-pi:rpi5",
      "attributes": {}
    },
    {
      "name": "my-motor",
      "api": "rdk:component:motor",
      "model": "gpio",
      "attributes": {
        "pins": {
          "a": "13",
          "b": "15",
          "pwm": "12"
        },
        "board": "my-board"
      }
    }
  ],
  "modules": [
    {
      "type": "registry",
      "name": "viam_raspberry-pi",
      "module_id": "viam:raspberry-pi",
      "version": "latest"
    }
  ]
}
```

A few things to note:

- **The board** uses `viam:raspberry-pi:rpi5` from the [Viam registry](https://app.viam.com/registry). The `modules` section tells `viam-server` to download and run that module. Other Pi variants (`rpi`, `rpi4`, `rpi3`, and so on) are available from the same module.
- **The motor** uses `gpio`, a built-in model for DC motors driven by GPIO pins. The `pins` attribute maps the motor's control wires to specific board pins.
- The motor's `board` attribute references `my-board`, so `viam-server` automatically initializes the board before the motor. An explicit `depends_on` field is not required when attributes already reference the other component.

### Modules section

When you use a model from the [Viam registry](https://app.viam.com/registry)
(not built into `viam-server`), your configuration includes a `modules`
section that tells `viam-server` what to download:

| Field       | What it does                                                                           |
| ----------- | -------------------------------------------------------------------------------------- |
| `type`      | Always `"registry"` for modules from the Viam registry.                                |
| `name`      | A local name for the module (used in logs).                                            |
| `module_id` | The registry identifier, in the form `namespace:module-name`.                          |
| `version`   | The version to use. Use a specific version for production; `"latest"` for development. |

You don't need to write this JSON by hand. When you add a module model
through the Viam app, the modules section is created automatically.

### Processes (deprecated)

Older machine configurations can have a `processes` section. `viam-server` v0.74.0 and
later ignore it and log the error "Processes have been deprecated and are no longer
supported in viam-server versions v0.74.0+. The processes config of this machine part
has been ignored." Remove the `processes` section from the configuration.

## Editing configuration

You can edit your machine's configuration in two ways:

- **Builder UI**: the visual editor in the Viam app. Best for adding
  components one at a time and using form fields for attributes.
- **JSON mode**: click **JSON** in the left-hand menu on the CONFIGURE tab
  to see and edit the raw JSON. Best for copying configurations, making bulk
  changes, or understanding exactly what's configured.

Both views edit the same underlying configuration. Changes in one are
reflected in the other.

If someone else saves the configuration while you have unsaved edits, or you
save it from another browser tab, **Save** is replaced by **Config out of
date** with **Review** and **Discard**. Fragment configurations work the same
way. Click **Discard** to drop your edits and load the latest saved
configuration, or click **Review** to open the **Configuration out of date**
dialog. The dialog shows how the saved configuration differs from your edits
(and who changed it, when known), and offers these choices:

- **Merge changes**: combine your edits with the latest saved configuration.
  The dialog offers this, on its **Merge** tab, only when the two can be
  merged safely.
- **Save anyway**: keep your edits and overwrite the other change. When the
  dialog shows tabs, this is on the **Overwrite** tab.
- **Discard changes and reload**: drop your edits and load the latest saved
  configuration.

In either view, you can also describe a change in plain language and have the
[AI assistant](/hardware/ai-assistant/) make and save it for you.

## Related

- [Configure a machine with the AI assistant](/hardware/ai-assistant/): describe a change and check what the assistant saves.
- [Add a component](/hardware/common-components/): find the right type and follow step-by-step guides for each component.
- [Fragments](/hardware/fragments/): save and reuse working configurations.
