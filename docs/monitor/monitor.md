---
linkTitle: "Monitor machine status"
title: "Monitor machine status"
weight: 10
layout: "docs"
type: "docs"
description: "Check which machines are online, view part status, and inspect machine health across your fleet."
capabilities: ["triggers-alerts", "mobile-app"]
diataxis: how-to
aliases:
  - /manage/troubleshoot/monitor/
---

Check the status of your machines from the Viam app, the mobile app, or the command line.

Unless noted, the steps on this page are for the web app.
Each **Mobile app** note says what you can also do on your phone.
To get started on your phone, [install the mobile app and sign in](/monitor/mobile-app/).

## Check fleet status

Navigate to the [**FLEET** page](https://app.viam.com/fleet/machines) and click the **machines** tab.
The machines table shows every machine in your organization with its current status:

- **Online** (green): the machine is connected and running.
- **Offline** (red): the machine is not connected. The table shows when it was last online.
- **Awaiting setup**: the machine has been created but has not yet connected to Viam.

To organize a large fleet, click **Group by** above the table and choose **Location** or **Status**.
Grouping by location shows one table per location.
Grouping by status shows one table for each status that has machines (**Online**, **Partially online**, **Offline**, and **Awaiting setup**), so you can find every machine that needs attention in one place.
A machine is **Partially online** when some of its parts are online and others aren't.
The grouping is saved in the page URL's `group` parameter, so you can share a link to a grouped view.
When you come back to the page without table parameters in the URL, your browser restores the grouping and filters you last used for that organization.
Choose **None** to show all machines in one table again.

To see how much binary and tabular data your fleet has synced in the last 48 hours, organization owners can open the **Data usage** tab of the billing page. See [Check data usage](/organization/billing/#check-data-usage).

**Mobile app:** tap **Locations** and select a location to see whether each machine is **LIVE**, **OFFLINE**, or **AWAITING SETUP**.
The mobile app doesn't have a table of all machines, grouping, or data usage.

### Favorite machines

Set the machines you check most often as favorites so you can find them quickly.
Use the star next to a machine in the table to favorite it.
By default, favorite machines appear at the top of the table.
To turn this on or off, click the star in the table header.
You can see your favorites from every organization on the **Machine Favorites** tab in your user settings.

Favorites belong to your user account, so other members of your organization can't see them.
A machine that is deleted, or that you can no longer access, is hidden from your favorites.
If you regain access, it reappears.

**Mobile app** (version 1.31.0 or later): open a machine and tap **...** > **Add to favorites** or **Remove from favorites**.
Your favorites from every organization are on the **Favorites** tab, and changes sync with the web app.

To manage favorites from an AI agent, use the `list_favorite_machines`, `add_favorite_machine`, and `remove_favorite_machine` tools in the [Viam MCP server](/reference/mcp/).

## Inspect a specific machine

Click a machine name to open its page.
At the top of the page, the status indicator shows whether the machine is online or offline.

Click the **status** dropdown to see details about each {{< glossary_tooltip term_id="part" text="part" >}} of your machine:

- Operating system and architecture
- Host information
- `viam-server` version
- IP addresses
- Last online time (if offline) or remote address (if online)
- Network health (`viam-server` v1.12.0 or later): an overall verdict (**Network good**, **Network degraded**, or **Network down**) followed by the **Internet**, **DNS**, **Peer-to-peer**, and **Local network** checks.
  Hover over a check to see its readings.
  The row shows how long ago the checks ran, and users with write access to the machine get a **Logs** link that opens the network check log lines.
- Network (`viam-agent` v1.2.1 or later, Linux): the part's active network connections, with the primary connection, the one internet traffic leaves on, listed first and marked **primary** when there is more than one.
  Each row names the connection: a Wi-Fi network as `<SSID> (<interface>)`, a wired link as **Ethernet (`<interface>`)**, a Bluetooth link as **Bluetooth (`<interface>`)**, or the provisioning **Setup hotspot**.
  `viam-agent` reports connections every 5 minutes and on any change. If an online part's last report is more than 11 minutes old, the field adds **last reported** with how long ago.
  Parts without a report, such as those running an older `viam-agent` or a non-Linux OS, show **–**.

**Mobile app:** the dot next to the machine's name is green when the machine is online and red when it's offline.
The **Details** tab shows the main part's operating system, software versions, addresses, and modules, and the machine and part IDs.
It doesn't show other parts, last online time, or network health.

## Check resource health

On a machine's **CONFIGURE** page, look for a red exclamation icon on any resource card.
Click the icon or expand the **ERROR LOGS** panel to see errors produced by that resource.

While a module is not ready, the cards for the module and for the resources it provides show the module's state in place of the usual status pill:

- **BUILDING…**: a cloud build of an inline module is running.
- **DEPLOYING**: the machine has not picked up the module's new version yet.
- **PENDING**, **DOWNLOADING**, **LOADING**, **FIRST RUN**, **STARTING**, or **CLOSING**: the machine is fetching, setting up, starting, or stopping the module. Hover over **DOWNLOADING** to see how much has downloaded.
- **FAILED**: the module failed. Hover over the pill to see the error, which says how many times the module has failed if `viam-server` is retrying it. The card also shows a banner with the module's error, and on a resource card the banner names the module and has a **Go to module** button.

On `viam-server` versions before v1.17.0, a registry module's card doesn't show **FIRST RUN**, or **FAILED** when the module's first-run setup fails.

On a resource card the label names the module, for example **MODULE DEPLOYING**.
While the module is in one of these in-progress states, the cards hide their error logs and error count, with a note saying so, because those errors are likely left over from the module's last run.
The exception is a registry module updating to a new version while its previous version keeps running: its errors stay visible, because they come from the running version.
Once the module fails, its own errors show again, but a resource card keeps hiding the resource's errors until the module is ready.

When an update to a registry module fails while the previous version keeps running, the module card shows a yellow **UPDATE FAILED** pill, the cards show a warning banner, and errors stay visible.
The sidebar flags the same states on module and resource rows, for example **module failed** or **build failed**.

**Mobile app:** on the **Control** tab, each resource card shows a status, such as **READY** or **UNHEALTHY**.
If a card shows an error count, tap it to open that resource's logs.
The mobile app doesn't show the module states in this section.

For more detailed debugging, see [Troubleshoot problems](/monitor/troubleshoot/).

## Test a machine remotely

On the [**CONTROL** tab](/monitor/default-interface/), you can remotely operate the machine and test each configured resource without writing code.

**Mobile app:** the **Control** tab has cards for many of the same resources. See [Viam mobile app controls](/monitor/default-interface/#viam-mobile-app).

## Use the command line

Check machine status from the CLI:

```sh {class="command-line" data-prompt="$"}
viam machines status --machine <machine-name-or-id>
```

Check a specific part:

```sh {class="command-line" data-prompt="$"}
viam machines part status --part <part-name-or-id>
```

List all parts on a machine:

```sh {class="command-line" data-prompt="$"}
viam machines part list --machine <machine-name-or-id>
```

Replace the placeholder values with your machine name or ID.
You can find the machine name on the machine's page in the Viam app.
To find the machine ID, click the **...** menu on the machine's page and select **Copy machine ID**.

## Set up offline alerts

To receive an email, webhook, or push notification when a machine goes offline, configure a trigger.
See [Set up alerts](/monitor/alert/).

**Mobile app:** you can [receive alerts on your phone](/monitor/alert/#receive-alerts-on-your-phone), but you set up the trigger in the web app.
