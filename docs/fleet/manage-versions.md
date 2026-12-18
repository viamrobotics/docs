---
linkTitle: "Manage versions and rollouts"
title: "Manage software versions and rollouts"
weight: 35
layout: "docs"
type: "docs"
description: "Control which software versions reach your machines, stage rollouts with fragment tags, and verify what each machine is running."
capabilities: ["fleet-deployment"]
diataxis: how-to
---

Control which software versions your machines run, when updates are applied, and how to confirm a rollout actually reached every machine. By default, machines track the latest version of every module and model. Use version pinning, fragment tags, and maintenance windows to control rollouts more precisely.

## Version pinning options

Each module and ML model package on a machine (configured directly or through a fragment) has a version field with three options:

- **Latest version** (default): the machine downloads the newest version on its next config sync. Updates happen as soon as a new version is available.
- **Pin to version**: the machine stays on a specific version string and never updates automatically.
- **Pin to tag**: the machine uses whichever version the fragment tag currently points to. See [fragment tags](/fleet/reuse-configuration/#version-and-tag-fragments-for-staged-rollouts).

{{% alert title="Caution" color="caution" %}}
When a module updates, it restarts. If the module is performing work that cannot be safely interrupted, pin to a specific version and update manually during planned maintenance.
{{% /alert %}}

To change the version strategy, navigate to the machine's **CONFIGURE** tab, find the module or fragment card, and update the version setting.

## Maintenance windows

A maintenance window tells `viam-server` when it is safe to apply configuration updates. Without a maintenance window, configuration changes (including module version updates) take effect immediately on sync. With a maintenance window, changes are held until the window opens.

Maintenance windows use a sensor-based approach: you configure a sensor that returns a boolean value indicating whether maintenance is allowed, or you have the part [follow another part's window](#follow-another-parts-maintenance-window). When the sensor returns `true`, `viam-server` applies pending configuration changes. When it returns `false`, changes are deferred.

### Configure a maintenance window

1. Create a sensor (or use an existing one) that returns a boolean reading indicating whether maintenance is allowed. For example, a sensor that returns `true` during off-hours and `false` during production.
1. On the machine's **CONFIGURE** tab, click **+**, open the **Advanced** submenu, and select **Maintenance window**.
1. In the maintenance card, set:
   - `sensor_name`: the name of the sensor to read.
   - `maintenance_allowed_key`: the key in the sensor's readings that contains the boolean value.
1. Click **Save**.

When the part is online and runs `viam-server` v1.18.0 or later, the maintenance card's heading shows the window's current status.
Earlier versions of `viam-server` don't report a maintenance status, so the card shows none.

<!-- prettier-ignore -->
| Status | Meaning |
| ------ | ------- |
| **Allowed** | The maintenance window currently allows configuration changes on this part. |
| **Blocked** | The maintenance window is currently blocking configuration changes on this part. |
| **Following** | The part [follows another part's maintenance window](#follow-another-parts-maintenance-window), so whether its changes apply depends on the followed part's state. |
| **Disabled** | The maintenance window is disabled and doesn't block configuration changes. |

While any part of the machine is blocked, the machine page's header shows **Maintenance blocked**.
Click it to list the blocked parts, each with a **Maintenance window configuration** link that opens that part's maintenance card.
A part that follows another part never shows as blocked itself: the header lists the followed part, if it belongs to the same machine.

If you click **Save** while any part of the machine is blocked, the app asks **Save outside of maintenance window?**
Click **Save anyway** to store the changes in the cloud.
A blocked part applies them when its maintenance window allows it, except for changes to the maintenance configuration itself, which always apply.
Click **Cancel** to go back without saving.

To turn a maintenance window off without deleting it, open the maintenance card's **...** menu, select **Disable**, and click **Save**.
The window stays in the part's configuration with `disabled` set to `true`, but the machine doesn't receive it, so configuration changes apply immediately.
To turn it back on, select **Enable** from the same menu and save.
**Disable** isn't available for a maintenance window that comes from a fragment.

While the maintenance window is closed (sensor returns `false`), `viam-server` continues running with its current configuration. This includes a window that closes partway through an update: in `viam-server` v1.12.0 and later, `viam-server` re-checks the sensor before it restarts anything, and if the sensor no longer returns `true` it holds the update and tries again on the next config poll. When the window opens, all pending changes are applied at once.

On machines running `viam-server` v1.17.0 or later, a closed window also blocks module restarts that you request from the CLI. `viam module restart` and hot reloads that restart a module already on the machine, such as `viam module reload-local`, fail right away with an error like `rpc error: code = FailedPrecondition desc = maintenance window blocking module restart`, instead of waiting. The first reload of a module onto a machine doesn't restart anything, so it isn't refused: the CLI waits for the machine to apply the new configuration, which the closed window holds back, and times out after 5 minutes. Earlier versions of `viam-server` didn't check the window for these requests: `viam module restart` restarted the module anyway, and a hot reload reported the restart as successful, then timed out after 5 minutes waiting for the machine to apply the new configuration. To hot-reload a module on a development machine, open the window or remove the maintenance window from the machine's configuration.

### Follow another part's maintenance window

On machines running `viam-server` v1.18.0 or later, a part can follow another part's maintenance window instead of reading a sensor of its own.
Use this when several machines must reconfigure together, such as the machines on one production line: configure the maintenance window once on a main part, and point the other parts at it.

To set it up in the Viam app, open the follower part's maintenance card on the **CONFIGURE** tab and click one of:

- **Follow main part instead**: follows the main part of the same machine, using the machine's default owner API key. This button appears only on a part that isn't the main part.
- **Follow another part…**: enter the followed part's **Address**, **API key ID**, and **API key**, then click **Follow**.

Then click **Save**.
While a part follows another, its card names the followed part's address and has a **Stop following main part** button, or **Stop following machine** if it follows a part other than its machine's main part.
When you first add a maintenance window to a machine's main part and the machine has other parts, the app asks whether to make every other part follow it, which overwrites their own maintenance windows.

In the follower part's JSON configuration, `follow_part` takes the followed part's address and an `auth` object in the same form as a [remote part's](/hardware/multi-machine/add-a-remote-part/):

```json
"maintenance": {
  "follow_part": {
    "address": "line-main.abc123.viam.cloud",
    "auth": {
      "credentials": {
        "type": "api-key",
        "payload": "<api-key-payload>"
      },
      "entity": "<api-key-id>"
    }
  }
}
```

Each time the follower has a configuration change to apply, it asks the followed part for its maintenance status through [`GetMachineStatus`](/reference/apis/robot/#getmachinestatus), which on `viam-server` v1.18.0 and later reports a `maintenance_status` with `allowed` and a `reason`:

- If the followed part allows maintenance, the follower applies its changes.
- If the followed part doesn't allow maintenance, or the follower can't reach it within 10 seconds, the follower holds its changes and checks again on the next config poll.
- If the followed part runs a `viam-server` older than v1.18.0, it reports no maintenance status. The follower treats that as allowed and logs an error asking you to upgrade the followed part.

If you set `follow_part` together with `sensor_name` and `maintenance_allowed_key`, `follow_part` wins and the follower logs a warning.
Follow chains aren't supported: point every follower at the part whose window decides, not at another follower.
A part that itself follows another part reports maintenance as allowed, and its followers log an error naming the part to follow instead.

## Staged rollouts with fragment tags

For fleets where you want to test changes before deploying to all machines, use the fragment tag workflow. This is the closest equivalent to a canary deployment in Viam: instead of allocating a percentage of devices automatically, you assign tags to fragment revisions and re-tag to promote.

1. Create `stable` and `development` tags on your fragment. See [fragment tags](/fleet/reuse-configuration/#create-a-tag).
2. Pin production machines to the `stable` tag.
3. Pin test machines to the `development` tag.
4. Make changes to the fragment and save.
5. Move the `development` tag to the new revision.
6. Verify the changes on test machines.
7. Move the `stable` tag to the new revision. All production machines update.

This gives you a manual gate between development and production without maintaining separate fragments.

## Verify a rollout across the fleet

After you push an update, you need to confirm every machine actually received it. The fleet dashboard at [app.viam.com/fleet/machines](https://app.viam.com/fleet/machines) shows whether each machine is online but does not currently display per-machine version or config information. To check what each machine is running, query the machines directly.

### Check that machines picked up a config change

To confirm each machine pulled a new config revision, use the Python SDK's `get_machine_status` on the machine and read the returned revision. Most rollouts change a fragment that machines depend on, so the config revision is the right signal that the change landed.

```python
from viam.robot.client import RobotClient
from viam.rpc.dial import Credentials, DialOptions


async def get_revision(machine_address, api_key, api_key_id):
    creds = Credentials(type="api-key", payload=api_key)
    opts = DialOptions(auth_entity=api_key_id, credentials=creds)
    machine = await RobotClient.at_address(machine_address, opts)
    status = await machine.get_machine_status()
    return status.config.revision
```

Find each machine's address, API key, and API key ID on the machine's **CONNECT** tab in the Viam app. To check the entire fleet, list machines with `AppClient.list_robots`, connect to each, and compare the returned revision to the one you expect.

### Check viam-server or viam-agent version

The cloud stores `viam_server_version` and `viam_agent_version` for each machine part, but the `ListMachineSummaries` RPC that returns them is not yet wrapped in the Python SDK or exposed through the CLI. To read these versions today, make a direct gRPC call to the app service.

For what happens when a deployed agent or `viam-server` version fails to start, see [Limitations](#limitations).

## Limitations

- Maintenance windows require a sensor that produces a boolean reading. There is no built-in time-based scheduling for maintenance windows; you need a sensor module or logic module that returns `true` during your desired maintenance period. For a time-range window, the maintenance card links to the [`viam:maintenance` module](https://app.viam.com/module/viam/maintenance).
- There is no built-in canary or percentage-based rollout. Use fragment tags as a manual gate.
- Rollback is manual at every layer:
  - Fragment-level rollback: revert the fragment to a previous revision, or pin machines to an older version.
  - Agent and `viam-server` rollback: viam-agent does not automatically revert when a deployed version fails to start. Edit the cloud config to pin a known-good version.
- Per-machine version status is not displayed in the fleet dashboard today. Use the Python SDK or direct gRPC (see [Verify a rollout across the fleet](#verify-a-rollout-across-the-fleet)) to find machines stuck on an old version.

## Related pages

- [Reuse configuration](/fleet/reuse-configuration/) for fragment creation and tag management
- [Deploy software](/fleet/deploy-software/) for deploying modules through fragments
- [Deploy ML models](/fleet/deploy-ml-models/) for deploying models through fragments
