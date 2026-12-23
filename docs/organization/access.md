---
linkTitle: "Control access"
title: "Manage access with role-based access control"
weight: 10
layout: "docs"
type: "docs"
no_list: true
description: "To collaborate with others on your machines, you can grant users permissions for individual machines or entire locations."
capabilities: ["org-management", "mobile-app"]
diataxis: how-to
aliases:
  - /operate/control/api-keys/
  - /cloud/rbac/
  - /fleet/rbac/
  - /manage/manage/access/
---

To collaborate with others on your machines, you can grant users permissions for individual machines or entire locations.
Use the [web app](https://app.viam.com) to manage users and [API keys](#manage-api-key-access).
You can also [invite and remove organization members on your phone](#manage-access-on-your-phone).

For an overview of the resource hierarchy and how permissions work at each level, see [Organizations, locations, and access](/organization/overview/).
For details on what each role can do, see [Permissions](/organization/rbac/).

## Grant access

### Share resources with users

You must have the **Owner** role to be able to grant permissions.

1. On Viam, click on the organization dropdown in the top navigation bar.
2. Click on **Settings**.
3. Find the **Members** section of the organization settings page.
4. Click on **Grant access**.
5. Enter one or more email addresses in the **Emails** field.
   You can enter multiple addresses separated by commas or on separate lines.
   All invitations use the same role and resource.

6. Select an {{< glossary_tooltip term_id="organization" text="organization" >}}, a {{< glossary_tooltip term_id="location" text="location" >}}, or a {{< glossary_tooltip term_id="machine" text="machine" >}} as the **Entity** to share.

   Users with access to a location or organization can collaborate on the machines within it.

7. Select a role to assign to the user.

   For more information on roles and the permissions they provide, see [Manage access with Role-Based Access Control](/organization/rbac/).

8. Click **Send invitation** (or **Send invitations** if you entered multiple email addresses).

### Manage access on your phone

In the [Viam mobile app](/monitor/mobile-app/), tap the organization name at the top of the screen and select **Manage access**.
Tap an email address to see what access the person has.

As an organization owner, you can:

- **Invite a user.** Tap **Invite user**, choose **Operator** or **Owner**, enter the email address, and tap **Invite**.
  The form starts with **Owner** selected, so check the role before you send the invitation.
  Either role applies to the entire organization. Choose **Operator** for someone who only needs to operate machines.
- **Manage a pending invitation.** Expand the invited email address and tap **Resend invitation** or **Revoke**.
- **Remove a member.** Expand the member's email address, tap **Remove user**, and confirm **Yes**. This removes their membership in the organization.

Other members can leave the organization from their own row if another member remains.
Use the web app to [limit access to a location or machine](#limit-access-for-users), change roles, or [manage API keys](#manage-api-key-access).
If an invited user can sign in but can't open the organization, check the [sign-in restrictions](/organization/overview/#restrict-sign-in-methods).

### Accept or decline an invitation

Invitations you have received but not yet answered appear on your user settings page.

1. On Viam, click your initials in the top navigation bar to open the user menu.
2. Click **Settings**.
3. On the **Pending Invites** tab, find the organization's invitation.
   Each invitation shows the role you were invited with and the date it was sent.
4. Click **Accept** to join the organization, or click **Decline** and confirm with **Decline invite**.
   After you decline, an organization owner must resend the invitation before you can join.

### Share a location with an organization

You must have the **Owner** role to be able to share locations.

1. On Viam, click on the organization dropdown in the top navigation bar.
1. Select the organization that contains the location you want to share.
1. Navigate to the location you want to share.
1. Find the **Members & Sharing** section of the location page.
1. Click **Add organization**.
1. Select an organization you have access to in the dropdown or specify an organization ID (a string like `1ab2c3d1-1234-123a-abcd-abcdef123456`).
   Members of the org can find the organization ID on their organization settings page.
1. Click **Grant access**.

{{< alert title="Note" color="note" >}}
Once you share a _nested_ location (sub-location), its parent location cannot be changed.
{{< /alert >}}

## Limit access

### Limit access for users

You must have the **Owner** role to be able to limit permissions.

1. On Viam, click on the organization dropdown in the top navigation bar.
2. Click on **Settings**.
3. Find the **Members** section of the organization settings page.
4. Click on the user to open the access settings for the user.
5. Either change the role of the user from owner to operator with the dropdown or click on **Limit access** and change the resource the user has [access](/organization/rbac/).
   You can also remove the user by clicking on **Remove user**.
   {{< imgproc alt="The user invitation menu on the Organization settings page." src="/fleet/app-usage/limit-access.png" resize="800x" declaredimensions=true class="shadow" >}}

### Remove an organization from a shared location

You must have the **Owner** role to be able to share locations.

1. On [Viam](https://app.viam.com), click on the organization dropdown in the top navigation bar.
2. Select the organization that contains the location you want to share.
3. Navigate to the location you want to unshare.
4. Find the **Members & Sharing** section of the location page.
5. Click the **X** to the right of the organization you want to remove.
6. Click **Remove**.

## Manage API key access

You can also grant access through [API keys](/organization/api-keys/) scoped to an organization, location, or machine.
API keys are useful for programmatic access from SDK scripts, CI/CD pipelines, and automated workflows.

To add access to an existing API key, your own roles must cover every role the key already has.
For example, a location owner can't add their location to an organization-level key, or to a key that also has a role on a resource they don't own.
This keeps every key manageable by the people who can rotate and delete it.

See [Manage API keys](/organization/api-keys/) for instructions on creating, rotating, and revoking API keys.

## Collaborate safely

When you or your collaborators change the configuration of a machine or a group of machines, `viam-server` automatically synchronizes the configuration and updates the running resources within 15 seconds.
This means everyone who has access can change a fleet's configuration, even while your machines are running.

You can see configuration changes made by yourself or by your collaborators by selecting **History** on the right side of your machine part's card on the **CONFIGURE** tab.
You can also revert to an earlier configuration from the History tab.

{{% hiddencontent %}}
If someone updates the configuration and saves it while you are editing, Viam will show you a warning that your configuration is out of date when you try to save.
{{% /hiddencontent %}}

Machine [configuration](/hardware/configure-hardware/) and machine [code](/reference/sdks/) is intentionally kept separate, allowing you to keep track of versioning and debug issues separately.
