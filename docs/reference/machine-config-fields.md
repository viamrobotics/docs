---
title: "Machine config fields"
linkTitle: "Machine config fields"
weight: 7
type: "docs"
description: "Every machine config block and the fields it accepts, with each field's JSON shape and a link to the page that explains it."
capabilities: ["machine-config"]
diataxis: reference
date: "2026-12-07"
---

A machine part's configuration is a JSON document.
This page lists its top-level keys and the fields each config block accepts, with each field's JSON shape and a link to the page that explains it.
Use it to find a field's exact name and shape when you edit config JSON directly or write a fragment.

These are the fields of the config as saved in the Viam app.
What `viam-server` receives is built from it: the Viam cloud merges in imported fragments, fills in their variables, adds the `cloud` block, and resolves module and package versions.
The MCP server's `read_machine_config` returns both: `config` is the saved config, with the field names on this page, and `rendered_config` is what the machine receives.
Inside `rendered_config.robot_config`, fields are protobuf JSON: camelCase, and some names differ, for example `path` for a module's `executable_path`.
Use `rendered_config` only to check what the machine received.
To change config, edit the saved config with the field names on this page.

The list is generated from the configuration code in `viam-server` and the Viam app, and updated when either changes.
It doesn't cover `attributes`, which depend on the model: see the page for that model.
Tags on each field:

- **required**: the Viam app rejects the config without it.
- **not read by `viam-server`**: the Viam app, the Viam cloud, or `viam-agent` uses it instead.
- **set by Viam, don't edit**: Viam writes it; don't set it by hand.
- **deprecated** and **legacy form**: accepted for older configs; use the replacement the field's description names.

{{< readfile "/static/include/reference/generated/machine-config-fields.md" >}}
