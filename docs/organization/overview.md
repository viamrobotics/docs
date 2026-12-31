---
linkTitle: "Overview"
title: "Organizations, locations, and access"
weight: 5
layout: "docs"
type: "docs"
no_list: true
description: "Understand how Viam organizes machines into organizations and locations, and how access control works at each level."
capabilities: ["org-management"]
diataxis: explanation
aliases:
  - /cloud/machines/
  - /fleet/robots/
  - /fleet/machines/
  - /cloud/locations/
  - /fleet/locations/
  - /cloud/organizations/
  - /fleet/organizations/
  - /fleet/account/
  - /cloud/account/
---

Viam organizes your machines into a three-level hierarchy: organizations contain locations, and locations contain machines.
This hierarchy is also the foundation for access control.
You grant permissions at any level, and they apply to everything within that level.

## Organization, location, and machine hierarchy

{{<imgproc src="/fleet/fleet.svg" class="fill aligncenter" resize="800x" style="width: 600px" declaredimensions=true alt="Two locations within an organization">}}

**Organizations** are the top-level grouping.
An organization typically represents a company or team.
Each organization has its own members, API keys, billing, and data region.

**Locations** group machines within an organization.
A location can represent a physical site, a project, or any logical grouping that makes sense for your fleet.
You can nest locations up to three levels deep to create sub-groupings.

**Machines** are individual devices running `viam-server`.
Each machine belongs to exactly one location.

### How the hierarchy affects access

When you grant a user or API key access at a given level, the permissions apply to everything below it:

- **Organization-level access** grants access to all locations and machines in the organization.
- **Location-level access** grants access to all machines in that location and its sub-locations.
- **Machine-level access** grants access to only that specific machine.

This means you can use the hierarchy to approximate team boundaries even without an explicit team or group feature.
For example, create a "Production" location and a "Testing" location, then grant field operators access only to "Production."

For details on what each role can do, see [Permissions](/organization/rbac/).

### Choose your structure

Before connecting devices, decide how you want to group your machines:

- **By physical site**: one location per office, warehouse, or deployment site.
- **By project or environment**: locations for "Production," "Staging," and "Development."
- **By customer**: if you deploy machines to customers, one location per customer lets you share access with that customer's organization.

You can combine these approaches using nested locations.
For example, a "Chicago warehouse" location could contain "Floor 1" and "Floor 2" sub-locations.

## Create and manage organizations

### Create an organization

1. Log into [the Viam app](https://app.viam.com).
1. Click the organization dropdown in the top navigation bar and click the **+** button.
1. Name the organization.
1. From the **Data region** dropdown, choose where Viam should store your data. See [Choose data region](/organization/data-regions/).
1. Click **Create**.

### Rename an organization

You must be an organization owner.

1. Click the organization name in the top navigation bar and click **Settings**.
1. In the **Details** section, change the name and click **Rename**.

Renaming an organization doesn't change its [public namespace](#set-a-public-namespace).

### Set a public namespace

A public namespace is your organization's unique name in the Viam registry.
You need one to make a fragment or a registry item, such as a module or ML model, public or unlisted, or to [host an app with Viam Applications](/build-apps/hosting/deploy/).
Items you publish are identified by it, for example `acme:my-module`.

You must be an organization owner.

1. Click the organization name in the top navigation bar and click **Settings**.
1. In the **Details** section, set a **Public namespace**.

A namespace must be 3 to 39 characters long, contain only lowercase letters, numbers, and dashes, and start and end with a letter or number.
Another organization can't already be using it.

You can rename the namespace up to four times, and you can always switch back to one your organization used before.
After the fourth rename, contact support to change it again.
Renaming it changes the IDs of your organization's registry items.
Viam still recognizes their old IDs, but update your configurations to use the new ones.

### Delete an organization

1. Delete all locations in the organization.
1. Delete all [fragments](/fleet/reuse-configuration/) the organization owns.
   You can't delete a fragment while any machine uses it, including machines in other organizations.
1. Click the organization name in the top navigation bar and click **Settings**.
1. At the bottom of the page, click **Delete organization**.

### Restrict sign-in methods

Organization owners can restrict which sign-in methods members can use.
By default, all methods are allowed: password, Google, GitHub, and Apple.

1. Click the organization name in the top navigation bar and click **Settings**.
1. In the **Security** section, toggle **Restrict sign-in methods**.
1. Select the sign-in methods you want to allow.
1. Click **Save**.

Members who attempt to sign in with a restricted method are redirected to choose an allowed method.

You can also restrict sign-in methods programmatically using the [`UpdateOrganization`](/reference/apis/fleet/#updateorganization) API method.

## Create and manage locations

### Create a location

1. Click the organization name in the top navigation bar and click **Locations**.
   A default location called `First Location` is created automatically for new organizations.
   Use the **...** menu to rename it.
1. To create additional locations, click **+ Add location**.

### Create sub-locations

1. Create a new location using **+ Add location**.
1. On the new location's page, click the **...** menu and click **Move**.
1. Choose a parent location.

You can nest locations up to three levels deep.

### Move a machine to a different location

Organization owners and location owners can move machines between locations.

1. Navigate to your machine's page.
1. Click the **...** (**Machine actions**) button next to the machine's name.
1. Select **Move to a new location**.
1. Choose the destination location and confirm.

{{< alert title="Important" color="caution" >}}
Moving a machine changes its network address and its access permissions.
Users with access to the old location lose access, and users with access to the new location gain access.
Historical data stays associated with the original location.
{{< /alert >}}

### Share a location with another organization

To give another organization access to a location, see [Share a location with an organization](/organization/access/#share-a-location-with-an-organization).

### Move a machine to a different organization

You can't move a machine from one organization to another, even if you own both.

If people in the other organization need to work with the machine, [share its location](/organization/access/#share-a-location-with-an-organization) with that organization instead.
Owners of the other organization get the **Owner** role on the shared location, operators get the **Operator** role, and members get no access.
See [Role-based access control](/organization/rbac/) for what each role can do.
To let someone call only some of a machine's API methods, invite them to your organization with the **Member** role and define an [access policy](/organization/fine-grained-permissions/).

To run the same hardware in another organization, create a new machine there, copy the configuration, and switch the computer that runs the machine over to the new machine's credentials:

1. Check what the configuration depends on.
   Machines in the target organization can't use private modules, private ML models, or private fragments from the original organization, or API keys and other credentials issued for it.
   Make those modules, models, and fragments public or unlisted, or add equivalents to the target organization.
   Making a module, model, or fragment public or unlisted requires the original organization to have a public namespace, which you set in the organization's **Settings**.
   Create any API keys the configuration needs in the target organization.
1. In the target organization, [create a new machine](/set-up-a-machine/first-machine/#1-create-a-machine-in-the-viam-app).
1. Copy the configuration.
   On the original machine's **CONFIGURE** tab, switch to [JSON mode](/hardware/machine-configuration/#editing-configuration), copy the configuration, and paste it into the new machine's JSON mode.
1. In the new machine's configuration, replace the private resources and credentials you found in the first step.
1. On the computer that runs the machine, replace its cloud credentials.
   This step assumes a Linux computer running `viam-agent`.
   At the top of the new machine's page, click the status dropdown, which shows **Awaiting setup** until the machine connects, copy the **Machine cloud credentials**, and save them to <FILE>/etc/viam.json</FILE>, replacing the existing file.
   Then restart `viam-agent`:

   ```sh {class="command-line" data-prompt="$"}
   sudo systemctl restart viam-agent
   ```

If the machine has more than one part, repeat steps 3 to 5 for each part.

When the new machine shows as online, the original machine has no computer connected to it.
You can keep it or delete it.

{{< alert title="Caution" color="caution" >}}
Deleting the original machine keeps its synced data in the original organization, unless its data management service sets [`delete_data_on_part_deletion`](/data/reference/#platform-managed-service-settings) to `true`.
In that case, deleting the machine also deletes all of its data in the cloud.
{{< /alert >}}

#### What happens to the machine's data

Data the original machine synced, including datasets and sequences built from it, stays in the original organization.
To use it in the target organization, [export it](/data/export-data/), then upload it to the new machine with [`BinaryDataCaptureUpload`](/reference/apis/data-client/#binarydatacaptureupload) or [`TabularDataCaptureUpload`](/reference/apis/data-client/#tabulardatacaptureupload).
Pass each file's original component name, method name, and capture times from the export's metadata, so the data appears under **Images** or **Sensors** and you can filter it, add it to datasets, and build sequences over it.
Then rebuild any datasets, and [create sequences over the uploaded data](/data/sequences/#from-existing-data) to recreate any sequences.

Data captured on the computer that hasn't synced yet uploads to the target organization as the new machine's data.
For example, readings captured while the computer was offline, before you replaced its credentials, sync to the new machine once it's back online.

## Your account

### Create an account and log in

Navigate to [app.viam.com](https://app.viam.com).
Click **Sign Up** to create an account using Google, GitHub, Apple, or email.
If you already have an account, click **Log In**.

To reset a forgotten password, click **Forgot password** on the login page.

{{< alert title="Note" color="note" >}}
Accounts created from different authentication providers (for example, Google and email) are separate accounts, even if they use the same email address.
{{< /alert >}}

### Sign out

Click your profile icon in the upper-right corner and click **Sign out**.

### Delete your account

Contact [contact@viam.com](mailto:contact@viam.com) to delete your account.
Account deletion may result in destruction of associated content.

### CLI authentication

You can authenticate with the Viam CLI using either interactive login or an API key:

```sh {class="command-line" data-prompt="$"}
viam login
```

```sh {class="command-line" data-prompt="$"}
viam login api-key --key-id <key-id> --key <key>
```

To check who you are currently authenticated as:

```sh {class="command-line" data-prompt="$"}
viam whoami
```

If you work with multiple organizations or API keys, you can set up CLI profiles to switch between credentials:

```sh {class="command-line" data-prompt="$"}
viam profiles add --profile-name production --key-id <key-id> --key <key>
```

```sh {class="command-line" data-prompt="$"}
viam profiles list
```

You can also set default org and location for CLI commands:

```sh {class="command-line" data-prompt="$"}
viam defaults set-org --org-id <org-id>
```

```sh {class="command-line" data-prompt="$"}
viam defaults set-location --location-id <location-id>
```

For the full CLI reference, see [CLI](/cli/reference/).

## FAQ

### Can I move a location to a different organization?

No.
You can [share a location](/organization/access/#share-a-location-with-an-organization) with another organization, but the location stays in its original organization.
Machines in a shared location continue to use the primary organization for data association, private ML models, and registry items.

### Can I rename my organization after creation?

Yes, if you are an organization owner.
See [Rename an organization](#rename-an-organization).

### Can I move a machine across organizations?

No.
You can only move a machine to a different location within the same organization.
To run the same hardware in another organization, set up a new machine there.
See [Move a machine to a different organization](#move-a-machine-to-a-different-organization).

## Next steps

- [Control access](/organization/access/) to your machines by granting and revoking permissions.
- [Manage API keys](/organization/api-keys/) for programmatic and CLI access.
- Review the [permissions reference](/organization/rbac/) to understand what each role can do.
