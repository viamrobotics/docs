---
linkTitle: "viam-agent"
title: "viam-agent reference"
weight: 5
layout: "docs"
type: "docs"
description: "Reference for viam-agent: installation, subsystems, version control, advanced settings, system configuration, and network management."
capabilities: ["viam-agent"]
diataxis: reference
date: "2026-04-17"
aliases:
  - /manage/reference/viam-agent/
  - /manage/reference/viam-agent/manage-viam-agent/
  - /configure/agent/
  - /dev/reference/glossary/viam-agent/
---

`viam-agent` is the on-device service manager for Viam. It runs as a system service on 64-bit Linux (`systemd`), Windows (Windows service), and Apple Silicon macOS (`launchd`), and handles up to four responsibilities:

- **Managing `viam-server`**: downloading, installing, starting, and restarting `viam-server` as versions change (all supported platforms).
- **Provisioning**: creating a WiFi hotspot or Bluetooth service on first boot so end users can provide network credentials and connect the machine to Viam Cloud (Linux only).
- **System configuration**: managing OS-level settings like automatic package updates and log forwarding (Linux; on Windows, OS updates only).
- **Network management**: configuring WiFi networks, monitoring connectivity, and re-entering provisioning mode when connectivity is lost (Linux only).

`viam-agent` polls Viam Cloud on a regular interval (minimum 5 seconds, configurable by the cloud) for configuration updates. When the cloud sends new settings, `viam-agent` applies them locally.

## Installation

On 64-bit Linux (`aarch64` or `x86_64`) and Apple Silicon macOS (`arm64`), the install script downloads `viam-agent`, fetches the machine's cloud credentials to `/etc/viam.json`, and configures the system service (`systemd` on Linux, `launchd` on macOS):

```sh {class="command-line" data-prompt="$"}
sudo /bin/sh -c "VIAM_API_KEY_ID=<KEYID> VIAM_API_KEY=<KEY> VIAM_PART_ID=<PARTID>; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

When setting up a Linux machine from the Viam app, copy the pre-filled command from your machine's setup page.
For scripted or CLI-based setup, either pass your own API key and part ID, or put a `viam.json` downloaded with your CLI session at `/etc/viam.json` and omit the `VIAM_*` variables.
Include `FORCE=1` to skip interactive confirmation prompts.
See [Set up machines with the CLI](/set-up-a-machine/with-cli/).

On macOS, the Viam app recommends installing `viam-server` with Homebrew instead of `viam-agent`.
`viam-agent` supports Apple Silicon Macs only, not Intel Macs.
For Homebrew and Windows installation commands, see [Install `viam-server` without the web UI](/reference/viam-server/#install-viam-server-without-the-web-ui).

For manufacturing and fleet provisioning (installing onto device images before first boot), use the preinstall script instead. See [Provision devices](/fleet/provision-devices/) for the full workflow.

## How updates work

When the cloud sends a new version for `viam-agent` or `viam-server`, the agent:

1. Downloads the new binary to a local cache directory.
2. Validates the download against the expected SHA-256 checksum.
3. Swaps the running binary using an atomic symlink operation. The old binary remains cached for 30 days.

If power is lost during download, `viam-agent` discards the incomplete file and re-downloads on the next check cycle. The currently running binary is never interrupted during the download or validation steps.

`viam-agent` does not automatically roll back to a previous version if the new version fails to start. If a deployed version crashes on startup, `viam-agent` will keep retrying that version until you change the cloud config to pin an older one.

## Version control

Control which versions of `viam-agent` and `viam-server` run on the machine.

Versions are set in the `version_control` object of the machine's agent config, stored as `agent.version_control` in the machine configuration.
To edit it in the Viam app, go to the machine's **CONFIGURE** tab and select the machine part in the builder sidebar to open its settings card.
Then open **Settings** and expand **Software Updates**, which is a JSON editor for `version_control`:

```json
{
  "agent": "stable",
  "viam-server": "1.4.0"
}
```

<!-- prettier-ignore -->
| Key | Description |
| --- | ----------- |
| `agent` | The version of `viam-agent` to run: a release channel, an exact version such as `"1.4.0"`, or a URL to a custom binary. |
| `viam-server` | The version of `viam-server` to run. Accepts the same values as `agent`. |

To use a binary already on the machine, give its path as a `file://` URL, such as `"file:///home/myuser/viam-agent"` or `"file://C:\\Users\\myuser\\viam-agent.exe"`.
The Viam app won't save a bare path such as `/home/myuser/viam-agent`.

The available release channels are:

<!-- prettier-ignore -->
| Channel | Description |
| -------- | --------------------------------------------------------- |
| `stable` | Newest tested release. The default; use it in production. |
| `rc` | Newest release candidate. |
| `dev` | Newest build off `main`. Use for debugging only. |
| `latest` | Deprecated alias for `dev`. |

To pin to a specific build, use its exact published version, for example `1.4.0`, `1.5.0-rc0`, or `1.4.1-dev.16-c2c9600c6`. The version must exist for the machine's platform, or the Viam app won't save the config.

If a saved value can't be resolved when the machine checks in, for example a pinned version that was later deprecated, the machine runs `stable`.

When you change a version, the cloud sends an update instruction to `viam-agent` on the machine's next check cycle. The agent downloads and installs the new binary using the atomic swap mechanism described above.

Changing the `viam-server` version takes effect on the next maintenance window (if configured) or immediately. Changing the `viam-agent` version requires restarting `viam-agent` to take effect. See [Restart viam-agent](#restart-viam-agent).

To control when updates are applied, configure a [maintenance window](/fleet/manage-versions/#maintenance-windows). To stage rollouts across a fleet, use [fragment tags](/fleet/manage-versions/#staged-rollouts-with-fragment-tags).

## Advanced settings

In the machine settings card, open **Settings** and expand **Advanced**:

| Field                               | Type    | Default | Description                                                                                                                                                                                                                                                                                                                                                                  |
| ----------------------------------- | ------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `debug`                             | boolean | `false` | Enable debug logging for `viam-agent`.                                                                                                                                                                                                                                                                                                                                       |
| `wait_for_update_check`             | boolean | `false` | Wait for a network connection and update check before starting `viam-server`. Useful for ensuring the latest version runs on boot.                                                                                                                                                                                                                                           |
| `disable_viam_server`               | boolean | `false` | Prevent `viam-agent` from starting `viam-server`. For development use.                                                                                                                                                                                                                                                                                                       |
| `disable_network_configuration`     | boolean | `false` | Disable `viam-agent`'s network and hotspot management.                                                                                                                                                                                                                                                                                                                       |
| `disable_system_configuration`      | boolean | `false` | Disable `viam-agent`'s system configuration management (OS updates, log forwarding).                                                                                                                                                                                                                                                                                         |
| `viam_server_start_timeout_minutes` | integer | `10`    | Minutes to wait before restarting an unresponsive `viam-server`.                                                                                                                                                                                                                                                                                                             |
| `viam_server_env`                   | object  | `{}`    | Environment variables passed to `viam-server` and all modules. See [Set viam-server environment variables](#set-viam-server-environment-variables).                                                                                                                                                                                                                          |
| `disable_log_deduplication`         | boolean | `false` | Disable log deduplication for `viam-agent`. By default, `viam-agent` collapses noisy log messages (those that repeat more than 3 times within one minute) into a single message with a repeat count. Set to `true` to print every log line.                                                                                                                                  |
| `block_downloads_on_low_disk`       | boolean | `false` | Refuse `viam-agent` self-updates and downloads of the `viam-server` binary when a download would leave less than 10MB free on the `viam-agent` cache volume. When `false`, `viam-agent` logs a low-disk-space warning and downloads anyway. Does not cover module or package downloads; see [Set viam-server environment variables](#set-viam-server-environment-variables). |

### Set viam-server environment variables

Use `viam_server_env` to set [`viam-server` environment variables](/reference/viam-server/#environment-variables) on machines that `viam-agent` manages. `viam-agent` passes these variables to `viam-server`, and `viam-server` passes them on to its modules. A value set here overrides the same variable in `viam-agent`'s own environment.

For example, `block_downloads_on_low_disk` covers only downloads that `viam-agent` makes. To also block the module and package downloads that `viam-server` makes, set `VIAM_ENABLE_DISK_SPACE_BLOCK`:

```json
{
  "agent": {
    "advanced_settings": {
      "block_downloads_on_low_disk": true,
      "viam_server_env": {
        "VIAM_ENABLE_DISK_SPACE_BLOCK": "true"
      }
    }
  }
}
```

Values must be strings, as in the example: write `"true"`, not `true`. If any value isn't a string, `viam-agent` ignores all of the machine's agent settings from the cloud, including network settings, and uses its defaults instead.

Changing `viam_server_env` restarts `viam-server` the next time a restart is allowed.

## System configuration

In the machine settings card, open **Settings** and expand **System**:

### OS package updates

| Field                               | Type   | Default | Description                                                                                                                                                                           |
| ----------------------------------- | ------ | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `os_auto_upgrade_type`              | string | `""`    | Controls automatic OS package updates. Accepts `"all"`, `"security"`, `"managed-all"`, `"managed-security"`, `"disable"`, or `""` (leave OS defaults). The modes are described below. |
| `os_managed_upgrade_interval_hours` | float  | `24`    | How often `viam-agent` checks for and installs packages, in hours. Minimum value: `1`. Only applies when `os_auto_upgrade_type` is `"managed-all"` or `"managed-security"`.           |

The `"all"` and `"security"` modes delegate scheduling to the operating system's built-in upgrade timer (`unattended-upgrades` on Debian). The `"managed-all"` and `"managed-security"` modes let `viam-agent` control the upgrade schedule directly, which also enables upgrade support on Ubuntu and RPM-based distributions (Fedora, RHEL, Rocky Linux, AlmaLinux, CentOS).

When using a managed mode, `viam-agent` disables the OS's built-in upgrade timer and runs upgrades itself at the configured interval. If an upgrade requires a reboot, `viam-agent` waits until the configured [maintenance window](/fleet/manage-versions/#maintenance-windows) before rebooting the machine.
It also defers reboots while any package manager transaction is in progress, whether started by `viam-agent` itself or by an external tool, to prevent interrupting an installation mid-transaction.

| Mode                                  | Supported distributions                                                                                                   | Schedule controlled by     | Reboot coordination                                        |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | -------------------------- | ---------------------------------------------------------- |
| `"all"`, `"security"`                 | Debian, Raspberry Pi OS (Bullseye, Bookworm, or Trixie)                                                                   | OS (`unattended-upgrades`) | None                                                       |
| `"managed-all"`, `"managed-security"` | Debian, Ubuntu, Raspberry Pi OS, Fedora, RHEL 7+, Rocky, AlmaLinux, CentOS 7 (apt and RPM), and Windows (PSWindowsUpdate) | `viam-agent`               | Waits for maintenance window and active installs to finish |

The `"all"` and `"security"` modes require Debian (including Debian-based systems like Raspberry Pi OS) with the Bullseye, Bookworm, or Trixie release codename. On Ubuntu, an RPM-based distribution, or Windows, use a managed mode instead. On Windows, managed modes use the `PSWindowsUpdate` PowerShell module. When a selected mode is not supported on the running OS, the agent logs a warning and the setting has no effect.

`"disable"` turns off apt's own unattended upgrades: `viam-agent` disables the `apt-daily-upgrade.timer` systemd timer and sets `APT::Periodic::Unattended-Upgrade "0"` in <FILE>/etc/apt/apt.conf.d/20auto-upgrades</FILE>.
It doesn't stop snap refreshes, which snapd schedules separately.
On a machine without `apt-get`, such as an RPM-based distribution or Windows, `"disable"` changes nothing.

### Log forwarding

| Field                                        | Type    | Default        | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| -------------------------------------------- | ------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `forward_system_logs`                        | string  | `""`           | Forward operating system logs to Viam's cloud log viewer. Options: `"all"` (forward all system logs), a comma-separated list of service identifiers (forward only those services), or prefix a service with `-` to exclude it. For example, `"all,-gdm,-tailscaled"` forwards everything except gdm and tailscaled. `"disable"` turns forwarding off. When unset, v1.2.0 and later forward [error-level logs from a default set of services](/fleet/system-settings/#log-forwarding-filter-syntax). |
| `logging_journald_system_max_use_megabytes`  | integer | `512`          | Maximum disk space for persistent system journal logs, in megabytes. Set to `-1` to disable the limit.                                                                                                                                                                                                                                                                                                                                                                                              |
| `logging_journald_runtime_max_use_megabytes` | integer | `512`          | Maximum disk space for runtime (volatile) journal logs, in megabytes. Set to `-1` to disable the limit.                                                                                                                                                                                                                                                                                                                                                                                             |
| `logging_journald_storage`                   | string  | `"persistent"` | Controls how system logs (`journald`) are stored locally. Options: `"persistent"` (store on disk in `/var/log/journal`, persists across reboots), `"volatile"` (store in memory in `/run/log/journal`, deleted on reboot), `"auto"` (persistent if `/var/log/journal` exists, otherwise volatile), `"none"` (do not store any logs locally).                                                                                                                                                        |

## Additional networks {#additional_networks}

Add WiFi or wired networks that the machine can connect to. Each network has a name and connection settings you configure individually.

In the machine settings card, open **Settings** and expand **Known Networks**. Click **Add another network** and configure:

| Field               | Type    | Default  | Description                                                                                                                                              |
| ------------------- | ------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`              | string  |          | `"wifi"`, `"wired"`, or `"bluetooth"` (for Bluetooth tethering connections).                                                                             |
| `ssid`              | string  |          | The WiFi network name. Required for WiFi networks.                                                                                                       |
| `psk`               | string  |          | The WiFi password.                                                                                                                                       |
| `priority`          | integer | `0`      | Network selection priority. Higher values win. Set higher than the current network's priority if you want the machine to prefer this one.                |
| `interface`         | string  |          | The network interface to use (for example, `wlan0`, `eth0`). Leave empty to use the default.                                                             |
| `ipv4_address`      | string  | `"auto"` | Static IPv4 address in CIDR notation, or `"auto"` for DHCP.                                                                                              |
| `ipv4_gateway`      | string  |          | Gateway address for static IP configuration.                                                                                                             |
| `ipv4_dns`          | array   | `[]`     | DNS server addresses for static IP configuration.                                                                                                        |
| `ipv4_route_metric` | integer | `0`      | Route metric for this network. Lower values are preferred. When set to `0`, the OS applies its own defaults (typically 100 for wired, 600 for wireless). |

For provisioning-time network setup, add networks to the `additional_networks` section of the defaults file. See [Provision devices](/fleet/provision-devices/).

## Restart viam-agent

After changing the `viam-agent` version or modifying settings that require a restart, restart the service.
`viam-agent` starts and supervises `viam-server`, so on a machine with `viam-agent` installed, restart or stop `viam-agent` to restart or stop `viam-server`. There is no separate `viam-server` service.

{{< tabs >}}
{{% tab name="Linux" %}}

Restart the service:

```sh {class="command-line" data-prompt="$"}
sudo systemctl restart viam-agent
```

Stop the service:

```sh {class="command-line" data-prompt="$"}
sudo systemctl stop viam-agent
```

Check whether `viam-agent` is running:

```sh {class="command-line" data-prompt="$"}
sudo systemctl status viam-agent
```

View `viam-agent` logs:

```sh {class="command-line" data-prompt="$"}
sudo journalctl -u viam-agent -f
```

{{% /tab %}}
{{% tab name="macOS (Apple Silicon)" %}}

Restart the `launchd` daemon:

```sh {class="command-line" data-prompt="$"}
sudo launchctl kickstart -k system/com.viam.agent
```

Stop the daemon:

```sh {class="command-line" data-prompt="$"}
sudo launchctl bootout system/com.viam.agent
```

Start it again:

```sh {class="command-line" data-prompt="$"}
sudo launchctl bootstrap system /Library/LaunchDaemons/com.viam.agent.plist
```

Check whether `viam-agent` is running:

```sh {class="command-line" data-prompt="$"}
sudo launchctl print system/com.viam.agent
```

View `viam-agent` logs:

```sh {class="command-line" data-prompt="$"}
tail -f /var/log/viam-agent.log
```

If you installed `viam-server` with Homebrew instead of `viam-agent`, use `brew services restart viam-server` and `brew services stop viam-server`.

{{% /tab %}}
{{% tab name="Windows" %}}

`viam-agent` runs as a Windows service named `viam-agent`.
In **Command Prompt as administrator**, stop and start the service:

```bat
net stop viam-agent
net start viam-agent
```

{{% /tab %}}
{{< /tabs >}}

When you restart `viam-agent`, `viam-server` also restarts. Rebooting the machine has the same effect.

## Related pages

- [System settings](/fleet/system-settings/) for configuring these settings through the Viam app.
- [Provision devices](/fleet/provision-devices/) for the manufacturing-side provisioning workflow.
- [Manage versions and rollouts](/fleet/manage-versions/) for version pinning, maintenance windows, and staged rollouts.
- [Change network](/fleet/change-network/) for changing a deployed machine's WiFi.
