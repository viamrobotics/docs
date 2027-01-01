---
title: "MCP server"
linkTitle: "MCP server"
weight: 40
layout: "docs"
type: "docs"
description: "Connect Claude or another MCP client to your Viam fleet to list, create, and configure machines, read logs, and operate hardware. Includes a tool reference."
capabilities: ["mcp"]
diataxis: reference
date: "2026-09-21"
---

The Viam MCP server exposes your Viam organizations, locations, machines, fragments, datasets, and training jobs to an [MCP](https://modelcontextprotocol.io/) client such as Claude, Claude Code, ChatGPT, or Codex. Once connected, the client can look up fleet and machine information, read and edit machine and fragment configuration, manage datasets and sequences, run custom training jobs, and call APIs on live machines on your behalf.

## Connect

Add the Viam MCP server to your MCP client as a remote server at:

```text
https://app.viam.com/mcp
```

The server uses OAuth: your MCP client redirects you to sign in to Viam and authorize access, then uses the resulting token for subsequent tool calls. You must accept Viam's terms of service before any tool call succeeds; if you haven't, a tool call returns an error with a link to do so.

Every tool call is scoped to the organizations, locations, and machines your Viam account can already access. The MCP server does not grant any access beyond your existing permissions.

Tools that connect to a live machine, in either **Live machine** category, use that machine's default API key, and create the key if the machine has none.

## Tool categories

Tools fall into seven groups, reflected in the **Category** column below:

- **Read-only** and **Read-only (external)** tools only read and change nothing, so most MCP clients don't prompt for confirmation before running them. Read-only tools query Viam's own data (your fleet, a machine's saved configuration). Read-only (external) tools, such as `read_viam_docs`, search an index outside Viam: a third-party search service that draws mainly on docs.viam.com and returns each passage with the URL it came from.
- **Read (billable)** tools, `read_machine_logs` and `read_training_job_logs`, read data and change no configuration, but they aren't marked read-only to MCP clients: returning logs records billable data egress for the organization that owns the machine or training job. Many clients ask for confirmation before running them. `read_training_job_logs` is also marked destructive, so clients that run non-destructive tools without asking still ask before running it.
- **Live machine (read-only)** tools, such as `read_machine_api` and `get_world_state`, connect to an online machine and read its current state. They don't move hardware or change configuration, but they aren't marked read-only to MCP clients: connecting uses the machine's default API key and creates that key if the machine doesn't have one yet. Many clients ask for confirmation before running them. They need the machine to be reachable and can take longer to answer than the other read tools.
- **Write** tools create or add configuration or data, such as a machine, a config item, a dataset, or an inline module. The inline module code tools are also **Write** tools: each edit saves a new revision of the module's code, and earlier revisions stay available. A saved revision runs right away: pass `machine_id` to deploy a Python module to that machine, and a Go module starts a cloud build, for that machine's platforms when you pass `machine_id` or for every supported platform when you don't. Most clients ask for confirmation before running one.
- **Write (destructive)** and **Live machine (destructive)** tools change or delete existing configuration or data, start or cancel billable work such as a training job, or act directly on a live machine (for example, moving hardware with `call_machine_api` or `run_docommand`, or running a command with `run_shell_command`). These save or act immediately, with no draft and no undo, so review what a tool is about to do before approving it.

The fragment tools (`create_fragment`, `add_fragment_config_item`, `update_fragment_config_item`, `delete_fragment_config_item`, and `create_fragment_inline_module`) change fragments. If a fragment is public or unlisted, users outside your organization can see and use its configuration, including your changes.

The favorite machine tools (`list_favorite_machines`, `add_favorite_machine`, and `remove_favorite_machine`) read and change your own [machine favorites](/monitor/monitor/#favorite-machines), which no one else in your organization sees. `remove_favorite_machine` is marked destructive because it deletes a favorite, but it never changes the machine itself.

`set_machine_config` and `set_machine_config_properties` are experimental and may change or be removed. `set_machine_config` replaces a machine part's entire saved configuration, and refuses the change if the configuration has changed since `read_machine_config` returned it. `set_machine_config_properties` sets individual properties by dotted path, such as `components.my-camera.attributes.fps`.

`update_agent_config` changes a machine part's [viam-agent settings](/fleet/system-settings/), the `agent` section of the part's configuration, and saves the change. It takes a JSON Merge Patch whose top-level keys are limited to `version_control`, `advanced_settings`, `system_configuration`, `network_configuration`, and `additional_networks`, and refuses any other key. A `null` value removes the part's own setting for that key, but a value a fragment sets for the same key stays in force: to override it, set an explicit value instead. It returns the agent section before and after the change. `read_machine_metadata` reports the viam-agent and `viam-server` versions each part last reported running, as `running_agent_version` and `running_viam_server_version`, when the part runs under viam-agent. It also returns the part's machine address, as `part.address`, which is the address SDK clients and remote parts use to connect to the part, so an agent writing or running SDK code doesn't have to build it. `dns_name` is only the first label of that address. `address` is left out when the part has no DNS name or location.

The config read tools (`read_machine_config`, `read_fragment_config`, and the items the config write tools return) don't return binary data.
A mesh geometry's `mesh_data`, a model file's `original_file.bytes`, and any other base64 string of 4 KB or more come back as a placeholder: `[omitted: <n> KB of base64 binary data, sha256 <hash>; a config saved with this placeholder keeps the stored value]`.
A part or fragment read on its own that is still larger than 96 KB has its largest values replaced with `[omitted to fit the size limit: <n> KB, sha256 <hash>; ...]`.
Saving a placeholder unchanged into the part or fragment whose `config` it was read from keeps the stored value.
A placeholder from another part, a fragment, `rendered_config`, or an unsaved draft is refused with an `InvalidArgument` error, so leave that field out and copy the value in the Viam app instead.

The dataset and sequence tools (`list_datasets`, `create_dataset`, `rename_dataset`, `delete_dataset`, `list_sequences`, `read_sequence`, `update_sequence`, `delete_sequences`, `add_sequences_to_dataset`, and `remove_sequences_from_dataset`) manage [datasets](/train/create-a-dataset/) and their sequences. Deleting a dataset or removing sequences from it keeps the captured images, readings, and sequences; only their membership in the dataset is removed. `delete_sequences` deletes the sequences themselves but keeps the data captured during them.
`rename_dataset` changes a dataset's name, which must be unique among the organization's datasets, and keeps its ID and contents. It is marked destructive because it replaces the current name.

`list_data_pipelines` lists an organization's [data pipelines](/data/pipelines/), newest first, with each pipeline's ID, name, schedule, whether it is enabled, and its data source type (`standard`, `hot_storage`, or `pipeline_sink`). It leaves out each pipeline's MQL query. It lists at most 200 pipelines: when there are more, `truncated` is `true` and `total_count` gives the full number.

The training tools (`list_training_scripts`, `list_training_containers`, `submit_training_job`, `list_training_jobs`, `read_training_job`, `read_training_job_logs`, and `cancel_training_job`) run [custom training jobs](/train/custom-training-scripts/). Each `submit_training_job` call starts a new job whose GPU time counts toward the usage of the dataset's organization, so it is marked destructive and is not safe to repeat: a call that fails or times out may still have started a job, so check `list_training_jobs` before submitting again. `cancel_training_job` cancels a pending or in-progress job; GPU time used before the cancellation still counts toward usage.

The fleet delete tools delete a machine part, a machine, a location, or an API key, with no undo:

- `delete_part` deletes one part of a machine, with its configuration and configuration history. It refuses a machine's main part: to delete that, delete the machine.
- `delete_machine` deletes a machine with all of its parts, their configuration and configuration history.
- `delete_location` deletes a location only if it has no machines and no child locations.
- `delete_api_key` deletes an API key from everything it is authorized on, and whatever still uses the key loses access at once. Pass the key's `location_id` or `machine_id` for a location or machine key, and neither for an organization key. It refuses the key that authenticates the request and a machine's default key, which the machine may use to reach Viam. The MCP server has no tool that lists API keys, so you supply the key ID.

Deleting a part or a machine keeps the data its machine captured, unless the part's data management service sets `delete_data_on_part_deletion`.

The machine and fragment config item tools also add, re-pin, and remove entries in a configuration's `packages` section, such as an ML model at a pinned version. They check that the package exists and that the version is published or `latest`, and they refuse to remove or rename a package that a resource or module still uses.

`read_machine_status` reads a machine part's live status from `viam-server`: the machine state, the configuration revision and when it last changed, and each resource's state, error, and last update time.
`run_shell_command` runs one shell command on a machine part through the part's shell service and returns the command's output, with no exit code. The command runs with the shell service's privileges, usually root. The part needs a shell service (`rdk:service:shell`), which the [`ViamShellDanger` fragment](https://app.viam.com/fragment/b511adfa-80ab-4a70-9bd5-fbb14696b17e/json) adds.
The shell service must run on that part itself and be ready: the tool never uses a remote's shell service, even one with the same name.
Otherwise it fails with `part "<name>" has no ready rdk:service:shell service of its own`.
A part on `viam-server` older than v0.56 doesn't report which part runs a service, so it needs a `viam-server` update before it can use `run_shell_command`.

Each `call_machine_api` call opens its own session with the machine and closes it when the call returns, so on a machine with sessions enabled, the machine stops what the call started, such as a motor's power, shortly after the call ends.
To keep it running, such as a gripper's grip, set `disable_sessions` to `true`: the call is made without a session, and the machine keeps doing what it started until a later call, such as `Stop`, ends it.
`disable_sessions` defaults to `false`.

### Simulation tools {#simulation-tools}

The simulation tools (`read_simulation`, `start_simulation`, and `stop_simulation`) check on, start, and stop a [cloud Isaac Sim simulation](/simulate/set-up-a-simulation/) of a machine part.
A simulation runs in place of a machine part, which is normally a computer running `viam-server`.

- `read_simulation` reports each part's latest simulation state: `pending` or `provisioning` while it starts, `started` once it runs, or `failed`, `terminated`, or `none`. It reports every part of the machine if you omit the part name.
- `start_simulation` starts a simulation from the part's saved configuration. If a simulation is already starting or running for the part, it returns that one instead of starting another. It doesn't wait for the part to come online; check with `read_part_status`.
- `stop_simulation` stops the part's simulation, including one that's still waiting for a GPU (`provisioning`). It returns an error if the part has no simulation starting or running, or if the simulation was only just requested (`pending`); try again a moment later.

The start and stop tools take an optional part name and use the machine's main part if you omit it.
A simulation counts toward the usage of the machine's organization by the minute, the same as one started in the Viam app, so stop it with `stop_simulation` when you're done.
Neither the MCP server nor the Config AI assistant asks before it starts a simulation, though your MCP client may ask for confirmation before it runs a write tool.

### Package upload tools {#package-upload-tools}

The package upload tools (`begin_package_upload` and `finalize_package_upload`) upload a `.tar.gz` package to your organization in the Viam registry, without the Viam CLI.
They upload [files](/fleet/deploy-files/) (`archive`), ML models (`ml_model`), SLAM maps (`slam_map`), and training scripts (`ml_training`), but not modules.
The archive doesn't pass through the MCP connection: the AI assistant uploads it directly to storage, so it needs a way to make an HTTP request, such as a shell.

1. `begin_package_upload` takes the organization ID, the package's name, version, and type, and the archive's exact size in bytes, up to 5 GiB.
   The version can't be `latest`, and a file's version must be a semantic version, such as `1.0.0`.
   For a file, use a name that no other registry item in the organization uses; otherwise the upload creates no file item.
   It returns a signed upload URL, the headers to send with it, and an `upload_token`.
   The URL expires after 15 minutes.
1. The assistant sends the archive to the URL in a `PUT` request with those headers.
1. `finalize_package_upload` takes the `upload_token` and publishes the package as a new version.
   It refuses an archive whose size doesn't match the size passed to `begin_package_upload`, and a token from a different user.

A package that's never finalized isn't published.
The MCP server has no tool that downloads packages; use [`viam packages export`](/cli/reference/#packages-export).

## Skills

The MCP server also serves skills: Markdown instructions that tell the AI assistant how to complete a multi-step Viam task correctly, such as which configuration entries a task needs, which tools to call in which order, and how to check the result.
Each skill has a description of when it applies, so the assistant can load the right one for your request without you naming it.
Clients that support the MCP skills extension discover the skills on their own.
Other clients read them with the `retrieve_skill` tool.

The server currently serves these skills:

- `using-viam`: the basics an assistant needs before other Viam tasks: how a fleet is organized (organizations, locations, machines, and parts), when to use the MCP tools or the `viam` CLI, how to log in and find IDs, and the usual steps for common jobs, such as checking a machine's health, debugging a machine from its status and logs, changing its configuration, publishing a module, and exporting data, with the safety rules for each.
- `deploy-ml-model`: deploys a trained ML model to a machine or fragment: a `packages` entry for the model, an ML model service that reads it, and, for classification and detection models, a vision service. Also covers re-pinning a model to another version and removing it.
- `set-up-obstacles`: configures static obstacles, such as tables, walls, and bins, for motion planning to avoid.
- `resource-notes`: sets or clears a resource's notes, the **Scratchpad** on its card in the builder, including on a resource that comes from a fragment.

Skills only guide the assistant. They don't add tools or permissions: every change a skill describes goes through the tools listed below, with the same confirmation prompts.

## Tools

To learn what a particular tool can do, ask an AI assistant that's connected to the Viam MCP server. See [Connect](#connect).

{{< readfile "/static/include/app/mcpserver/generated/mcp-tools-table.md" >}}
