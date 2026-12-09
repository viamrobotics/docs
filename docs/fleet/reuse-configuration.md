---
linkTitle: "Reuse configuration"
title: "Reuse configuration with fragments"
weight: 10
layout: "docs"
type: "docs"
description: "Create reusable configuration templates and apply them across multiple machines."
capabilities: ["machine-config", "fleet-deployment"]
diataxis: how-to
aliases:
  - /fleet/fragments/
  - /manage/fleet/reuse-configuration/
---

As a fleet grows, machines tend to drift into unique, undocumented configurations (often called "snowflake robots") because each one was set up by hand. Fragments solve this: a fragment is a reusable configuration template that you apply to many machines, and when you update the fragment, every machine that uses it receives the change.

## Prerequisites

- A Viam account with an organization. See [get started](/set-up-a-machine/) if you have not set up your first machine yet.
- At least one machine connected to Viam.

## When to use fragments

Use fragments when you have multiple machines that share the same configuration, either entirely or with small per-machine differences. Common examples:

- A fleet of identical robots that all need the same camera, motor, and control logic
- Machines in different locations that share most configuration but have different WiFi credentials or sensor thresholds
- A standard module deployment that you want to roll out to all machines in an organization

If every machine has a unique configuration with nothing in common, direct per-machine configuration may be simpler.

## Create a fragment

1. Navigate to [app.viam.com/fragments](https://app.viam.com/fragments) and click **Create fragment**.
1. Enter a name for the fragment and click **Create fragment**.

Viam creates an empty, private fragment and opens it in the fragment editor.

To change who can use the fragment, pick a visibility from the visibility dropdown in the fragment page's header:

- **Private**: only your organization can see and use this fragment. This is the default.
- **Public**: any Viam user can see and use this fragment.
- **Unlisted**: anyone with the link can view and use it, but it does not appear in search results.

Both **Public** and **Unlisted** require your organization to have a public namespace. If it doesn't have one, the Viam app prompts you to set one.

The fragment editor works just like the machine configuration editor. You can use the visual **Builder** to add resources, or switch to the **JSON** view to edit the configuration directly.

### Add resources to the fragment

In the fragment editor sidebar, click **+** to add:

- **Blocks**: components and services (cameras, motors, sensors, vision services, and so on), and other fragments. Adding a fragment here nests it (fragments can include other fragments, up to 5 levels deep).
- **Code**: inline control code.
- **Trigger**
- **Job**
- **Folder**
- **Advanced**: machine settings, a maintenance window, billing, or a remote part.

Nested fragments let you compose configuration libraries. For example, a `base-robot` fragment can include separate `motor-pair` and `camera-array` fragments, so you can swap out the camera array without rewriting the base.

Click **Save** after adding and configuring your resources.

## Turn a working machine into a fragment

If you already have a machine that works the way you want, you can use its configuration as the starting point for a fragment.
There is no single action for this in the Viam app: you copy the machine's JSON into a new fragment, then replace the copied resources on the original machine with the fragment.

1. Copy the machine's configuration from the **JSON** view of its **CONFIGURE** tab, or run `viam machines part config --part=<part-id>`.
   Neither includes the contents of fragments the machine already imports.
1. [Create a fragment](#create-a-fragment), switch to its **JSON** view, and paste the configuration.
1. Before you save, decide what every machine shares and what stays per-machine, and edit the pasted JSON to match:

   - Remove settings that belong to one device or user, such as `network`, `auth`, Wi-Fi or agent settings, and `access_policy`. An access policy in a fragment grants access on every machine that imports it.
   - Replace device-specific values with [variables](#customize-fragments-with-variables), or leave them out so each machine sets them. Look for IP addresses, serial port paths under `/dev/serial/by-id/`, webcam `video_path` values that contain USB serial numbers, and local paths such as `/home/<user>/...`.
   - Leave environment-specific settings, such as obstacle positions, on the machine if they differ between sites.
   - Keep local modules (`"type": "local"`) only if their `executable_path` exists on every machine.
   - Decide whether fragments the machine already imports should be nested in the new fragment or stay on the machine.
   - Prune leftovers you don't need, such as disabled resources.
   - If the JSON contains a `cloud` section, remove it. Viam ignores it in fragments and generates it for each machine.
   - If the fragment will be public, remove any basic-auth credentials from trigger webhooks. Public fragments can't contain them.

   <!-- VERIFY: the app's JSON view copy had no `cloud` section; check whether `viam machines part config` output includes one, or drop the `cloud` bullet. -->
   <!-- VERIFY: are the machine's own `fragments` imports included in the app JSON view copy or not? Live test said they weren't carried over; confirm and say so in step 1 if so. -->

1. Save the fragment and copy its ID.
1. On the original machine, remove the copied resources and add the fragment in the same save.
   In **JSON** view, replace the sections you copied (for example, `components`, `services`, and `modules`) with a `fragments` entry, adding `variables` if the fragment uses any:

   ```json
   {
     "fragments": [
       {
         "id": "<fragment-id>",
         "variables": {
           "arm-ip": "192.168.1.10"
         }
       }
     ]
   }
   ```

   <!-- VERIFY: does the JSON view let you delete sections and add the fragments entry in one save cleanly, and does the Builder offer an equivalent path that's easier to describe? -->

1. Click **Save**, then [verify the configuration](#verify-the-configuration). **View debug configuration** shows the fragment merged with the machine's own settings.

{{< alert title="Don't keep the originals" color="caution" >}}
Viam merges a fragment with the machine's own configuration by combining lists such as `components`, `services`, and `modules`, without removing duplicates.
If you add the fragment without removing the resources you copied, every resource exists twice, and the machine stops both copies.
A [prefix](#avoid-resource-name-conflicts-with-a-prefix) doesn't fix this for modules, packages, or processes, which are never prefixed.
{{< /alert >}}

<!-- VERIFY: confirm on a live machine what the user sees when duplicates are present (app "multiple resources use name" warning, RDK "cannot add duplicate resource" log) and whether to quote either message here. -->

To change the fragment later, edit it on its page in the Viam app, or edit one of its resources on this machine and write the change back to the fragment (see [Override specific settings](#override-specific-settings)).
Changes reach every machine that tracks the fragment's latest revision.

## Apply a fragment to a machine

{{< alert title="CLI coverage" color="note" >}}
The CLI can apply fragments to a machine part and remove them, and the [`viam fragment` command](/cli/reference/#fragment-alias-fragments) (alias `fragments`) can list fragments, get a fragment's details, and view its revision history. Editing a fragment's contents, setting variables, overriding fields, tagging revisions, and pinning machines to versions all require the Viam app or the JSON config.
{{< /alert >}}

### In the Viam app

1. Navigate to your machine's **CONFIGURE** tab.
1. Click **+** and select **Blocks**.
1. Search for your fragment by name and select it.
1. Click **Add to machine**.
1. Click **Add to machine** again to confirm.
1. Click **Save** in the upper right corner.

The fragment's resources now appear on the machine's configuration page. The machine downloads and applies the configuration on its next sync.

### With the CLI

```sh {class="command-line" data-prompt="$"}
viam machines part fragments add \
  --part=<part-id> \
  --fragment=<fragment-name-or-id>
```

To find your part ID, run `viam machines part list --machine=<machine-id>`. Pass either the fragment's name (visible on its page in the Viam app) or its ID. To copy the ID, click the **...** menu at the top of the fragment's page, or the **...** menu on a fragment added to a machine's **CONFIGURE** tab, and select **Copy fragment ID**. The ID is also in the URL of the fragment's page. Names created in the Viam app contain only letters, numbers, and dashes, so they don't need shell quoting.

If you omit `--fragment`, the CLI prompts you to pick a fragment interactively from the ones available to you.

To apply a fragment across many machines, see [Automate with scripts](/cli/automate-with-scripts/).

### Avoid resource name conflicts with a prefix

If a machine already has a resource with the same name as one in the fragment, or if you apply the same fragment twice, you need a prefix to avoid name collisions.

When you add a fragment that's already on the machine, the Viam app prompts you for a prefix.

A clash between a fragment resource and an existing machine resource doesn't prompt you. Instead, the machine's configuration shows an error such as `multiple resources use name camera-1`. To fix it, open the fragment card's **Prefix** section and click **Add prefix**. To remove a prefix later, click **Remove prefix**.

The prefix is prepended to the name of every component, service, job, remote, and trigger from the fragment. Modules, packages, and processes are never prefixed. For example, a component named `camera-1` in a fragment with prefix `front` becomes `front-camera-1`.

### Temporarily disable a fragment

To keep a fragment in the machine's configuration but skip loading its resources, disable it:

1. On the machine's **CONFIGURE** tab, find the fragment in the resource list.
1. Open the fragment's **...** menu and click **Disable resource**.
1. Click **Save**.

The fragment stays in your configuration, and the machine skips loading its resources on the next sync. To re-enable it, click **Enable resource** in the same menu. In JSON mode, set the fragment import's [`disabled` field](#json-reference-fragment-imports) to `true`.

## Customize fragments with variables

Fragments support variable substitution for values that differ between machines. Define a variable in the fragment's JSON configuration using the `$variable` syntax, then set the value when applying the fragment to each machine.

In the fragment's JSON editor, replace a value with a variable object:

```json
{
  "components": [
    {
      "name": {
        "$variable": {
          "name": "sensor-name"
        }
      },
      "model": "viam:sensor:ultrasonic",
      "type": "sensor",
      "attributes": {
        "trigger_pin": {
          "$variable": {
            "name": "trigger-pin",
            "default_value": "37"
          }
        },
        "echo_int_pin": {
          "$variable": {
            "name": "echo-pin"
          }
        }
      }
    }
  ]
}
```

When you apply this fragment to a machine, set the variable values in the fragment card's **Variables** section.

The `$variable` object takes these fields:

- `name` (string, required): the variable's name, which you set on each machine.
- `default_value` (any JSON type, optional): the value to use when a machine doesn't set the variable. It's used as-is, so a number, object, or array stays that type.

A variable the machine doesn't set uses its `default_value`, so in the example above `trigger_pin` is `"37"` unless the machine sets `trigger-pin`. If a variable has no `default_value` and the machine doesn't set it, Viam can't build the machine's configuration. The machine keeps running its last good configuration and reports an error that lists the missing variables (`variable(s) not defined: sensor-name, echo-pin`).

## Override specific settings

Sometimes you need to change a single value from a fragment without creating a new fragment. Use fragment overrides (called "fragment mods" in JSON) to modify, add, or remove specific fields.

In the machine's **CONFIGURE** tab, edit the card of a resource that came from the fragment, the same way you edit any other resource. The resource card then shows an "edited from" link to the fragment, and the fragment's card shows a **Modified** badge.

In JSON mode, overrides use the `fragment_mods` array with [MongoDB update operator syntax](https://www.mongodb.com/docs/manual/reference/operator/update/), which may look unfamiliar if you have not used MongoDB:

```json
{
  "fragment_mods": [
    {
      "fragment_id": "abcd1234-5678-efgh-ijkl-mnopqrstuvwx",
      "mods": [
        {
          "$set": {
            "components.motor1.attributes.max_rpm": 200
          }
        }
      ]
    }
  ]
}
```

The most common operators are `$set` (change or add a value) and `$unset` (remove a value). Other MongoDB update operators, such as `$inc`, `$push`, `$pull`, and `$rename`, also work. Overrides can't modify `billing` or `access_policy`.

If you added the fragment with a [prefix](#avoid-resource-name-conflicts-with-a-prefix), use the prefixed resource name in the path. For example, with the prefix `front`, the path to `motor1`'s `max_rpm` is `components.front-motor1.attributes.max_rpm`.

### Merge or revert an override

To undo an override, open the overridden resource's **...** menu and click **Revert changes**.

To make an override part of the fragment itself, open the resource's **...** menu and click **Merge changes**. Review the diff in the **Merge Changes into Fragment** dialog and click **Confirm**. This updates the fragment immediately, so every machine that tracks the fragment's latest version gets the change, and it saves the machine's configuration.

**Merge changes** is available only when the fragment is added to the machine once, with no variables set. It isn't available if the fragment is pinned to a version or tag, or if the fragment contains nested fragments.

The resource's JSON editor also shows a diff of the fragment changes, with the same merge and revert options.

## Version and tag fragments for staged rollouts

When you save a change to a fragment's configuration, Viam creates a new revision. You can pin machines to a specific revision or use tags to control rollouts.

### Create a tag

1. Navigate to your fragment's page.
1. Click **Versions** in the navigation bar.
1. Click **Add Tag**.
1. Enter a tag name (lowercase alphanumeric, hyphens, and underscores; cannot start with a digit or "v"; maximum 60 characters).
1. Select the revision to assign the tag to.
1. Click **Add tag**.

### Pin a machine to a tag or revision

On the machine's **CONFIGURE** tab, find the fragment card and look for the **Update version** section:

- **Latest version**: the machine always uses the newest fragment revision. This is the default.
- **Pin to version**: the machine stays on a specific revision number and never updates automatically.
- **Pin to tag**: the machine uses whichever revision the tag currently points to. When you move the tag to a new revision, the machine updates.

### Delete a tag

You can delete a tag only when nothing pins it. Before you delete one, find what uses it and move it to another version or tag:

- **Machines**: on the **Versions** page, the tag's **Org deployments** and **Machine deployments** counts show how many use it, including through nested fragments. To see which machines, open the fragment from the **Fragments in use** tab (see [Find which machines use a fragment](#find-which-machines-use-a-fragment)). The **Source** column shows each machine's pin, and **Nested** marks a pin that comes through another fragment. That list only includes machines in your organization. If **Org deployments** is above 1, machines in other organizations also pin the tag, and they must move off it first.
- **Fragments**: another fragment can import this one pinned to the tag. The Viam app doesn't list these, so check the imports of fragments that use this one.

Disabled fragment imports don't count.

To delete the tag:

1. Navigate to your fragment's page.
1. Click **Versions** in the navigation bar.
1. In the tag's row, click the delete icon.
   The icon only appears if you have write access to the fragment, and it's disabled while **Org deployments** or **Machine deployments** is above zero.
1. In the **Delete tag?** dialog, click **Delete tag**. You can't undo this.

If another fragment still pins the tag, Viam rejects the delete with an error like `tag "stable" is pinned by 0 machine part(s) and 1 fragment(s); move them to another version first`. Update that fragment's import, then try again.

### Staged rollout workflow

1. Create two tags on your fragment: `stable` and `development`.
2. Point `stable` at your current production revision.
3. Pin your production machines to the `stable` tag.
4. Make changes to the fragment. The new revision is created automatically on save.
5. Point `development` at the new revision.
6. Pin a few test machines to `development` and verify the changes work.
7. Once you have confirmed the changes work on your test machines, move `stable` to the new revision. All production machines update.

## Find which machines use a fragment

Before changing or removing a fragment, you usually want to know which machines use it.

**In the Viam app**, navigate to [app.viam.com/fragments](https://app.viam.com/fragments) and click the **Fragments in use** tab. This shows every fragment that at least one machine in your organization uses, along with the version pinned in your configuration and the version actually deployed on machines. It also flags how many machines are running a version older than the latest available. Click a fragment to see a per-machine breakdown of which version or tag each machine is pinned to, and whether an upgrade is available.

**Through the API**, Viam exposes `GetFragmentUsage` (returns a count of machines per revision) and `ListMachineSummaries` (returns the full list of machines and their resolved fragments). Neither is yet wrapped as a high-level method on the Python SDK's `AppClient`. To use them today, call the gRPC stubs from the proto bindings directly, or use any other gRPC client.

## Set default fragments for an organization

You can configure default fragments at the organization level so that every new machine part in the organization automatically uses them. Default fragments are added to every new part, including the first part of a new machine, whether you create it manually or through provisioning.

To configure default fragments, use the fleet management API's `UpdateOrganization` method with the `default_fragments` field.

Some organizations also have a **Default Fragments** tab on the organization's **Settings** page. This tab is not available to most organizations.

## JSON reference: fragment imports

In JSON mode on a machine's **CONFIGURE** tab, fragments are listed in the `fragments` array. An entry can be a plain fragment ID string, which tracks the latest revision, or an object that supports:

| Field       | Type    | Description                                                                                            |
| ----------- | ------- | ------------------------------------------------------------------------------------------------------ |
| `id`        | string  | The fragment ID. Required.                                                                             |
| `version`   | string  | Pin to a specific revision number or tag name. Omit to track the latest revision.                      |
| `prefix`    | string  | A string prepended to all resource names from this fragment. Use to avoid name collisions.             |
| `variables` | object  | A map of variable names to values, overriding the defaults defined in the fragment.                    |
| `disabled`  | boolean | Set to `true` to keep the fragment in your config but skip loading its resources. Defaults to `false`. |

Example:

```json
{
  "fragments": [
    {
      "id": "abcd1234-5678-efgh-ijkl-mnopqrstuvwx",
      "version": "stable",
      "prefix": "front",
      "variables": {
        "sensor_name": "front-ultrasonic",
        "trigger_pin": "15",
        "echo_pin": "16"
      }
    }
  ]
}
```

## Verify the configuration

After applying a fragment to a machine:

1. On the machine's **CONFIGURE** tab, confirm the fragment's resources appear in the resource list.
1. Click **Save** if you haven't already.
1. Go to the **CONTROL** tab and verify the fragment's components respond (for example, test a camera feed or read sensor values).
1. Check the **LOGS** tab for any configuration errors.

To see the fully resolved configuration with all fragments expanded, open the part's **...** menu on the **CONFIGURE** tab and select **View debug configuration**.

## Limitations

- Fragments can be nested up to 5 levels deep. Deeper nesting produces an error.
- Circular fragment references (fragment A includes fragment B which includes fragment A) are detected and rejected.
- You cannot add the same fragment to a machine twice without using a prefix.
- Fragment overrides use MongoDB update operator syntax, which may be unfamiliar. The visual editor handles common overrides without requiring JSON.

## Related pages

- [Deploy software](/fleet/deploy-software/) for deploying modules through fragments
- [Deploy ML models](/fleet/deploy-ml-models/) for deploying trained models through fragments
- [Manage versions](/fleet/manage-versions/) for version pinning and maintenance windows
- [Provision devices](/fleet/provision-devices/) for applying fragments to new devices automatically
