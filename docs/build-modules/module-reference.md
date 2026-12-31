---
linkTitle: "Module reference"
title: "Module developer reference"
weight: 40
layout: "docs"
type: "docs"
description: "Reference for module developers: lifecycle, interfaces, meta.json schema, CLI commands, environment variables, and registry rules."
capabilities: ["module-development"]
diataxis: reference
date: "2025-03-05"
aliases:
  - /operate/modules/advanced/logging/
  - /operate/modules/advanced/metajson/
  - /operate/modules/advanced/module-configuration/
  - /development/module-reference/
  - /operate/modules/lifecycle-module/
  - /operate/modules/lifecycle-of-a-module/
  - /operate/modules/other-hardware/lifecycle-module/
---

This page is a reference for module developers. For step-by-step
instructions, see [Write a Module](/build-modules/write-a-driver-module/) and
[Deploy a Module](/build-modules/deploy-a-module/).

## Module configuration {#module-configuration}

For details on configuring modules and modular resources on a machine:

- [Environment variables](#environment-variables) — custom env vars passed to your module
- [Registry validation rules](#registry-validation-rules) — valid API and model identifier formats
- [meta.json schema](#metajson-schema) — module metadata including visibility settings

### Local modules {#local-modules}

A local module runs from a file on the machine instead of a package from the registry.
To add one, put an entry with `"type": "local"` in the `modules` array of the machine's JSON configuration:

```json {class="line-numbers linkable-line-numbers"}
"modules": [
  {
    "type": "local",
    "name": "my-sensor-module",
    "executable_path": "/home/me/my-sensor-module/bin/module"
  }
]
```

<!-- prettier-ignore -->
| Field | Type | Required | Description |
| ----- | ---- | -------- | ----------- |
| `type` | string | **Required** | `"local"` for a local module. |
| `name` | string | **Required** | A name for the module on this machine. It can't be `parent`. |
| `executable_path` | string | **Required** | The path to the module's executable on the machine, absolute or relative to the working directory of `viam-server`. It can also be a `.tar.gz` or `.tgz` tarball, which must contain a `meta.json` whose `entrypoint` names the executable. |
| `env` | object | Optional | Environment variables to pass to the module process. |
| `log_level` | string | Optional | The log level to pass to the module, for example `"debug"`. |
| `tcp_mode` | boolean | Optional | Connect to the module over TCP instead of a Unix socket. |
| `first_run_timeout` | string | Optional | The timeout for the module's [first-run script](#first-run-scripts). Default: `"1h"`. |

`viam-server` checks that `executable_path` exists before it starts the module.
If it doesn't, the module is skipped with a [`Module config validation error; skipping`](/monitor/common-errors/#module-config-validation-error-skipping) log line.

## Module lifecycle

Every module, local or registry, runs as a separate child process alongside
`viam-server`, communicating over [gRPC](#module-protocol).

1. `viam-server` starts and checks for configuration updates (if online).
2. If the module has a [`first_run`](#first-run-scripts) script that hasn't
   succeeded yet, `viam-server` runs it before starting the module.
3. `viam-server` starts each configured module as a child process, passing it a
   socket address.
4. The module registers its models and APIs with `viam-server` through the
   [`Ready` RPC](#module-protocol).
5. For each configured resource, `viam-server` calls `ValidateConfig` to check
   attributes and discover dependencies.
6. `viam-server` starts required dependencies first. If a required dependency
   fails, the resource that depends on it does not start.
7. `viam-server` calls `AddResource` to create each resource. The module's
   constructor runs and reads config.
8. The resource is available for use.
9. When the user changes configuration, `viam-server` closes the existing
   resource instance and calls `AddResource` again with the new config. The
   constructor runs a second time. This must complete within the per-resource
   configuration timeout (default: 2 minutes, configurable with
   `VIAM_RESOURCE_CONFIGURATION_TIMEOUT`).
10. On shutdown, `viam-server` sends `RemoveResource` for each resource, then
    terminates the module process.

### First-run scripts

If your module needs one-time setup (installing system packages, downloading
models, etc.), set the `first_run` field in [`meta.json`](#metajson-schema) to
the path of a setup script inside your archive.

- The script runs **before** the module entrypoint, with the same
  [environment variables](#environment-variables) available to the module.
- If the script exits with a non-zero status, reconfiguration is aborted.
  Currently running modules continue with their previous configuration.
- On success, a `.first_run_succeeded` marker file is created next to the
  module binary. The script will not re-run unless this marker is deleted
  or a new module version is installed.
- The default timeout is 1 hour, configurable through `first_run_timeout` in the
  module config.

### Crash recovery

If a module process crashes, `viam-server` automatically restarts it:

1. `viam-server` detects the exit and marks the module as failed.
2. The machine's status changes to **initializing**.
3. `viam-server` retries every 5 seconds.
4. On success, `viam-server` re-adds all resources in dependency order.
5. The machine returns to **running**.

If the module keeps crashing, `viam-server` retries indefinitely. Check the
**LOGS** tab for crash tracebacks.

### Module status states

While the machine runs, `viam-server` tracks every configured module through a
fixed set of lifecycle states, from download through running. The
[`GetMachineStatus`](/reference/apis/robot/#getmachinestatus) method reports the
current state of each module in a `ModuleStatus` message, so you can tell whether
a module is still downloading, starting up, running, or failing.

`ModuleStatus.state` is one of the following values. Each maps to what the module
process is doing at that point:

| State               | What the module is doing                                                                                                                                         |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `STATE_UNSPECIFIED` | The state is unknown or unset.                                                                                                                                   |
| `STATE_PENDING`     | The module is configured, but `viam-server` has not yet started it, for example because a required package is still downloading. Next state: `STATE_STARTING`.   |
| `STATE_STARTING`    | The module process has spawned, and `viam-server` is waiting for it to send a `Ready` response and register its models. Next state: `STATE_READY`.               |
| `STATE_READY`       | The module has sent its `Ready` response, registered its models, and is running. If it exits with an error, it moves to `STATE_UNHEALTHY`.                       |
| `STATE_UNHEALTHY`   | The module failed to start, exited unexpectedly, or is restarting after a crash. Any failure in another state moves to this state.                               |
| `STATE_CLOSING`     | The module process is shutting down, because you removed the module or because it is restarting during a reconfigure. On a restart it moves to `STATE_STARTING`. |

This per-module state is separate from the machine-level state (`initializing` or
`running`) that `GetMachineStatus` also reports. For how the machine-level state
changes when a module crashes, see [Crash recovery](#crash-recovery).

Alongside `state`, each `ModuleStatus` reports:

- `module_name`: the configured name of the module.
- `last_updated`: the time of the module's most recent state transition. Use it to
  see how long the module has been in its current state.
- `error`: the error that caused the module to enter `STATE_UNHEALTHY`. The error
  persists until the module returns to `STATE_READY`, where it is empty.
- `consecutive_failures`: the number of times the module has entered
  `STATE_UNHEALTHY` since it was last ready. This count resets to zero when the
  module reaches `STATE_READY` or you reconfigure it. A count that keeps climbing
  indicates a module stuck in a restart loop, such as a Python module with a syntax
  error.
- `version`: the package version that the running module process started from.
  For a local module, including a registry module that `viam module reload-local`
  points at a local path, it is `local`. After a cloud `viam module reload`, it is
  the reload build's version, which starts with `reload-`. It is set only while the
  module is in `STATE_READY` and is empty in every other state. An empty value in
  `STATE_READY` means that `viam-server` couldn't determine the version. After you
  update a module, a `STATE_READY` status that reports the new version confirms
  that the new version is running. `viam-server` v1.21.0 and later report this
  field.

To diagnose a module that failed to start, read its `ModuleStatus` from
`GetMachineStatus`. A module in `STATE_UNHEALTHY` reports the cause in `error` and
the time it entered that state in `last_updated`. A rising `consecutive_failures`
count indicates a restart loop, where the module fails and retries repeatedly. For
the full crash traceback, check the **LOGS** tab.

### Package status

`GetMachineStatus` also reports a `PackageStatus` for each package the machine
config uses, including the package behind each registry module. Read it to see
whether a module's package is still downloading, or whether its
[first-run script](#first-run-scripts) is failing. `viam-server` v1.14.0 and later
report it.

`PackageStatus.state` is one of the following values:

| State               | What is happening to the package                                              |
| ------------------- | ----------------------------------------------------------------------------- |
| `STATE_UNSPECIFIED` | The state is unknown or unset.                                                |
| `STATE_DOWNLOADING` | `viam-server` is downloading the package archive.                             |
| `STATE_LOADING`     | The archive has downloaded, and `viam-server` is extracting and verifying it. |
| `STATE_FIRST_RUN`   | The module's first-run script is running. Module packages only.               |
| `STATE_READY`       | The package is installed and ready to use.                                    |
| `STATE_FAILED`      | The package failed to download, to extract, or to complete its first run.     |

Alongside `state`, each `PackageStatus` reports:

- `name`, `type`, and `version`: the package's name, type (such as module or ML
  model), and version from the machine config.
- `last_updated`: the time of the package's most recent state change.
- `error`: the error from the package's most recent failure. It is kept while
  `viam-server` retries the same version, and is empty once the package reaches
  `STATE_READY`.
- `consecutive_failures`: the number of times the first-run script has failed for
  this version. It resets to zero when the package reaches `STATE_READY` or its
  version changes.
- `bytes_downloaded` and `total_bytes`: download progress. `total_bytes` is zero
  if the size is unknown.

A first-run script that keeps failing shows as a module package whose `error`
holds the script's failure and whose `consecutive_failures` keeps climbing. On
`viam-server` versions earlier than v1.22.0, the error is cleared on each retry
and `consecutive_failures` isn't reported, and a registry module's package can
show as `STATE_READY` while its first run is failing.

### Communication

By default, modules communicate with `viam-server` over a Unix domain socket
with a randomized name.

TCP mode is used automatically on Windows or when the Unix socket path would
exceed the OS limit (103 characters on macOS). Force TCP mode by setting
`"tcp_mode": true` in the module config or setting `VIAM_TCP_SOCKETS=true`.

### Data directory

Every module receives a persistent data directory at
`~/.viam/module-data/<robot-id>/<module-name>/`. The path is available inside
the module through the `VIAM_MODULE_DATA` environment variable. This directory
persists across module restarts and reconfigurations.
Removing the module from the machine's configuration, even temporarily, deletes
the directory and everything in it when `viam-server` applies the new
configuration. Store data that must outlive the module somewhere else.

### Where a Python module's dependencies live

The location depends on how the module is packaged:

- **Modules built with `viam module generate`** bundle their dependencies into a
  single executable with PyInstaller when you run `build.sh`. The `venv/`
  directory that `setup.sh` creates exists only in your development checkout,
  not on the machine that runs the module.
- **Modules that create a virtual environment at runtime**, for example from
  their entrypoint script or a [`first_run`](#first-run-scripts) script, create
  it wherever that script puts it. Scripts that begin with `cd "$(dirname "$0")"`
  and run `python3 -m venv venv` create `venv/` next to the script, inside the
  module's unpacked package directory. `viam-server` starts the module with
  that directory as its working directory, and sets `VIAM_MODULE_ROOT` to it for
  local modules.
- The [data directory](#data-directory) is for data your module writes, not for
  its code or dependencies.

For registry modules, unpacked packages are under
`~/.viam/packages/data/module/`. Each package's folder is named
`<org-id>-<module-name>-<version>`, with the dots in the version written as
underscores, for example `<org-id>-my-module-1_2_3`.

### Timeouts

| Event                                   | Timeout                                                        | Behavior on timeout                       |
| --------------------------------------- | -------------------------------------------------------------- | ----------------------------------------- |
| Module startup (ready check)            | 5 minutes (configurable through `VIAM_MODULE_STARTUP_TIMEOUT`) | Module marked as failed; retry begins     |
| Config validation                       | 5 seconds                                                      | Validation fails; resource does not start |
| Resource removal during shutdown        | 20 seconds (all resources combined)                            | Resources orphaned                        |
| Module closure (removal + process stop) | ~30 seconds total                                              | Process killed                            |
| First-run setup script                  | 1 hour (configurable through `first_run_timeout`)              | Module startup fails                      |
| Crash restart retry interval            | 5 seconds                                                      | Next attempt after delay                  |

## Resource interfaces (Go)

### Config validation

```go
type ConfigValidator interface {
    Validate(path string) (requiredDependencies, optionalDependencies []string, err error)
}
```

Return required dependency names in the first slice. `viam-server` ensures they
are ready before calling your constructor. Return optional dependency names in
the second slice. These are passed to the constructor if available, but their
absence does not block startup.

### Resource interface

Every resource must implement:

```go
type Resource interface {
    Name() Name
    DoCommand(ctx context.Context, cmd map[string]interface{}) (map[string]interface{}, error)
    Close(ctx context.Context) error
}
```

Plus the methods defined by the specific API (for example, `Readings` for sensor,
`GetImages` for camera).

### Constructor signature

```go
func(ctx context.Context, deps resource.Dependencies,
    conf resource.Config, logger logging.Logger) (ResourceT, error)
```

### Helper traits

Embed these in your resource struct to get default implementations:

| Trait                              | Effect                                                                                           |
| ---------------------------------- | ------------------------------------------------------------------------------------------------ |
| `resource.Named`                   | Interface for `Name()` and `DoCommand()`. Embed and set through `conf.ResourceName().AsNamed()`. |
| `resource.TriviallyCloseable`      | `Close()` returns nil.                                                                           |
| `resource.TriviallyValidateConfig` | `Validate()` returns no deps and no error.                                                       |

### Useful functions

| Function                         | Description                                                                                                      |
| -------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `resource.NativeConfig[T](conf)` | Convert config attributes to a typed struct. `T` must be the config type in the model's `resource.Registration`. |
| `<api>.FromProvider(deps, name)` | Type-safe dependency lookup (for example, `sensor.FromProvider(deps, "my-sensor")`).                             |
| `conf.ResourceName().AsNamed()`  | Create a `Named` implementation from config.                                                                     |
| `module.ModularMain(models...)`  | Convenience entry point for simple modules.                                                                      |
| `module.NewModuleFromArgs(ctx)`  | Create a module from CLI args (for custom entry points).                                                         |
| `module.NewLoggerFromArgs(name)` | Create a logger that routes to `viam-server`.                                                                    |

#### Composite models {#composite-functions}

These functions build and use [composite models](/build-modules/composite-models/), which serve more than one API.
They need `go.viam.com/rdk` v1.17.0 or later.

Use these in a module to build a composite:

<!-- prettier-ignore -->
| Function | Description |
| -------- | ----------- |
| `resource.RegisterMultiAPI(apis, model, registration)` | Register one model and constructor under every API in `apis`. Panics if `apis` is empty or includes more than one of arm, gantry, and gripper. |
| `resource.ExpandModel(model)` | Return one `resource.APIModel` for each API the model is registered under, for `module.ModularMain`. |
| `resource.Compose(subs...)` | Combine one part per API into one composite resource. Errors if no parts are given, two share an API, or their names differ. |
| `<api>.AsSub(res)` | Tag `res` as the part that serves that API (for example, `camera.AsSub(d)`), checking at compile time that it implements the API. |

Use these in client or module code to work with a composite:

<!-- prettier-ignore -->
| Function | Description |
| -------- | ----------- |
| `resource.NamedFromProvider(provider, name)` | Look up a resource by name alone. For a composite, returns one handle that serves every API. |
| `resource.APIsOf(res)` | Return the APIs a resource serves. |
| `resource.AsType[T]` | Called on a resource, return the part of it that serves the API with interface `T`, or a `TypeError` if it doesn't serve that API. |

## Resource interfaces (Python)

### Config validation

```python
@classmethod
def validate_config(cls, config: ComponentConfig) -> Tuple[Sequence[str], Sequence[str]]:
    # Return (required_deps, optional_deps)
    return [], []
```

### Constructor

```python
@classmethod
def new(cls, config: ComponentConfig,
        dependencies: Mapping[ResourceName, ResourceBase]) -> Self:
    instance = cls(config.name)
    # Parse config and resolve dependencies here.
    # new() runs on initial creation and on every config change.
    return instance
```

### Close

```python
async def close(self):
    # Clean up connections, stop background tasks, release hardware.
    # Must be idempotent (safe to call multiple times).
    pass
```

The default `close()` on `ResourceBase` is a no-op.

### EasyResource base class

For simple modules, inherit from both the API base class and `EasyResource` to
get default `new()`, `validate_config()`, and automatic model registration:

```python
from viam.components.sensor import Sensor
from viam.resource.easy_resource import EasyResource
from viam.module.module import Module


class MySensor(Sensor, EasyResource):
    MODEL = "my-org:my-module:my-sensor"

    async def get_readings(self, **kwargs):
        return {"temperature": 23.5}


if __name__ == '__main__':
    import asyncio
    asyncio.run(Module.run_from_registry())
```

The default `new()` on `EasyResource` only creates the instance and sets its name.
Before Python SDK v0.60.0, it also called `reconfigure(config, dependencies)` on the new
instance. If your module was written for an earlier version and reads its configuration in
`reconfigure()`, that method no longer runs when the resource is created. Override `new()`
and call `reconfigure()` from it yourself:

```python
@classmethod
def new(cls, config: ComponentConfig,
        dependencies: Mapping[ResourceName, ResourceBase]) -> Self:
    instance = cls(config.name)
    instance.reconfigure(config, dependencies)
    return instance
```

### Useful functions

| Function                          | Description                                                      |
| --------------------------------- | ---------------------------------------------------------------- |
| `Module.from_args()`              | Create a module from CLI args.                                   |
| `Module.run_from_registry()`      | Discover and register all imported resource classes, then start. |
| `Module.run_with_models(*models)` | Register explicit model classes, then start.                     |
| `getLogger(name)`                 | Create a logger (`from viam.logging import getLogger`).          |
| `config.attributes.fields`        | Access raw config attributes (no typed config equivalent to Go). |

### Python and Go defaults

The default behavior when you don't implement a method:

| To get this behavior   | Go                                       | Python                    |
| ---------------------- | ---------------------------------------- | ------------------------- |
| No-op close            | Embed `resource.TriviallyCloseable`      | Default on `ResourceBase` |
| Skip config validation | Embed `resource.TriviallyValidateConfig` | Default on `EasyResource` |

`viam-server` always rebuilds modular resources when their configuration
or dependencies change. It closes the existing resource instance and
creates a new one using the constructor. In-place reconfiguration is not
supported for modular resources in any language.

## Logging

From modules you can log at the resource level or at the machine level.
Resource-level logging is recommended because it makes it easier to identify
which component or service produced a message. Resource-level error logs also
appear in the **Error logs** section of each resource's configuration card.

{{< tabs >}}
{{% tab name="Python" %}}

```python
# Resource-level logging (recommended):
self.logger.debug("debug info")
self.logger.info("info")
self.logger.warn("warning info")
self.logger.error("error info")
self.logger.exception("error info", exc_info=True)
self.logger.critical("critical info")
```

For machine-level logging instead of resource-level:

```python
from viam.logging import getLogger

LOGGER = getLogger(__name__)

LOGGER.debug("debug info")
LOGGER.info("info")
LOGGER.warn("warning info")
LOGGER.error("error info")
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
func (c *component) someFunction(ctx context.Context, a int) {
  // Log with severity info:
  c.logger.CInfof(ctx, "performing some function with a=%v", a)
  // Log with severity debug (using value wrapping):
  c.logger.CDebugw(ctx, "performing some function", "a" ,a)
  // Log with severity warn:
  c.logger.CWarnw(ctx, "encountered warning for component", "name", c.Name())
  // Log with severity error without a parameter:
  c.logger.CError(ctx, "encountered an error")
}
```

Pass the `ctx` your method receives to the context-aware methods (`CInfof`, `CDebugf`, `CWarnw`, `CErrorw`, and so on).
When [tracing](/monitor/tracing/) is enabled, the log then carries the trace and span IDs of the request, so you can [find the logs for a request](/monitor/tracing/#find-the-logs-for-a-request).
Use the plain methods (`Infof`, `Debugf`, and so on) only where there is no `ctx`, such as in a background goroutine.

{{% /tab %}}
{{< /tabs >}}

To see debug-level logs, run `viam-server` with the `-debug` flag or
[configure debug logging](/reference/viam-server/#logging) for your
machine or individual resource.

## Common gotchas

**Put config-reading in the constructor.**
`viam-server` rebuilds your resource on every config change, so the
constructor runs on both initial creation and every reconfiguration. Read
config fields and resolve dependencies there; don't scatter that logic
across multiple methods.

**Clean up in `Close()`.**
If your resource starts background goroutines, opens connections, or holds
hardware handles, `Close()` must stop them. Leaked goroutines accumulate across
reconfigurations and can cause instability.
In Python, `close()` must be idempotent (it may be called more than once).

**Return the right dependency names from `Validate`.**
Dependencies listed as required in `Validate` (Go) or `validate_config`
(Python) must match actual resource names in the machine config. If the name
is wrong, `viam-server` waits for a resource that will never exist, and your
resource will not start. Use optional dependencies for resources that improve
functionality but aren't strictly needed.

## Module protocol

Modules communicate with `viam-server` over gRPC using the `ModuleService`
defined in `proto/viam/module/v1/module.proto`:

All RPCs are initiated by `viam-server` and handled by the module:

| RPC                   | Purpose                                                                                                                                            |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Ready`               | Handshake: module returns its supported API/model pairs.                                                                                           |
| `AddResource`         | Create a new resource instance from config.                                                                                                        |
| `ReconfigureResource` | No longer called by `viam-server`. Config changes go through `RemoveResource` + `AddResource` instead. The RPC name is retained for compatibility. |
| `RemoveResource`      | Destroy a resource instance.                                                                                                                       |
| `ValidateConfig`      | Validate config and return implicit dependencies.                                                                                                  |

The module also connects back to the parent `viam-server` to access other
resources (dependencies) on the machine.

## Request metadata (Go)

To send extra key-value data along with a request, such as a trace or job ID,
attach it to the request's context with the
`go.viam.com/rdk/utils/contextutils/metadata` package. The Go client,
`viam-server`, and Go modules forward this metadata on every gRPC call, so a
resource can read metadata that a client set, including across module
boundaries. It arrives only if every hop in between passes its `ctx` on to the
next call.

```go {class="line-numbers linkable-line-numbers"}
import "go.viam.com/rdk/utils/contextutils/metadata"

// In a client, or in a module before it calls a dependency:
ctx = metadata.Set(ctx, "job-id", "1234")
readings, err := tempSensor.Readings(ctx, nil)

// In the resource that handles the call:
func (s *mySensor) Readings(ctx context.Context, extra map[string]interface{}) (map[string]interface{}, error) {
    if jobID, ok := metadata.Get(ctx, "job-id"); ok {
        s.logger.CInfof(ctx, "reading for job %s", jobID)
    }
    // ...
}
```

| Function                             | Description                                             |
| ------------------------------------ | ------------------------------------------------------- |
| `metadata.Set(ctx, key, value, ...)` | Return a new context with the key-value pairs added.    |
| `metadata.Get(ctx, key)`             | Return the value for a key and whether it was found.    |
| `metadata.Delete(ctx, keys...)`      | Return a new context without the given keys.            |
| `metadata.FromContext(ctx)`          | Return a copy of all metadata as a `map[string]string`. |
| `metadata.All(ctx)`                  | Return an iterator over all metadata keys and values.   |

Use lowercase keys. On the wire, each key is sent as a gRPC metadata header
named `viam-metadata-<key>`, and gRPC lowercases header names, so a key set as
`JobID` arrives as `jobid`.

## meta.json schema

Every module has a `meta.json` file that describes the module to the registry.
The full schema is available at `https://dl.viam.dev/module.schema.json`.

```json
{
  "$schema": "https://dl.viam.dev/module.schema.json",
  "module_id": "my-org:my-module",
  "visibility": "private",
  "url": "https://github.com/my-org/my-module",
  "description": "Short description of the module.",
  "models": [
    {
      "api": "rdk:component:sensor",
      "model": "my-org:my-module:my-sensor",
      "short_description": "A short description of this model.",
      "markdown_link": "README.md#my-sensor"
    }
  ],
  "entrypoint": "run.sh",
  "first_run": "setup.sh",
  "markdown_link": "README.md",
  "build": {
    "setup": "./setup.sh",
    "build": "./build.sh",
    "path": "module.tar.gz",
    "arch": ["linux/amd64", "linux/arm64"]
  }
}
```

| Field                        | Type   | Required | Description                                                                                                                                                                                                  |
| ---------------------------- | ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `$schema`                    | string | No       | JSON Schema URL for editor validation.                                                                                                                                                                       |
| `module_id`                  | string | Yes      | `namespace:name` or `org-id:name`.                                                                                                                                                                           |
| `visibility`                 | string | Yes      | `private`, `public`, or `public_unlisted`.                                                                                                                                                                   |
| `url`                        | string | No       | Source repo URL. Required for cloud builds.                                                                                                                                                                  |
| `description`                | string | Yes      | Short description shown in the registry.                                                                                                                                                                     |
| `models`                     | array  | No       | List of API/model pairs the module provides. Deprecated: models are now inferred from the module binary.                                                                                                     |
| `models[].api`               | string | Yes      | Resource API (for example, `rdk:component:sensor`). For a model that serves more than one API, one of the values in `apis`.                                                                                  |
| `models[].apis`              | array  | No       | Every API a [composite model](/build-modules/composite-models/) serves (for example, `["rdk:component:camera", "rdk:component:movement_sensor"]`). The registry rejects a model whose `api` isn't in `apis`. |
| `models[].model`             | string | Yes      | Model triplet (for example, `my-org:my-module:my-sensor`).                                                                                                                                                   |
| `models[].short_description` | string | No       | Short model description (max 100 chars).                                                                                                                                                                     |
| `models[].markdown_link`     | string | No       | Path to model docs within the repo.                                                                                                                                                                          |
| `entrypoint`                 | string | Yes      | Path to the executable inside the archive.                                                                                                                                                                   |
| `first_run`                  | string | No       | Path to a one-time setup script. Runs before the entrypoint on first install and after version updates. See [First-run scripts](#first-run-scripts).                                                         |
| `markdown_link`              | string | No       | Path to README used as registry description.                                                                                                                                                                 |
| `build`                      | object | No       | Build configuration for local and cloud builds.                                                                                                                                                              |
| `build.setup`                | string | No       | One-time setup command (for example, install dependencies).                                                                                                                                                  |
| `build.build`                | string | No       | Build command (for example, `make module.tar.gz`).                                                                                                                                                           |
| `build.path`                 | string | No       | Path to built artifact. Default: `module.tar.gz`.                                                                                                                                                            |
| `build.arch`                 | array  | No       | Target platforms. Default: `["linux/amd64", "linux/arm64"]`.                                                                                                                                                 |
| `build.darwin_deps`          | array  | No       | Homebrew dependencies for macOS builds (for example, `["go", "pkg-config"]`).                                                                                                                                |
| `build.distro`               | string | No       | Linux distribution for cloud builds (for example, `bullseye`). Default: `focal` (Ubuntu 20.04).                                                                                                              |
| `applications`               | array  | No       | Viam applications provided by the module. See [Applications](#applications).                                                                                                                                 |

### Applications

If your module provides a [Viam application](/build-apps/overview/),
define it in the `applications` array in `meta.json`.

Each application object has the following properties:

| Property         | Type     | Description                                                                                                                                                                                                                                  |
| ---------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`           | string   | The application name, used in the application's URL (`name_publicnamespace.viamapps.com`). Must be all-lowercase, alphanumeric and hyphens only, cannot start or end with a hyphen, and must be unique within your organization's namespace. |
| `type`           | string   | `"single_machine"` or `"multi_machine"`. Whether the application can access one machine or multiple machines.                                                                                                                                |
| `entrypoint`     | string   | Path to the HTML entry point (for example, `"dist/index.html"`).                                                                                                                                                                             |
| `fragmentIds`    | []string | Fragment IDs a machine must contain to be selectable from the machine picker. Single-machine applications only.                                                                                                                              |
| `logoPath`       | string   | URL or relative path to the logo for the machine picker screen. Single-machine applications only.                                                                                                                                            |
| `customizations` | object   | Override branding on the authentication screen. Contains a `machinePicker` object with properties: `heading` (max 60 chars), `subheading` (max 256 chars).                                                                                   |

For example, if your organization namespace is `acme` and your application name
is `dashboard`, your application is accessible at:

```txt
https://dashboard_acme.viamapps.com
```

### Organization namespace

To make a module public or unlisted, your organization needs a
[public namespace](/organization/overview/#set-a-public-namespace). That section
covers naming rules and rename limits.

If you rename the namespace:

- Update the module code and `meta.json` for each module your organization owns
  to use the new namespace.
- (Recommended) Update the `model` field in machine configurations that
  reference the old namespace. Old references continue to work, but updating
  avoids confusion.

## CLI commands

All module CLI commands are under `viam module`. You must be logged in
(`viam login`) to use commands that interact with the registry.

### Create and generate

| Command                            | Description                                                            |
| ---------------------------------- | ---------------------------------------------------------------------- |
| `viam module create --name <name>` | Register a module in the registry and generate `meta.json`.            |
| `viam module generate`             | Scaffold a complete module, app, or module+app project with templates. |
| `viam module add-model`            | Add a new resource model to an existing module.                        |
| `viam module add-app`              | Add a web application to an existing Go module.                        |

`generate` flags: `--generate-type` (`module`, `app`, or `module+app`), `--name`,
`--language` (`python`, `go`, or `cpp`), `--visibility`,
`--public-namespace`, `--resource-subtype`, `--model-name`, `--register`,
`--app-name`, `--app-type`, `--dry-run`.

### Build

| Command                                      | Description                                       |
| -------------------------------------------- | ------------------------------------------------- |
| `viam module build local`                    | Run the build command from `meta.json` locally.   |
| `viam module build start --version <semver>` | Start a cloud build for all configured platforms. |
| `viam module build list`                     | List cloud build jobs and their status.           |
| `viam module build logs --id <build-id>`     | Stream logs from a cloud build job.               |

`build start` flags: `--ref` (git ref, default: `main`), `--platforms`,
`--token` (for private repos), `--workdir`, `--from-source` (upload local
source instead of building from a git ref), `--path`, `--wait`,
`--no-progress`.

During builds, the environment variables `VIAM_BUILD_OS` and `VIAM_BUILD_ARCH`
are set to the target platform. See [Environment variables](#environment-variables).

### Upload and update

| Command                                                       | Description                                              |
| ------------------------------------------------------------- | -------------------------------------------------------- |
| `viam module upload --version <semver> --platform <platform>` | Upload a built archive to the registry.                  |
| `viam module update`                                          | Push updated `meta.json` to the registry.                |
| `viam module update-models --binary <path>`                   | Auto-detect models from a binary and update `meta.json`. |
| `viam module download --id <module-id>`                       | Download a module from the registry.                     |

`upload` flags: `--tags` (platform constraints), `--force` (skip validation),
`--upload` (path to archive).

### Development loop

| Command                                   | Description                                                 |
| ----------------------------------------- | ----------------------------------------------------------- |
| `viam module reload-local --part-id <id>` | Build locally, transfer to machine, configure, and restart. |
| `viam module reload --part-id <id>`       | Build in cloud; machine downloads the package directly.     |
| `viam module restart --part-id <id>`      | Restart a running module without rebuilding.                |

`reload` flags: `--part-id` (target machine part), `--path` (root of git
repo to build), `--annotation` (text note describing the purpose of this
reload build), `--module` (path to `meta.json`, whose module ID identifies
the module to reload), `--model-name` (add a resource to config with this
model triple), `--resource-name` (name the resource instance),
`--cloud-config` (path to `viam.json`, alternative to `--part-id`),
`--workdir` (subdirectory containing `meta.json`).

`reload-local` flags: `--part-id` (target machine part), `--file` (path to a
pre-built tarball; implies `--no-build`, does not require `build.path` in
`meta.json`), `--no-build` (skip build), `--local` (run entrypoint directly
on localhost instead of bundling), `--module` (path to `meta.json`),
`--model-name` (add a resource to config with this model triple),
`--resource-name` (name the resource instance), `--cloud-config` (path to
`viam.json`, alternative to `--part-id`), `--workdir` (subdirectory
containing `meta.json`), `--home` (override the remote machine's home
directory), `--no-progress` (hide transfer progress). The module ID in
`meta.json` determines which module is configured and restarted.

## Environment variables

### Runtime

These environment variables are available inside a running module process
(including [first-run scripts](#first-run-scripts)):

| Variable           | Description                                     |
| ------------------ | ----------------------------------------------- |
| `VIAM_MODULE_NAME` | The module's name from config.                  |
| `VIAM_MODULE_DATA` | Path to the module's persistent data directory. |
| `VIAM_MODULE_ROOT` | Parent directory of the module executable.      |
| `VIAM_MODULE_ID`   | Registry module ID (registry modules only).     |
| `VIAM_HOME`        | Path to the Viam home directory (`~/.viam`).    |

### Cloud-connected

When the machine is connected to Viam Cloud, these additional variables are
available inside the module process:

| Variable               | Description                                            |
| ---------------------- | ------------------------------------------------------ |
| `VIAM_API_KEY`         | API key (if an API key auth handler is configured).    |
| `VIAM_API_KEY_ID`      | API key ID (if an API key auth handler is configured). |
| `VIAM_MACHINE_ID`      | Cloud machine ID.                                      |
| `VIAM_MACHINE_PART_ID` | Cloud machine part ID.                                 |
| `VIAM_MACHINE_FQDN`    | Machine's fully qualified domain name.                 |
| `VIAM_LOCATION_ID`     | Cloud location ID.                                     |
| `VIAM_PRIMARY_ORG_ID`  | Primary organization ID.                               |

Custom environment variables can be added in the module's machine config under
the `env` field.

### Build-time

The following variables are set during [cloud builds](#build), not at runtime:

| Variable          | Description                                               |
| ----------------- | --------------------------------------------------------- |
| `VIAM_BUILD_OS`   | Target operating system (for example, `linux`, `darwin`). |
| `VIAM_BUILD_ARCH` | Target architecture (for example, `amd64`, `arm64`).      |

### Server-side

Environment variables that control how `viam-server` starts and manages modules, including `VIAM_MODULE_STARTUP_TIMEOUT` and `VIAM_RESOURCE_CONFIGURATION_TIMEOUT`, are documented in [viam-server environment variables](/reference/viam-server/#environment-variables). `viam-server` reads these variables itself rather than setting them in a module's process environment.

## Supported platforms

| Platform        | Cloud build support                       |
| --------------- | ----------------------------------------- |
| `linux/amd64`   | Yes                                       |
| `linux/arm64`   | Yes                                       |
| `linux/arm32v6` | No                                        |
| `linux/arm32v7` | No                                        |
| `darwin/amd64`  | No                                        |
| `darwin/arm64`  | Yes                                       |
| `windows/amd64` | Yes                                       |
| `any`           | No (use for platform-independent modules) |

## Registry validation rules

| Rule                    | Constraint                                                                                                                                                                                                                                                                                                                                                                                         |
| ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Module name             | 1-200 characters, `^[a-zA-Z0-9][-\w]*$` (must start with alphanumeric; may contain hyphens, underscores, letters, digits)                                                                                                                                                                                                                                                                          |
| Module version          | Semantic versioning 2.0.0 (for example, `1.2.3`)                                                                                                                                                                                                                                                                                                                                                   |
| Package name            | `^[\w-]+$`                                                                                                                                                                                                                                                                                                                                                                                         |
| Metadata fields         | Max 16 key-value pairs                                                                                                                                                                                                                                                                                                                                                                             |
| Metadata key/value size | Max 500 KB each                                                                                                                                                                                                                                                                                                                                                                                    |
| Compressed package      | Max 50 GB                                                                                                                                                                                                                                                                                                                                                                                          |
| Decompressed contents   | Max 250 GB                                                                                                                                                                                                                                                                                                                                                                                         |
| Single file in package  | Max 25 GB                                                                                                                                                                                                                                                                                                                                                                                          |
| Model namespace         | Must match org namespace if org has one. Cannot use reserved namespace `rdk`.                                                                                                                                                                                                                                                                                                                      |
| Model triplet           | Must be unique within the organization. A module can't declare a model triplet that another module in the same organization declares, either in its current metadata or in any version that hasn't been deleted. Module updates, uploads, and cloud builds that declare such a model fail with `The model <model> already exists in organization <org-id> on the <visibility> module <module-id>`. |
| Public modules          | Require org to have a public namespace. Cannot use `public_unlisted` → `private` if external orgs are using the module.                                                                                                                                                                                                                                                                            |
