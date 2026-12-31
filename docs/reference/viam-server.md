---
title: "viam-server reference"
linkTitle: "viam-server"
weight: 6
layout: "docs"
type: "docs"
description: "viam-server is the open-source, on-machine portion of the Viam platform."
capabilities: ["viam-server"]
diataxis: reference
date: "2026-04-17"
aliases:
  - /operate/reference/viam-server/
  - /operate/reference/viam-server/manage-viam-server/
  - /operate/reference/viam-server/debug-endpoints/
  - /operate/reference/viam-server/local-configuration-file/
  - /reference/platform/viam-server/
  - /reference/platform/viam-server/manage-viam-server/
  - /reference/platform/viam-server/debug-endpoints/
  - /architecture/viam-server/
  - /architecture/rdk/
  - /internals/rdk/
  - /internals/local-configuration-file/
  - /product-overviews/rdk
  - /build/program/rdk
  - /installation/manage-viam-server/
  - /get-started/installation/manage-viam-server/
  - /dev/reference/glossary/viam-server/
---

The `viam-server` executable runs on a computer and manages hardware, software, and data for a machine.
`viam-server` is built from the open-source [Robot Development Kit (RDK)](https://github.com/viamrobotics/rdk).
If you are working with microcontrollers, [`viam-micro-server`](/reference/device-setup/setup-micro/) is a lightweight version of `viam-server` which can run on resource-limited embedded systems that cannot run the fully-featured `viam-server`.

To use Viam with a machine, you create a configuration specifying which hardware and software the machine consists of.
`viam-server` then manages and runs the drivers for the configured {{< glossary_tooltip term_id="resource" text="resources" >}}.

Overall, `viam-server` manages:

- [Communication](#communication)
- [Start-up](#start-up)
- [Reconfiguration](#reconfiguration)
- [Maintenance windows](#maintenance-window)
- [Shutdown](#shutdown)
- [Logging](#logging)

## Communication

`viam-server` handles all {{< glossary_tooltip term_id="grpc" text="gRPC" >}} and {{< glossary_tooltip term_id="webrtc" >}} communication for connecting machines to the cloud or for connecting to other parts of your machine.

All communication happens securely over HTTPS using secret tokens that are in the machine's config.

## Lifecycle

### Start-up

The machine setup steps copy your machine's credentials to your machine.
When you turn on your machine, `viam-server` starts up and uses the provided credentials to fetch its configuration from Viam.

`viam-server` ensures that any configured {{< glossary_tooltip term_id="module" text="modules" >}}, {{< glossary_tooltip term_id="resource" text="built-in resources" >}} and {{< glossary_tooltip term_id="modular-resource" text="modular resources" >}} are loaded on startup.
`viam-server` handles [dependency](/build-modules/dependencies/) management between resources.

After start-up, `viam-server` manages:

- the connections to hardware,
- the running services, and
- the {{< glossary_tooltip term_id="module" text="modules" >}} that provide the {{< glossary_tooltip term_id="modular-resource" text="modular resources" >}}.

### Reconfiguration

Once the machine has a configuration, it caches it locally (in a file at <FILE>~/.viam/cached_cloud_config\_\<PART-ID\>.json</FILE>).
If `viam-server` can't fetch its configuration from Viam when it starts, for example because the machine is offline, it starts with the cached config instead.
The cached config doesn't expire, so your machine does not need to stay connected to Viam after it has obtained its configuration file.

`viam-server` v1.14.0 and later also cache the access token they receive when they authenticate to Viam, in the <FILE>~/.viam/grpc/</FILE> directory, which only the user running `viam-server` can read.
If authenticating fails later, for example while Viam's authentication service is down, `viam-server` connects to Viam with the cached token instead, so the machine stays connected to the cloud.
Protect this directory as you would the machine's credentials file (<FILE>/etc/viam.json</FILE> by default on Linux).

If it is online, the machine automatically checks for new configurations every 15 seconds.
When you or your collaborators change the configuration of a machine, `viam-server` automatically synchronizes the configuration to your machine and updates the running resources.

Reconfiguration of individual resources happens concurrently if there are no configured dependencies for any resources.
If there are configured dependencies, resources are reconfigured in groups.

You can see configuration changes made by yourself or by your collaborators by clicking the **...** (**Machine actions**) button next to the machine's name and selecting **Configuration history**, or by selecting **View history** from a part's **...** menu on the **CONFIGURE** tab.
You can also revert to an earlier configuration from the history page.

{{% hiddencontent %}}
If you want to force a reconfiguration of a resource, you can click the **Disable** button in the resource menu, save, and then re-enable the resource.

Alternatively, if you are having issues with a module, try **Restart** in the module's **...** menu on the **CONFIGURE** tab.
{{% /hiddencontent %}}

### Maintenance window

There are a few updates that may make your machine temporarily unavailable:

- [`viam-agent` updating itself](/reference/viam-agent/#version-control)
- [`viam-agent` updating `viam-server`](/reference/viam-agent/#version-control)
- configuration updates

To avoid performing these updates until your machine is ready for maintenance, you can define a maintenance window.
A maintenance window consists of one or multiple conditions that determine if maintenance is currently allowed.

{{< alert title="Important" color="note" >}}
A maintenance window doesn't only control version upgrades.
While maintenance isn't allowed, `viam-server` also holds changes to the machine's configuration, such as adding a component, editing a service's attributes, or removing a module.
You can still save these changes, but the machine keeps running its current configuration and applies them when maintenance is next allowed.
For the few changes that still apply, see [When maintenance is allowed](#when-maintenance-is-allowed).
{{< /alert >}}

To configure a maintenance window, you need to create a sensor that returns true when your maintenance conditions are met and false otherwise.

To set one up in the Viam app, see [Configure a maintenance window](/fleet/manage-versions/#configure-a-maintenance-window).
In your machine's JSON configuration, a maintenance window has the following form:

```json
// components: [ ... ],
// services: [ ... ],
maintenance : {
   "sensor_name" : string,
   "maintenance_allowed_key" : string,
   "follow_part" : object, // optional; replaces the two fields above
   "disabled" : boolean // optional
}
```

<!-- prettier-ignore -->
| Attribute | Type | Required? | Description |
| --------- | ---- | --------- | ----------- |
| `sensor_name` | string | Required unless `follow_part` is set | The full name of the sensor that provides the information if it is safe to update a machine's configuration. For example `rdk:component:sensor/sensor1`. Ignored when `follow_part` is set. |
| `maintenance_allowed_key` | string | Required unless `follow_part` is set | The key of the key value pair for the reading returned by the sensor. |
| `follow_part` | object | Optional | Instead of `sensor_name` and `maintenance_allowed_key`, follow another part's maintenance window: an object with the part's `address` and `auth`, in the same form as a remote part's. Requires `viam-server` v1.18.0 or later. See [Follow another part's maintenance window](/fleet/manage-versions/#follow-another-parts-maintenance-window). |
| `disabled` | boolean | Optional | If `true`, the maintenance window stays in the saved configuration, but Viam leaves it out of the configuration the machine receives, so the machine applies changes as if it had no maintenance window. In the Viam app, select **Disable** or **Enable** in the maintenance card's **...** menu. Default: `false`. |

#### When maintenance is allowed

`viam-server` decides whether maintenance is allowed as follows:

- **No maintenance window:** reconfiguring is always allowed. Configuration changes apply as soon as the machine receives them.
- **Sensor returns `true` or `false`:** reconfiguring is allowed or held, respectively.
- **Sensor errors:** if the sensor's `Readings` call returns an error or takes longer than 5 seconds, the readings don't contain `maintenance_allowed_key`, or the value isn't a boolean, reconfiguring is held. `viam-server` logs `Reconfigure NOT allowed due to error` with the reason.
- **Sensor not found:** if `sensor_name` isn't in a supported format or names a sensor that isn't on the machine, reconfiguring is allowed, and `viam-server` logs the problem.
- **`follow_part` set:** `viam-server` ignores `sensor_name` and `maintenance_allowed_key` and asks the followed part for its maintenance status. Reconfiguring is allowed or held as that part reports. If the followed part can't be reached within 10 seconds, reconfiguring is held. If the followed part runs a `viam-server` too old to report maintenance status, reconfiguring is allowed, and `viam-server` logs an error asking you to upgrade it.

`viam-server` checks the maintenance window in the incoming configuration, not the one it's running. If you remove the maintenance window, or point it at a sensor that allows maintenance, the configuration that makes that change applies right away.
While reconfiguring is held, `viam-server` still applies cloud, authentication, and network changes, and blocks [module restarts](/fleet/manage-versions/#maintenance-windows) that you request, returning `maintenance window blocking module restart`.

`viam-agent` restarts `viam-server`, for example to update it, only when reconfiguring is allowed and `viam-server` isn't in the middle of a reconfiguration.
This applies with or without a maintenance window.

### Shutdown

During machine shutdown, `viam-server` handles modular resource instances similarly to built-in resource instances - it signals them for shutdown in topological (dependency) order.

## Logging

Log messages appear under the **LOGS** tab for a machine.

The default log level for `viam-server` and any running resources is `"Info"`.
Logs are stored for 30 days before they are deleted.

To change the log level for an individual resource, click the **...** menu on the resource, select **Set log level**, and choose **Debug**, **Info**, **Warn**, or **Error**.
This sets the `log_configuration` option in the resource's JSON configuration, which you can also edit directly:

```json
"log_configuration": {
    "level": "Debug"
},
"attributes": { ... }
```

For modular resources, you must instead set the `log_level` attribute on the module itself:

```json {class="line-numbers linkable-line-numbers" data-line="3"}
"module_id": "viam:raspberry-pi",
"version": "1.9.0",
"log_level":  "debug"
```

Alternatively, you can configure logs for all machine resources, inside your machine config.
To specify the log level for a specific resource, add the `log` field to your machine config:

For example:

```json
"components": [ ... ]
"log": [
    {
    "pattern": "rdk.components.arm",
    "level": "debug",
    }, {
    "pattern": "rdk.services.*",
    "level": "debug",
    }, {
    "pattern": "<module-name>",
    "level": "debug",
    }
]
```

<!-- prettier-ignore -->
| Attribute | Description |
| --------- | ----------- |
| `pattern` | A regular expression (regex) pattern matching one or more resources. |
| `level` | The log level: `"debug"`, `"info"`, `"warn"`, or `"error"`. |

Patterns are processed from top to bottom.
If multiple patterns apply, the last pattern to be processed will apply.
If log configurations are applied at a resource level using the `log_configuration` field, these take precedence over log levels applied in the `log` field of the machine configuration.

{{% expand "Click to view full configuration example" %}}

```json {class="line-numbers linkable-line-numbers" data-line="10-18"}
{
  "components": [
    {
      "name": "camera1",
      "api": "rdk:component:camera",
      "model": "fake"
    }
  ],
  "services": [],
  "log": [
    {
      "pattern": "rdk.resource_manager",
      "level": "info"
    },
    {
      "pattern": "rdk.resource_manager.*",
      "level": "debug"
    }
  ]
}
```

{{% /expand%}}

### Disable log deduplication

By default, `viam-server` deduplicates log messages that are deemed noisy.
A log is deemed noisy after the same message is logged more than 3 times within one minute.

Log deduplication is automatically disabled when debug logging is active, whether you enable logging with `"debug": true` in your machine's configuration or with the `-debug` command-line flag.
You do not need to set `disable_log_deduplication` separately when running in debug mode.

To disable log deduplication without enabling debug mode, set `disable_log_deduplication` in your machine's configuration:

```json
"disable_log_deduplication": true
```

{{% expand "Click to view full configuration example" %}}

```json {class="line-numbers linkable-line-numbers" data-line="10"}
{
  "components": [
    {
      "name": "camera1",
      "api": "rdk:component:camera",
      "model": "fake"
    }
  ],
  "services": [],
  "disable_log_deduplication": true
}
```

{{% /expand%}}

### Delete machine logs

You cannot delete machine logs.
If your machine has generated a large amount of logs and you are concerned about the cost, you can:

1. Copy the machine's configuration to a new machine.
2. Delete the old machine.

If you delete a machine you will not be charged for the remainder of the 30 days until logs from that machine are deleted.

### Debugging

You can enable debug level logs in two ways:

- Start `viam-server` with the `-debug` option.
- Add `"debug": true` to the machine's configuration:

  ```json
  {
    "debug": true,
    "components": [{ ... }]
  }
  ```

Enabling debug level logs will take precedence over all logging configuration set using the `log` field on a machine or the `log_configuration` field on a resource.

## Core options

<!-- prettier-ignore -->
| Option | Description |
| ------ | ----------- |
| `-allow-insecure-creds` | Allow connections to send credentials over plaintext. |
| `-config <filename>` | The machine configuration file containing machine cloud credentials or a full configuration. |
| `-cpuprofile string` | Write CPU profile to file. |
| `-debug` | Enable debug level logs. |
| `-disable-mdns` | Disable server discovery through multicast DNS. |
| `-ftdc` | Enable fulltime data capture for diagnostics. Default: `true`. |
| `-log-file <filename>` | Write logs to a file with log rotation. |
| `-network-check` | Only runs normal network checks. |
| `-no-tls` | Starts an insecure HTTP server without TLS certificates even if one exists. |
| `-output-telemetry` | Print metrics to the console every 10 seconds. To print traces, set `"console": true` in the machine's [`tracing` configuration](/monitor/tracing/). To export OpenTelemetry metrics to an OTLP collector, see [Export metrics](/monitor/tracing/#export-metrics). |
| `-reveal-sensitive-config-diffs` | Show config diffs. |
| `-untrusted-env` | Disable processes and shell from running in an untrusted environment. |
| `-version` | Print version. |
| `-webprofile` | Include profiler in HTTP server. |
| `-webrtc` | Force WebRTC connections instead of direct connections. Default: `true`. |

## Environment variables

You can set the following environment variables to configure `viam-server` behavior without command-line flags. On machines that `viam-agent` manages, set them through the agent's [`viam_server_env`](/reference/viam-agent/#set-viam-server-environment-variables) setting.

<!-- prettier-ignore -->
| Variable | Description |
| -------- | ----------- |
| `VIAM_HOME` | Path to the directory where `viam-server` stores cached files and module data. Defaults to `~/.viam`. |
| `VIAM_CONFIG_READ_TIMEOUT` | Override the default 15-second timeout for reading the machine configuration, for example `30s` or `1m`. |
| `VIAM_RESOURCE_REQUESTS_LIMIT` | Override the default limit of 100 concurrent gRPC requests allowed per resource. |
| `VIAM_MODULE_STARTUP_TIMEOUT` | Override the default 5-minute module startup timeout, for example `10m` or `30s`. |
| `VIAM_RESOURCE_CONFIGURATION_TIMEOUT` | Override the default 2-minute per-resource configuration timeout. |
| `VIAM_LOGFILE` | Path to a log file. `viam-server` writes logs to this file in addition to standard output. This differs from the `-log-file` flag, which writes to the file instead of standard output. |
| `VIAM_NO_WINDOWS_EVENT_LOGGER` | If set to any value, disables writing logs to the Windows Event Logger and Event Tracing for Windows (ETW). Only relevant on Windows. |
| `VIAM_ENABLE_DISK_SPACE_BLOCK` | If set to `true` (or any value starting with `t`, `T`, or `1`), `viam-server` refuses to download, copy, or unpack a package or module when doing so would leave less than 10MB free on the target volume. When unset (the default), `viam-server` logs a warning about low disk space and proceeds. `viam-agent` has a separate setting for its own downloads. |
| `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT` | URL of an OTLP collector, including the scheme, such as `http://localhost:4317`. When set, `viam-server` v1.16.0 and later exports OpenTelemetry metrics to it over OTLP gRPC. A value without a scheme, such as `localhost:4317`, is rejected and nothing is exported. See [Export metrics](/monitor/tracing/#export-metrics). |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | Fallback for `OTEL_EXPORTER_OTLP_METRICS_ENDPOINT`, used when that variable is unset. Takes the same URL format. |

## Install `viam-server` without the web UI

{{% alert title="Tip" color="tip" %}}
For a guided walkthrough using the Viam app, see [Set up your first machine](/set-up-a-machine/first-machine/).
For a complete command-line workflow starting from creating the machine, see [Set up machines with the CLI](/set-up-a-machine/with-cli/).
{{% /alert %}}

To connect `viam-server` to Viam Cloud without the web UI, you need the machine part's ID (`<PART_ID>`) and the part's cloud credentials file (`viam.json`).
You can find `<PART_ID>` with `viam machines part list --machine=<machine-id>`.

If you're signed in to the [Viam CLI](/cli/overview/#authenticate) with `viam login`, download `viam.json` with your CLI session:

```sh {class="command-line" data-prompt="$"}
curl -fsSL \
  -H "Authorization: Bearer $(viam login print-access-token)" \
  "https://app.viam.com/api/json1/config?id=<PART_ID>&client=true" \
  -o viam.json
```

Otherwise, use an [API key](/organization/api-keys/) (`<KEY_ID>` and `<KEY>`) that can access your machine:

```sh {class="command-line" data-prompt="$"}
curl -fsSL \
  -H "key_id:<KEY_ID>" \
  -H "key:<KEY>" \
  "https://app.viam.com/api/json1/config?id=<PART_ID>&client=true" \
  -o viam.json
```

The `viam-agent` install commands below can download `viam.json` for you from an API key.
If you already downloaded it, copy it to <FILE>/etc/viam.json</FILE> and omit the `VIAM_*` variables.

`viam machines part config` prints the part's component and service configuration, not the cloud credentials file (`viam.json`) that `viam-server -config` expects.

{{< tabs >}}
{{% tab name="Linux (Aarch64)" %}}

To install `viam-agent` and `viam-server` as a `systemd` service and fetch `/etc/viam.json` automatically:

```sh {id="terminal-prompt" class="command-line" data-prompt="$"}
sudo /bin/sh -c "FORCE=1 VIAM_API_KEY_ID=<KEY_ID> VIAM_API_KEY=<KEY> VIAM_PART_ID=<PART_ID>; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

The `viam-agent` and `viam-server` binaries are installed at <FILE>/opt/viam/bin/viam-agent</FILE> and <FILE>/opt/viam/bin/viam-server</FILE>.
If `/etc/viam.json` is already present on the machine, you can omit the `VIAM_*` variables.
The `systemd` service is named `viam-agent`, and it starts `viam-server`, so restart or stop `viam-agent` (`sudo systemctl restart viam-agent`), not `viam-server`. See [Restart viam-agent](/reference/viam-agent/#restart-viam-agent).

To run `viam-server` directly without `viam-agent` (for example, in a container without `systemd`), download the standalone binary and start it with your downloaded `viam.json`:

```sh {class="command-line" data-prompt="$"}
curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-server/viam-server-stable-aarch64 -o viam-server && chmod 755 viam-server
./viam-server -config viam.json
```

{{% /tab %}}
{{% tab name="Linux (x86_64)" %}}

To install `viam-agent` and `viam-server` as a `systemd` service and fetch `/etc/viam.json` automatically:

```sh {id="terminal-prompt" class="command-line" data-prompt="$"}
sudo /bin/sh -c "FORCE=1 VIAM_API_KEY_ID=<KEY_ID> VIAM_API_KEY=<KEY> VIAM_PART_ID=<PART_ID>; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

The `viam-agent` and `viam-server` binaries are installed at <FILE>/opt/viam/bin/viam-agent</FILE> and <FILE>/opt/viam/bin/viam-server</FILE>.
If `/etc/viam.json` is already present on the machine, you can omit the `VIAM_*` variables.
The `systemd` service is named `viam-agent`, and it starts `viam-server`, so restart or stop `viam-agent` (`sudo systemctl restart viam-agent`), not `viam-server`. See [Restart viam-agent](/reference/viam-agent/#restart-viam-agent).

To run `viam-server` directly without `viam-agent` (for example, in a container without `systemd`), download the standalone binary and start it with your downloaded `viam.json`:

```sh {class="command-line" data-prompt="$"}
curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-server/viam-server-stable-x86_64 -o viam-server && chmod 755 viam-server
./viam-server -config viam.json
```

{{% /tab %}}
{{% tab name="macOS" %}}

The standard macOS installation uses Homebrew and works on both Apple Silicon and Intel Macs without a root daemon:

```bash {class="line-numbers linkable-line-numbers"}
brew trust viamrobotics/brews && brew tap viamrobotics/brews && brew install viam-server
```

The `viam-server` binary is installed at <FILE>/opt/homebrew/bin/viam-server</FILE> on Apple Silicon and at <FILE>/usr/local/bin/viam-server</FILE> on Intel Macs.
The tap ships bottles for Apple Silicon only, so on an Intel Mac Homebrew builds `viam-server` from source, which takes considerably longer.

After downloading `viam.json` with the `curl` command above, you can run `viam-server` in the foreground:

```sh {class="command-line" data-prompt="$"}
viam-server -config viam.json
```

To run `viam-server` in the background as a Homebrew `launchd` service, copy `viam.json` into the Homebrew config directory and start the service:

```sh {class="command-line" data-prompt="$"}
cp viam.json "$(brew --prefix)/etc/viam.json"
brew services start viam-server
```

The service restarts `viam-server` if it exits and writes logs to <FILE>$(brew --prefix)/var/log/viam-server.log</FILE>.
To restart or stop the service:

```sh {class="command-line" data-prompt="$"}
brew services restart viam-server
brew services stop viam-server
```

If you installed `viam-agent` instead, restart or stop `viam-agent`, not `viam-server`. See [Restart viam-agent](/reference/viam-agent/#restart-viam-agent).
Upgrade Homebrew installs yourself with `brew upgrade viam-server`; nothing updates them from the cloud.

On Apple Silicon Macs, [`viam-agent`](/reference/viam-agent/) is also available if you want cloud-managed version updates and a system-level `launchd` daemon (`com.viam.agent`). Intel Macs are not supported by `viam-agent`:

```sh {class="command-line" data-prompt="$"}
sudo /bin/sh -c "FORCE=1 VIAM_API_KEY_ID=<KEY_ID> VIAM_API_KEY=<KEY> VIAM_PART_ID=<PART_ID>; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

This installs `viam-agent` and `viam-server` under <FILE>/opt/viam/bin/</FILE>, saves credentials to <FILE>/etc/viam.json</FILE>, and writes logs to <FILE>/var/log/viam-agent.log</FILE>.

{{% /tab %}}
{{% tab name="Windows Subsystem for Linux (WSL)" %}}

Download the Linux `x86_64` binary and start it with the `viam.json` file downloaded with `curl` above:

```bash {class="line-numbers linkable-line-numbers"}
curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-server/viam-server-stable-x86_64 -o viam-server && chmod 755 viam-server
./viam-server -config viam.json
```

{{% /tab %}}
{{% tab name="Windows native" %}}

To install `viam-agent` on native Windows, open **Command Prompt as administrator** and run the following command.
Replace `<KEY_ID>` and `<KEY>` with an [API key](/organization/api-keys/) that can access your machine, and `<PART_ID>` with your machine part's ID.
To copy the part ID from the Viam app, click the **Live** / **Offline** status dropdown at the top of your machine's page, then click **Part ID**, or run `viam machines part list --machine=<machine-id>`.

```bat {class="line-numbers linkable-line-numbers"}
mkdir C:\etc 2>nul & curl -fsSL -H "key_id:<KEY_ID>" -H "key:<KEY>" "https://app.viam.com/api/json1/config?id=<PART_ID>&client=true" -o C:\etc\viam.json && curl -fsSL "https://storage.googleapis.com/packages.viam.com/apps/viam-agent/viam-agent-stable-windows-x86_64.msi" -o "%TEMP%\viam-agent.msi" && msiexec /i "%TEMP%\viam-agent.msi" /qn /norestart
```

This command fetches the machine credentials, downloads the installer, and installs `viam-agent` silently.
Use Cmd, not PowerShell.

The `viam-agent` and `viam-server` binaries are installed at <FILE>C:\opt\viam\cache</FILE>.
`viam-agent` runs as a Windows service named `viam-agent`, which starts `viam-server`. There is no separate `viam-server` service. See [Restart viam-agent](/reference/viam-agent/#restart-viam-agent).

{{% /tab %}}
{{< /tabs >}}

### Install a specific version of `viam-server`

In some cases, you may need to install an older version of `viam-server`.

{{< tabs name="Install specific version of viam-server" >}}
{{% tab name="Linux" %}}

For Linux systems, the recommended approach to install an older version is to build from source:

```sh {class="command-line" data-prompt="$"}
# Clone the RDK repository
git clone https://github.com/viamrobotics/rdk.git

# Change to the RDK directory
cd rdk

# Check out a specific version tag (replace v0.46.0 with your desired version)
git checkout v0.46.0

# Build the server
make server

# The binary will be available in the bin directory for your architecture
cd bin/Linux-amd64  # or Linux-arm64 for ARM-based systems
```

You can then run the server directly:

```sh {class="command-line" data-prompt="$"}
sudo ./viam-server -config /path/to/your/config.json
```

{{% /tab %}}
{{% tab name="macOS" %}}

There are two approaches to installing an older version of `viam-server` on macOS:

### Option 1: Build from source

The most reliable way to install a specific version of `viam-server` is to clone the RDK repository at a specific tag and build it yourself:

```sh {class="command-line" data-prompt="$"}
# Clone the RDK repository
git clone https://github.com/viamrobotics/rdk.git

# Change to the RDK directory
cd rdk

# Check out a specific version tag (replace v0.46.0 with your desired version)
git checkout v0.46.0

# Build the server
make server

# The binary will be available in the bin directory for your architecture
cd bin/Darwin-arm64  # Use the folder matching your architecture
```

You can then run the server directly:

```sh {class="command-line" data-prompt="$"}
./viam-server -config /path/to/your/config.json
```

### Option 2: Use an older version of the Homebrew tap

If you've already installed `viam-server` with Homebrew, you can try checking out an older version of the Viam Homebrew tap:

```sh {class="command-line" data-prompt="$"}
# Navigate to the Homebrew tap directory
cd /opt/homebrew/Library/Taps/viamrobotics/homebrew-brews/

# Check out an older version of the tap
git checkout <older-commit-hash>

# Reinstall viam-server
brew reinstall viam-server
```

Note that this method may not work for versions that are too old, as Homebrew doesn't officially support installing older versions of dependencies. If the version you need is significantly older, building from source (Option 1) is recommended.

{{% /tab %}}
{{< /tabs >}}

## Next steps

{{< cards >}}
{{% card link="/reference/apis/" %}}
{{% card link="/hardware/configure-hardware/" %}}
{{% card link="/set-up-a-machine/" %}}
{{< /cards >}}
