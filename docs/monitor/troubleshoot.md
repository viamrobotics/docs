---
linkTitle: "Troubleshoot problems"
title: "Troubleshoot problems"
weight: 40
layout: "docs"
type: "docs"
description: "Debug a misbehaving machine using logs, remote shell access, debug endpoints, and configuration history."
capabilities: ["logging", "mobile-app"]
diataxis: how-to
aliases:
  - /manage/troubleshoot/troubleshoot/
  - /appendix/troubleshooting/
---

When a machine is not working as expected, follow this debugging workflow: check logs, enable debug logging if needed, access the machine remotely, and if necessary use advanced diagnostics.

For common errors and their solutions, see [Common errors](/monitor/common-errors/).

## Check logs

### Investigate a problem on your phone

If a machine is missing or you see **Login method denied**, [check your account and access](/monitor/mobile-app/#cant-sign-in-or-find-a-machine-in-the-mobile-app).
If the machine is offline, you can still check logs that reached the cloud before it disconnected.
For newer logs, [check the machine itself](#machine-shows-as-offline).

On a machine with more than one part, the mobile app shows logs for and restarts only the main part. Use the web app for the other parts.

1. Open the machine in the [Viam mobile app](/monitor/mobile-app/).
   In **Details**, check **Machine ID** and **Part ID**, then review the OS, network addresses, and software versions.
1. Open **Logs**, which shows the last 24 hours by default, and tap the filter icon.
   Under **Time**, select **Around a time**, enter the incident time, and set the time window. Check the time zone and tap **Apply**.
1. All severity levels start selected. Tap **DEBUG** and **INFO** to leave only **WARN** and **ERROR**.
   Tap an entry to inspect the timestamp, caller, and message.
   If you can't read logs, check your [machine permissions](/organization/rbac/#machines).
1. To compare the main part's configuration with what you expect, tap **...** > **View machine config**.
   Tap the copy icon to copy the read-only JSON. Remove secrets before sharing it.

If you have [Owner access](/organization/rbac/#machines) and it's safe to interrupt operation, tap **...** > **Restart machine**.
Check the part name and tap **Restart**.
This interrupts `viam-agent`, `viam-server`, and the modules on that part. See [Restart a machine](#restart-a-machine) for installations without `viam-agent`.
Wait for the machine to come back online, verify a [live reading](/monitor/default-interface/#check-a-live-reading), and check **Logs** for new errors after the restart.

If available, [use Ask AI on your phone](/hardware/ai-assistant/#use-ask-ai-on-your-phone) to help interpret the errors.

### Machine shows as offline

If your machine shows as offline in the Viam app, you need to check logs on the machine itself.

First determine whether `viam-server` was installed with `viam-agent` (most common) or manually:

```sh {class="command-line" data-prompt="$" data-output="2"}
ps aux | grep viam-agent
root      566431  0.5  0.2 1247148 20336 ?       Ssl  11:24   0:00 /opt/viam/bin/viam-agent --config /etc/viam.json
```

If you see a `viam-agent` process, you used `viam-agent` to install.

{{< tabs >}}
{{% tab name="Installed with viam-agent" %}}

On Linux, query logs with `journalctl`:

```sh {class="command-line" data-prompt="$"}
sudo journalctl --unit=viam-agent
```

On Apple Silicon macOS, read the agent log file at <FILE>/var/log/viam-agent.log</FILE>:

```sh {class="command-line" data-prompt="$"}
tail -n 100 /var/log/viam-agent.log
```

Or restart `viam-server` manually with debug logging to a file:

1. Find the `viam-server` binary and config file paths:

   ```sh {class="command-line" data-prompt="$" data-output="2"}
   ps aux | grep viam-server
   root      566219 83.6  1.1 1966984 88896 ?       Sl   11:17   0:02 /opt/viam/bin/viam-server -config /etc/viam.json
   ```

1. Stop `viam-agent`:

   - Linux:

     ```sh {class="command-line" data-prompt="$"}
     sudo systemctl stop viam-agent
     ```

   - macOS (Apple Silicon):

     ```sh {class="command-line" data-prompt="$"}
     sudo launchctl bootout system/com.viam.agent
     ```

1. Run `viam-server` with debug logging:

   ```sh {class="command-line" data-prompt="$"}
   sudo /opt/viam/bin/viam-server -debug -config /etc/viam.json -log-file logs.txt
   ```

1. Check the log file for errors.

1. Stop the debug `viam-server` with Ctrl+C, then start `viam-agent` again:

   - Linux:

     ```sh {class="command-line" data-prompt="$"}
     sudo systemctl start viam-agent
     ```

   - macOS (Apple Silicon):

     ```sh {class="command-line" data-prompt="$"}
     sudo launchctl bootstrap system /Library/LaunchDaemons/com.viam.agent.plist
     ```

{{% /tab %}}
{{% tab name="Manual install (Linux)" %}}

Query logs with `journalctl`:

```sh {class="command-line" data-prompt="$"}
sudo journalctl --unit=viam-server
```

Or restart with debug logging:

1. Stop the system service:

   ```sh {class="command-line" data-prompt="$"}
   sudo systemctl stop viam-server
   ```

1. Run with debug logging:

   ```sh {class="command-line" data-prompt="$"}
   sudo /usr/local/bin/viam-server -debug -config /etc/viam.json -log-file logs.txt
   ```

1. Check the log file for errors.

{{% /tab %}}
{{% tab name="Homebrew or manual install (macOS)" %}}

If you started `viam-server` as a Homebrew service (`brew services start viam-server`), check its logs at <FILE>$(brew --prefix)/var/log/viam-server.log</FILE>.
When started directly in a terminal, `viam-server` writes logs to STDOUT.

To capture debug logs to a file:

1. Stop the running `viam-server` instance (run `brew services stop viam-server` if it is running as a Homebrew service).
1. Restart with debug logging:

   ```sh {class="command-line" data-prompt="$"}
   viam-server -config ~/Downloads/viam.json -debug -log-file logs.txt
   ```

1. Check the log file for errors.

{{% /tab %}}
{{< /tabs >}}

{{< alert title="Note" color="note" >}}
While your machine cannot connect to Viam, configuration changes you make in the app will not reach the machine.
{{< /alert >}}

### Machine shows as online

#### Check for errors on the CONFIGURE page

Go to your machine's **CONFIGURE** page and look for a red exclamation icon on any resource card.
Click the icon or expand the **ERROR LOGS** panel to see resource-specific errors.

#### Check logs on the LOGS tab

Go to the **LOGS** tab and look for errors.

The status bar under the logs header summarizes the machine's recent activity: how long `viam-server` has been up, when it last reconfigured, and any failure.
Its color shows the machine's state:

- **Red**: `viam-server` is offline.
- **Yellow**: `viam-server` is running, but a module, a resource, or the last reconfigure failed.
  The bar names a single failure, or shows a count such as `2 failures`.
- **Green**: `viam-server` is running with no failures, and live mode is on.
- **Gray**: activity is loading, there is no activity in the past 7 days, or live mode is off with no failures.

Click the status bar to open the **Activity** pane, which breaks the summary down by:

- **viam-server**: last start time, process ID and version, or the stop reason if it stopped.
- **Reconfigure**: the time of the last reconfigure, whether one is in progress, and a **last good config** link to that revision in the machine's configuration history.
- **Modules**: each module that crashed or isn't running, with its stop reason, or **healthy**.
- **Resources**: each failing resource with its error, or **healthy**. Click a resource's name to open it on the **CONFIGURE** tab.
- **Remotes**: whether each remote is connected or disconnected.

The pane reads the activity events that `viam-server` logs through the `rdk.activity` logger.
To add the activity loggers, such as `rdk.activity`, to the log list's **Source** filter, turn on **Activity log filter** at the bottom of the pane.
Removed and disabled resources and modules drop out of the summary, and so do resource failures from before `viam-server` last started.

You can filter logs by:

- **Level**: Error, Warn, Info, Debug
- **Keyword**: full text search (supports regular expressions)
- **Time range**: set start and end times, or use live mode to stream logs in real time
- **Source**: filter by a specific component or service name

To share the logs you're looking at, click the link icon (**Copy link to share these logs**) next to the **Download logs** button.
The link keeps your level, keyword, and source filters, and anyone who can view the machine's logs can open it.
If the time range is a preset, such as the default last 12 hours, choose which link to copy:

- **Copy link (last 12 hours)**, named for the preset you chose: opens the most recent logs for that window, as of when someone opens the link.
- **Copy link to exact time range**: opens the same logs you see now, ending at the moment you copied the link.

If you set your own start and end times, the button copies a link to that range right away.

The default log level is `Info`.
If you are not seeing helpful logs, [enable debug logging](#enable-debug-logging).

If a resource you configured is missing or unavailable, search the logs for `Resource name`. Two resources sharing a name can stop both from building. See [Resource names](/hardware/configure-hardware/#resource-names).

### Access logs from the command line

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine <machine-name-or-id> --levels error,warn
```

Stream logs in real time:

```sh {class="command-line" data-prompt="$"}
viam machines part logs --part <part-name-or-id> --tail
```

Filter by keyword and time range:

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine <machine-name-or-id> --keyword "motor" --start 2026-04-07T10:00:00Z --end 2026-04-07T11:00:00Z
```

Filter by a relative time window:

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine <machine-name-or-id> --range 2h --levels error
```

View oldest logs first:

```sh {class="command-line" data-prompt="$"}
viam machines logs --machine <machine-name-or-id> --range 1d --order asc
```

## Enable debug logging

You can turn on debug logging for the whole machine, for some of its resources, or for one request.
For more on log configuration, see [Logging](/reference/viam-server/#logging).

### Whole machine

On the **CONFIGURE** tab, open the part's **...** menu and choose **Enable debug logs**.
This sets `"debug": true` in the machine's configuration, which you can also add in JSON:

```json
{
  "debug": true,
  "components": [{ ... }]
}
```

### Individual resources

Click the **...** menu on the resource's configuration card, select **Set log level**, and choose **Debug**.
This sets the resource's `log_configuration` field, which you can also add in JSON:

```json
{
  "name": "my-motor",
  "api": "rdk:component:motor",
  "model": "rdk:builtin:fake",
  "attributes": {},
  "log_configuration": {
    "level": "debug"
  }
}
```

### Resources matching a pattern

Configure the `log` field in the machine configuration:

```json
"log": [
  {
    "pattern": "rdk.components.arm",
    "level": "debug"
  },
  {
    "pattern": "rdk.services.*",
    "level": "debug"
  }
]
```

### One request from code

Turn on debug logging on the call itself, with no configuration change.
Pass a debug key, any string you choose, such as `my-debug-key`. Each log line the request produces is tagged with it:

{{< tabs >}}
{{% tab name="Python" %}}

```python
from viam.components.motor import Motor, MotorClient

# machine is a connected RobotClient
motor = Motor.from_robot(machine, "my-motor")

metadata = MotorClient.Metadata()
metadata.enable_debug_logging("my-debug-key")
try:
    await motor.set_power(0.5, metadata=metadata)
finally:
    metadata.disable_debug_logging()
```

Until you call `disable_debug_logging`, debug logging stays on for every component and service call your program makes, not only the calls you pass `metadata` to.

{{% /tab %}}
{{% tab name="Go" %}}

```go
// machine is a connected *client.RobotClient
// logging is go.viam.com/rdk/logging
myMotor, err := motor.FromProvider(machine, "my-motor")
if err != nil {
    logger.Fatal(err)
}

debugCtx := logging.EnableDebugModeWithKey(ctx, "my-debug-key")
err = myMotor.SetPower(debugCtx, 0.5, nil)
if err != nil {
    logger.Fatal(err)
}
```

Only calls that use `debugCtx` get debug logging.

{{% /tab %}}
{{< /tabs >}}

Search the logs for your key to find the request's log lines.
This covers `viam-server` and its built-in resources, though not every debug line in them supports it.
It doesn't turn on debug logging inside modules.

### Log deduplication

By default, `viam-server` deduplicates log messages that repeat within a one-minute window.
To disable this, see [Disable log deduplication](/reference/viam-server/).

## Remote shell access

Access a terminal on the machine without setting up SSH tunnels:

1. Add the [ViamShellDanger fragment](https://app.viam.com/fragment/b511adfa-80ab-4a70-9bd5-fbb14696b17e/json) to your machine.
1. Open a shell:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part shell --part <part-name-or-id>
   ```

1. Copy files from the machine:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part cp --part <part-name-or-id> -r machine:/path/to/files ~/Downloads/
   ```

1. Tunnel to a specific port on the machine:

   ```sh {class="command-line" data-prompt="$"}
   viam machines part tunnel --part <part-name-or-id> --local-port 8080 --destination-port 8080
   ```

## Debug endpoints

For performance issues, enable pprof profiling endpoints:

```json
{
  "components": [],
  "services": [],
  "enable_web_profile": true
}
```

This exposes endpoints for CPU profiling, memory allocation analysis, goroutine blocking analysis, and execution tracing.

The `/debug/graph` endpoint renders an SVG visualization of the machine's resource dependency graph.

For details, see [Debug Endpoints](/reference/viam-server/).

## Diagnostics

### FTDC

FTDC (full-time diagnostic capture) continuously records machine metrics in a compressed binary format: resource counts, WebRTC connection stats, data manager upload stats, and more.

Download FTDC data from a machine:

```sh {class="command-line" data-prompt="$"}
viam machines part get-ftdc --part <part-name-or-id> ./diagnostics/
```

Parse and analyze FTDC data locally:

```sh {class="command-line" data-prompt="$"}
viam parse-ftdc --path ./diagnostics/ftdc-data
```

### Traces

If [tracing is enabled](/monitor/tracing/) in your machine configuration, you can download and analyze OpenTelemetry traces:

```sh {class="command-line" data-prompt="$"}
viam traces get-remote --part <part-name-or-id> ./traces/
```

Print traces to the console:

```sh {class="command-line" data-prompt="$"}
viam traces print-remote --part <part-name-or-id>
```

Import traces into an OTLP-compatible tool (such as Jaeger):

```sh {class="command-line" data-prompt="$"}
viam traces import-remote --part <part-name-or-id> --endpoint localhost:4317
```

## Restart a machine

1. Navigate to your machine's page.
1. Click the part status dropdown to the right of your machine's name.
1. If your machine was installed with `viam-agent`, click **Restart**.
   Both `viam-server` and `viam-agent` will restart.

   The **Restart** button, and the **Restart part** option in the machine part card's **...** menu, only appear when the part is online and running `viam-agent`, and you have permission to edit the machine.
   If the part is online but you do not see them, restart `viam-server` from the command line instead.
   If the part is offline, SSH into the machine and restart `viam-server` manually.

It takes a few minutes for `viam-server` to shut down and restart.

From the command line:

```sh {class="command-line" data-prompt="$"}
viam machines part restart --part <part-name-or-id>
```

This command marks the part for restart, and `viam-server` picks up the request the next time it checks in with Viam, so the part must be online.
Without `viam-agent`, `viam-server` shuts down on this request and comes back only if a service manager such as `systemd` restarts it.

## Revert to an earlier configuration

Viam keeps a record of your configuration changes.
To see the history, click **History** on the **CONFIGURE** tab.

To restore an earlier version, click the **Restore version** button next to the desired configuration.

## Advanced debugging for Go modules

If a Go module hangs or does not shut down properly, send a SIGQUIT signal to get a stack trace:

```sh {class="command-line" data-prompt="$"}
kill -3 <PID>
```

The process dumps a stack trace to the `viam-server` logs showing all goroutines and where execution is blocked.

On Linux and macOS, `viam-server` v1.14.0 and later do this for you when a module doesn't stop: if the module is still running after `viam-server` sends it SIGTERM, `viam-server` sends SIGQUIT before it force-kills the module.
To find out why a module hangs on shutdown, search the logs for `sending SIGQUIT to process group`; the stack trace follows that line.

## Get support

If you cannot resolve the issue, reach out on the [Community Discord](https://discord.gg/viam).
Post the error message along with what you were doing when it occurred.

If asked, you can share your location with the Viam Support team by navigating to your location and clicking **Add Viam support**.
Remove access after receiving support by clicking **Remove Viam support**.
