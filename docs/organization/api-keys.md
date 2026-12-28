---
linkTitle: "Manage API keys"
title: "Manage API keys"
weight: 25
layout: "docs"
type: "docs"
no_list: true
description: "Create, rotate, and manage API keys for programmatic access to your organization, locations, and machines."
capabilities: ["org-management"]
diataxis: how-to
---

API keys provide programmatic access to your Viam resources.
Each API key is scoped to a specific level of the [resource hierarchy](/organization/overview/) and assigned a role, so you can control exactly what it can access.

Use API keys to authenticate SDK connections, CLI scripts, and automated workflows.

## Choose the right scope

Every API key is scoped to an organization, location, or machine.
Follow the principle of least privilege: grant the narrowest scope that lets the key do its job.

| Use case                                 | Recommended scope |
| ---------------------------------------- | ----------------- |
| SDK connection to one machine            | Machine           |
| Automated deployment script for one site | Location          |
| CI/CD pipeline for module uploads        | Organization      |
| Monitoring dashboard for a location      | Location          |

## Choose the role

Each key is assigned a role: **Owner** or **Operator**.
Owner has full access at the key's scope.
Operator can control machines through the **CONTROL** tab and view some data, but cannot configure machines, view logs, or manage members.

How you create the key determines which roles you can choose:

| Creation path | Roles supported        |
| ------------- | ---------------------- |
| Viam app      | Owner or Operator      |
| Python SDK    | Owner or Operator      |
| Go SDK        | Owner or Operator      |
| CLI           | Owner only (hardcoded) |

If you need an Operator-role key, create it from the Viam app or an SDK. The CLI's `viam organizations api-key create`, `viam locations api-key create`, and `viam machines api-key create` commands always produce Owner-role keys.

For an SDK example with Operator role, see [Create an Operator-role key with the SDK](#create-an-operator-role-key-with-the-sdk) below.

For the full permission matrix, see [Permissions](/organization/rbac/).

## Create an API key

{{< tabs >}}
{{% tab name="Web UI" %}}

1. Navigate to the level where you want to create the key:
   - **Organization**: Click the organization name in the top navigation bar, then **Settings**. Find the **API keys** section.
   - **Machine**: Navigate to the machine's page and click the **CONNECT** tab.
1. Click **Generate key** or **Add key**.
1. Give the key a descriptive name (for example, `production-deploy-script` or `warehouse-monitoring`).
1. In the **API keys** list, copy the key and key ID. You can come back to this list and copy them again.

{{% /tab %}}
{{% tab name="CLI" %}}

Create a key at the organization, location, or machine level:

```sh {class="command-line" data-prompt="$" data-output="2-5"}
viam organizations api-key create --org-id <org-id> --name "deploy-pipeline"
Successfully created key:
Key ID: xxxx-xxxx
Key Value: xxxx-xxxx-xxxx
Keep this key somewhere safe; it has full write access to your organization
```

```sh {class="command-line" data-prompt="$" data-output="2-5"}
viam locations api-key create --location-id <location-id> --name "warehouse-monitoring"
Successfully created key:
Key ID: xxxx-xxxx
Key Value: xxxx-xxxx-xxxx
Keep this key somewhere safe; it has full write access to your location
```

```sh {class="command-line" data-prompt="$" data-output="2-5"}
viam machines api-key create --machine-id <machine-id> --name "arm-control"
Successfully created key:
Key ID: xxxx-xxxx
Key Value: xxxx-xxxx-xxxx
Keep this key somewhere safe; it has full write access to your machine
```

{{% /tab %}}
{{% tab name="Python" %}}

```python
from viam.app.app_client import APIKeyAuthorization
from viam.app.viam_client import ViamClient

client = await ViamClient.create_from_dial_options(...)
api_key, api_key_id = await client.app_client.create_key(
    org_id="<org-id>",
    authorizations=[
        APIKeyAuthorization(
            role="owner",
            resource_type="location",
            resource_id="<location-id>"
        )
    ],
    name="warehouse-monitoring"
)
```

{{% /tab %}}
{{< /tabs >}}

{{< alert title="Important" color="note" >}}
Store your API key securely.
The key value stays readable after you create it: anyone whose own role covers the key's access can copy it from the **API keys** list in the Viam app, and the SDK methods that [list keys](#list-api-keys) return it.
If a key is exposed, [rotate it](#rotate-a-key) or [delete it](#delete-a-key).
{{< /alert >}}

### Create an Operator-role key with the SDK

The CLI does not expose a `--role` flag, so use the Viam app or an SDK to create an Operator-role key. The Python example below passes `role="operator"` to `APIKeyAuthorization`:

```python
api_key, api_key_id = await client.app_client.create_key(
    org_id="<org-id>",
    authorizations=[
        APIKeyAuthorization(
            role="operator",
            resource_type="location",
            resource_id="<location-id>",
        )
    ],
    name="control-dashboard-readonly",
)
```

The Go SDK accepts the same role values through `APIKeyAuthorization` and `CreateKey`.

## List API keys

{{< tabs >}}
{{% tab name="Python" %}}

```python
keys = await client.app_client.list_keys(org_id="<org-id>")
for key in keys:
    print(f"{key.api_key.id}: {key.api_key.name}")
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
keys, err := client.ListKeys(ctx, "<org-id>")
for _, key := range keys {
    fmt.Printf("%s: %s\n", key.APIKey.ID, key.APIKey.Name)
}
```

{{% /tab %}}
{{< /tabs >}}

## Rotate a key

Key rotation lets you generate a new key value while keeping the same authorizations.
This is useful for periodic credential rotation or when a key may have been exposed.

To rotate without downtime:

1. Create a new key with the same scope and role.
1. Update all consumers (scripts, SDK connections) to use the new key.
1. Verify the new key works.
1. Delete the old key.

You can also rotate in place with the SDK, which generates a new key value and invalidates the old one immediately:

{{< tabs >}}
{{% tab name="Python" %}}

```python
new_key, new_key_id = await client.app_client.rotate_key(id="<api-key-id>")
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
newKeyID, newKey, err := client.RotateKey(ctx, "<api-key-id>")
```

{{% /tab %}}
{{< /tabs >}}

{{< alert title="Caution" color="caution" >}}
`rotate_key` invalidates the old key immediately.
Any consumer still using the old key will lose access.
For zero-downtime rotation, use the create-then-delete approach instead.
{{< /alert >}}

## Rename a key

Give a key a more descriptive name:

```go
_, _, err := client.RenameKey(ctx, "<api-key-id>", "new-descriptive-name")
```

{{< alert title="Note" color="note" >}}
`RenameKey` is currently available in the Go SDK only.
{{< /alert >}}

## Delete a key

Anything that uses a deleted key can no longer authenticate.

{{< tabs >}}
{{% tab name="Web UI" %}}

You must be an organization owner to delete a key in the Viam app.

- **Machine key**: Navigate to the machine's page, click the **CONNECT** tab, and select **API keys**.
  In the key's row, click the trash icon (**Delete API key**), then click **Delete** to confirm.
  This list shows every key that can reach the machine, including keys scoped to its location or organization, with the machine's default key first.
  Only keys with a role on the machine itself have a trash icon here: delete the others from the organization's settings.
  Deleting a key removes all of its access, not only its access to this machine.
- **Any key in the organization**: Click the organization name in the top navigation bar, then **Settings**.
  In the **API keys** section, click **Show details** on the key, click **Remove API key**, and confirm.

To delete your organization's default API key, you must also type `DELETE` to confirm.

{{% /tab %}}
{{% tab name="CLI" %}}

```sh {class="command-line" data-prompt="$"}
viam locations api-key delete --key-id=<api-key-id>
```

`viam machines api-key delete --key-id=<api-key-id>` does the same.
Both commands delete the key with the given ID, whatever its scope.

{{% /tab %}}
{{% tab name="Python" %}}

```python
await client.app_client.delete_key(id="<api-key-id>")
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
err := client.DeleteKey(ctx, "<api-key-id>")
```

{{% /tab %}}
{{< /tabs >}}

## Use an API key

### SDK connection

Use an API key to connect to a machine from your code:

```python
from viam.robot.client import RobotClient

opts = RobotClient.Options.with_api_key(
    api_key="<your-api-key>",
    api_key_id="<your-api-key-id>"
)
robot = await RobotClient.at_address("<machine-address>", opts)
```

### Script on your laptop

A script that runs on your own computer and connects to a machine needs three things: the machine address, an API key, and the API key ID.
Find the address, key, and key ID on the machine's **CONNECT** tab in the Viam app, or create a key as described in [Create an API key](#create-an-api-key).

Keep the key and key ID out of your source code by reading them from environment variables.
Set them in the shell that launches your script:

```sh {class="command-line" data-prompt="$"}
export VIAM_API_KEY_ID="<your-api-key-id>"
export VIAM_API_KEY="<your-api-key>"
```

Then read them in your script and pass them to the SDK along with the machine address:

```python
import os

from viam.robot.client import RobotClient

opts = RobotClient.Options.with_api_key(
    api_key=os.environ["VIAM_API_KEY"],
    api_key_id=os.environ["VIAM_API_KEY_ID"],
)
robot = await RobotClient.at_address("<machine-address>", opts)
```

The Python SDK reads `VIAM_API_KEY` and `VIAM_API_KEY_ID` on its own only in `ViamClient.create_from_env_vars()`, which connects to the Viam app rather than to a single machine.
For `RobotClient`, your script reads the variables itself, as above.

#### Use a viam.json file instead

Each machine part has a `viam.json` file that holds the part's cloud credentials under the `cloud` key: the part ID, a part `secret`, and an `api_key` block with a key ID and key.
To get the file on another computer, copy the machine's **Machine cloud credentials** from the machine's status menu in the Viam app and save them as `viam.json`, or download it from the command line (see [Set up machines with the CLI](/set-up-a-machine/with-cli/)).
A script can read the `api_key` block and authenticate with it the same way as in the previous section:

```python
import json
from pathlib import Path

from viam.robot.client import RobotClient

cloud = json.loads(Path("viam.json").read_text())["cloud"]
opts = RobotClient.Options.with_api_key(
    api_key=cloud["api_key"]["key"],
    api_key_id=cloud["api_key"]["id"],
)
robot = await RobotClient.at_address("<machine-address>", opts)
```

On a computer where `viam-agent` is installed, this file is at <FILE>/etc/viam.json</FILE>.
Some `viam.json` files have only the part ID and `secret`, with no `api_key` block.
The Python SDK can also authenticate with that secret as credentials of type `robot-secret`, when your script connects through the machine's cloud address.
For a script on a laptop, prefer a separate API key scoped to the machine, because you can revoke it without touching the machine.

{{< alert title="Treat keys like passwords" color="caution" >}}
Anyone with your API key and key ID, or your `viam.json` file, can act on your machine.
Do not put them in source code, commit them to version control, or share them in screenshots or chat.
If a key may have been exposed, [rotate or delete it](#rotate-a-key).
{{< /alert >}}

### CLI authentication

Authenticate the CLI with an API key:

```sh {class="command-line" data-prompt="$"}
viam login api-key --key-id <key-id> --key <key>
```

To manage multiple API keys, use CLI profiles:

```sh {class="command-line" data-prompt="$"}
viam profiles add --profile-name production --key-id <key-id> --key <key>
```

See [CLI authentication](/organization/overview/#cli-authentication) for more details.

## Best practices

- **Name keys descriptively.** Include the purpose and scope: `production-deploy-ci`, `warehouse-3-monitoring`, `dev-testing`.
- **Use the narrowest scope possible.** A script that only reads sensor data from one machine should use a machine-scoped Operator key, not an org-scoped Owner key.
- **Rotate keys periodically.** Use the create-then-delete pattern to avoid downtime.
- **Revoke keys when people leave.** List all keys with `list_keys` and delete any associated with departed team members.
- **Do not commit keys to version control.** Use environment variables or secret management tools.
