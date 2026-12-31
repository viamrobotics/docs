---
linkTitle: "System settings"
title: "System settings"
weight: 60
layout: "docs"
type: "docs"
description: "Configure network connections, OS updates, tunneling, TLS, and log forwarding for deployed machines."
capabilities: ["fleet-deployment"]
diataxis: reference
aliases:
  - /manage/fleet/system-settings/
---

Configure system-level settings for deployed machines. Most of these settings are managed by `viam-agent` and live under the `agent` key of your machine's JSON configuration. The tunneling, TLS, and bind address settings are different: `viam-server` reads them from a top-level `network` object, alongside `agent`, not inside it. You can configure all of them directly on a machine or deploy them fleet-wide through a fragment.

## Agent version control

Control which versions of `viam-agent` and `viam-server` run on each machine.

Versions are set in the `version_control` object of the agent config, stored as `agent.version_control` in the machine configuration.
To edit it in the Viam app, go to the machine's **CONFIGURE** tab and select the machine part in the builder sidebar to open its settings card.
Then open **Settings** and expand **Software Updates**, which is a JSON editor for `version_control`:

```json
{
  "agent": "stable",
  "viam-server": "1.4.0"
}
```

Each key takes a release channel (`stable`, `rc`, or `dev`), an exact published version such as `1.4.0`, or a URL to a custom binary.
For the full list of accepted values, see [viam-agent version control](/reference/viam-agent/#version-control).

If Viam deprecates a version that a machine is pinned to, that version can no longer be installed, and Viam adds a warning to the machine's logs.
To fix this, change the version in **Software Updates**.

When you change a version, the cloud sends an update instruction to viam-agent on the machine. The agent downloads and installs the new version on its next check cycle. To control when the new version actually starts, configure a [maintenance window](/fleet/manage-versions/#maintenance-windows). To verify the new version landed across the fleet, see [verify a rollout across the fleet](/fleet/manage-versions/#verify-a-rollout-across-the-fleet).

## Agent advanced settings

In the machine settings card, open **Settings** and expand **Advanced**:

| Field                               | Type    | Default | Description                                                                                                                                                                                                                                                                                                                                                |
| ----------------------------------- | ------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `block_downloads_on_low_disk`       | boolean | `false` | Refuse agent self-updates and downloads of the viam-server binary when a download would leave less than 10MB free on the cache volume. When `false`, the agent logs a warning and downloads anyway. To also block module and package downloads, see [Set viam-server environment variables](/reference/viam-agent/#set-viam-server-environment-variables). |
| `debug`                             | boolean | `false` | Enable debug logging for viam-agent.                                                                                                                                                                                                                                                                                                                       |
| `disable_network_configuration`     | boolean | `false` | Disable viam-agent's network and hotspot management.                                                                                                                                                                                                                                                                                                       |
| `disable_system_configuration`      | boolean | `false` | Disable viam-agent's system configuration management.                                                                                                                                                                                                                                                                                                      |
| `disable_viam_server`               | boolean | `false` | Prevent viam-agent from starting viam-server. For development use.                                                                                                                                                                                                                                                                                         |
| `viam_server_env`                   | object  | `{}`    | Environment variables passed to viam-server and all modules. See [Set viam-server environment variables](/reference/viam-agent/#set-viam-server-environment-variables).                                                                                                                                                                                    |
| `viam_server_start_timeout_minutes` | integer | `10`    | Minutes to wait before restarting an unresponsive viam-server.                                                                                                                                                                                                                                                                                             |
| `wait_for_update_check`             | boolean | `false` | Wait for a network connection and update check before starting viam-server.                                                                                                                                                                                                                                                                                |

## Configure additional networks

Add WiFi or wired networks that the machine can connect to. Each network is a named entry with connection parameters.

In the machine settings card, open **Settings** and expand **Known Networks**. Click **Add another network** and configure:

| Field               | Type    | Default  | Description                                                                                |
| ------------------- | ------- | -------- | ------------------------------------------------------------------------------------------ |
| `type`              | string  | —        | **Required.** `"wifi"` or `"wired"`.                                                       |
| `ssid`              | string  | —        | WiFi network name. Only for WiFi networks.                                                 |
| `psk`               | string  | —        | Network password or pre-shared key.                                                        |
| `priority`          | integer | `0`      | Network selection priority. Higher values are preferred. Range: -999 to 999.               |
| `interface`         | string  | —        | Network interface name (for example, `"wlan0"`, `"eth0"`).                                 |
| `ipv4_address`      | string  | `"auto"` | Static IPv4 address in CIDR notation (for example, `"192.168.0.10/24"`).                   |
| `ipv4_dns`          | array   | `[]`     | DNS server addresses.                                                                      |
| `ipv4_gateway`      | string  | —        | IPv4 gateway address.                                                                      |
| `ipv4_route_metric` | integer | `0`      | Route metric. Lower values are preferred. `0` defaults to 100 for wired, 600 for wireless. |

## Configure tunneling {#configure-networking-settings-for-tunneling}

Allow secure port forwarding from a local machine to a remote machine through Viam's cloud connection.

If you run `viam machines part tunnel` and the destination port is not already configured, the CLI attempts to add it to the machine config automatically.
Automatic port configuration requires a connection to the Viam app for both the CLI and machine.
You can also list allowed ports manually in the machine configuration:

```json
{
  "network": {
    "traffic_tunnel_endpoints": [
      {
        "port": 8080,
        "connection_timeout": "30s"
      }
    ]
  }
}
```

| Field                | Type    | Description                                                                           |
| -------------------- | ------- | ------------------------------------------------------------------------------------- |
| `port`               | integer | The port on the machine to expose for tunneling.                                      |
| `connection_timeout` | string  | Timeout for establishing the tunnel connection. Go duration format. Default: `"10s"`. |

To connect through the tunnel, use the CLI:

```sh {class="command-line" data-prompt="$"}
viam machines part tunnel --part=<part-id> --local-port=8080 --destination-port=8080
```

To tunnel directly to a machine without internet access, pass the machine address and API key credentials.
The destination port must already be configured in `traffic_tunnel_endpoints`:

```sh {class="command-line" data-prompt="$"}
viam machines part tunnel --part=<part-id> --local-port=8080 --destination-port=8080 \
  --address=my-machine.local:8080 --key-id=<key-id> --key=<key-value>
```

## Disable TLS

By default, `viam-server` uses TLS for all connections. To disable TLS (for development or isolated networks only):

```json
{
  "network": {
    "no_tls": true
  }
}
```

## Configure bind address and port

By default, `viam-server` listens on port 8080.
You can always reach it from the machine itself at `localhost:8080`.
A machine connected to Viam also listens on all its other network interfaces, so other devices on the network can reach it.
A `viam-server` that runs only from a local configuration file, without connecting to Viam, listens on `localhost` only.

To change the address or port, set `bind_address` in a `network` object at the top level of the machine's JSON configuration, alongside `agent`, not inside it.
`bind_address` replaces the default address and port.
To keep `localhost` access, bind to all interfaces (`0.0.0.0` or an empty host, as in `:8081`) rather than to a single IP address:

```json
{
  "network": {
    "bind_address": "0.0.0.0:8081"
  }
}
```

### Set the bind address in the local credentials file

You can also set `bind_address` in the machine's local credentials file (`/etc/viam.json` by default), next to the `cloud` object:

```json
{
  "cloud": { ... },
  "network": {
    "bind_address": "0.0.0.0:8081"
  }
}
```

- If the machine's configuration in the Viam app also sets `bind_address`, the value in the Viam app applies.
- `viam-server` reads this file only when it starts. Restart `viam-server` after you change it.

## Configure OS package updates

Control automatic operating system package updates on the machine.

In the machine settings card, open **Settings** and expand **System**. Set `os_auto_upgrade_type`:

| Value                                                       | Description                                                                                                                                  |
| ----------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `"all"`                                                     | Install all available OS package updates using the OS's built-in upgrade schedule. Debian only.                                              |
| `"security"`                                                | Install security updates only using the OS's built-in upgrade schedule. Debian only.                                                         |
| <code style="white-space: nowrap">"managed-all"</code>      | Install all available OS package updates on a schedule controlled by `viam-agent`. Works on apt-based, RPM-based, and Windows distributions. |
| <code style="white-space: nowrap">"managed-security"</code> | Install security updates only on a schedule controlled by `viam-agent`. Works on apt-based, RPM-based, and Windows distributions.            |
| `"disable"`                                                 | Turn off apt's automatic upgrades on apt-based distributions. Doesn't change snap refreshes, RPM-based distributions, or Windows Update.     |
| `""` (empty)                                                | Do not change the system's current update settings. This is the default.                                                                     |

Managed modes work on apt-based distributions (Debian, Ubuntu, Raspberry Pi OS), RPM-based distributions (Fedora, RHEL 7+, Rocky Linux, AlmaLinux, CentOS 7), and Windows (using the PSWindowsUpdate PowerShell module).

When using a managed mode (`"managed-all"` or `"managed-security"`), you can also set `os_managed_upgrade_interval_hours` to control how often `viam-agent` checks for and installs updates. The default is `24` hours. The minimum value is `1` hour.

If an upgrade in a managed mode requires a reboot, `viam-agent` waits until the configured [maintenance window](/fleet/manage-versions/#maintenance-windows) before rebooting the machine.
It also defers reboots while any package manager transaction is in progress, whether started by `viam-agent` itself or by an external tool, to prevent interrupting an installation mid-transaction.

The `"all"` and `"security"` modes require Debian (including Debian-based systems like Raspberry Pi OS) with the Bullseye, Bookworm, or Trixie release codename. On Ubuntu, an RPM-based distribution, or Windows, use a managed mode instead. When a selected mode is not supported on the running OS, the agent logs a warning and the setting has no effect.

`"disable"` turns off apt's own unattended upgrades: `viam-agent` disables the `apt-daily-upgrade.timer` systemd timer and sets `APT::Periodic::Unattended-Upgrade "0"` in <FILE>/etc/apt/apt.conf.d/20auto-upgrades</FILE>.
It doesn't stop snap refreshes, which snapd schedules separately.
On a machine without `apt-get`, such as an RPM-based distribution or Windows, `"disable"` changes nothing.

## Configure OS log forwarding

Forward operating system logs from the machine to Viam's cloud log viewer.

In the machine settings card, open **Settings** and expand **System**:

| Field                                        | Type    | Default        | Description                                                                                                                                                                                                                                                                                                                                  |
| -------------------------------------------- | ------- | -------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `forward_system_logs`                        | string  | `""`           | Which system logs to forward. When unset, `viam-agent` v1.2.0 and later forward error-level logs only. Set `"disable"` to turn off forwarding. See [Log forwarding filter syntax](#log-forwarding-filter-syntax).                                                                                                                            |
| `logging_journald_storage`                   | string  | `"persistent"` | Controls how system logs (`journald`) are stored locally. Options: `"persistent"` (store on disk in `/var/log/journal`, persists across reboots), `"volatile"` (store in memory in `/run/log/journal`, deleted on reboot), `"auto"` (persistent if `/var/log/journal` exists, otherwise volatile), `"none"` (do not store any logs locally). |
| `logging_journald_runtime_max_use_megabytes` | integer | `512`          | Maximum temporary log storage in MB. Set to `-1` to disable the limit.                                                                                                                                                                                                                                                                       |
| `logging_journald_system_max_use_megabytes`  | integer | `512`          | Maximum persistent log storage in MB. Set to `-1` to disable the limit.                                                                                                                                                                                                                                                                      |

### Log forwarding filter syntax

The `forward_system_logs` field accepts:

- `"all"`: forward all system logs
- A comma-separated list of service identifiers: forward only those services (for example, `"kernel,NetworkManager,tailscaled"`)
- Prefix a service with `-` to exclude it: `"all,-gdm,-tailscaled"` forwards everything except gdm and tailscaled
- `"disable"` or `"disabled"`: forward nothing

When you set a filter, `viam-agent` forwards log entries of every level from the services it selects.

When `forward_system_logs` is unset or an empty string, `viam-agent` v1.2.0 and later forward only error-level entries from `kernel`, `systemd`, `bluetoothd`, `dbus-daemon`, and `dbus-broker`.
These cover driver and storage errors, failed systemd units (for example, a watchdog restart), and Bluetooth and D-Bus errors.
Earlier `viam-agent` versions forward nothing when the field is empty.

Forwarded entries appear in the **LOGS** tab under the logger name `viam-agent.system.<identifier>`, for example `viam-agent.system.kernel`, with the process ID in a `pid` field.

## Verify settings changes

After updating system settings:

1. Click **Save** on the **CONFIGURE** tab.
1. Wait for the machine to sync the new configuration (up to one minute).
1. Check the **LOGS** tab for any errors related to the changed settings.
1. For network changes, verify the machine remains online in the fleet dashboard.

## Related pages

- [Change network](/fleet/change-network/) for changing a machine's WiFi after deployment
- [Provision devices](/fleet/provision-devices/) for configuring initial network settings during provisioning
