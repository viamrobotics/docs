---
linkTitle: "Viam mobile app"
title: "Viam mobile app for iOS and Android"
weight: 11
layout: "docs"
type: "docs"
description: "Install the Viam mobile app, sign in, find a machine, and see what you can do with it from your phone."
capabilities: ["mobile-app"]
diataxis: overview
---

The Viam mobile app lets you check on, operate, and troubleshoot your machines from a phone.
It uses the same account, organizations, and permissions as the [web app](https://app.viam.com).

This page is for anyone who operates or manages machines with Viam.
It shows you how to install the app, sign in, and find a machine, then links to a guide for each task you can do in the app.
To build a mobile app for your own users instead, see [Flutter setup](/build-apps/setup/flutter/).

You can't edit a machine's configuration directly in the mobile app.
To add or change components, services, or modules, use one of these:

- [The web app](/hardware/configure-hardware/), on the machine's **CONFIGURE** tab
- [The CLI](/cli/configure-machines/)
- [The Viam MCP server](/reference/mcp/), from an AI assistant that supports it
- [The fleet management API](/reference/apis/fleet/), from your own code
- [The Viam AI assistant](/hardware/ai-assistant/), which can save changes for you, including from [**Ask AI** on your phone](/hardware/ai-assistant/#use-ask-ai-on-your-phone)

## Get started

You need a Viam account that belongs to an organization.
If you're new to Viam, you can [create both in the app](#sign-in-and-find-your-machine).

- If you just received a device with Viam preinstalled, follow [End-user device setup](/fleet/end-user-setup/) instead.
- If you're starting with bare hardware, [set up your first machine](/set-up-a-machine/first-machine/) first.

### Install the app

{{% snippet "mobile-app-install.md" %}}

The mobile app steps in these docs match version 1.33.0. If your screens look different, update the app.

The app asks for notifications and, on iOS, local network access when you first sign in.
It asks for the other permissions when a feature needs them.
You can change permissions later in your phone's settings.

| Permission                  | Used to                                                                                                          |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Notifications               | Receive [machine alerts](/monitor/alert/#receive-alerts-on-your-phone)                                           |
| Bluetooth or nearby devices | [Set up a new device](/fleet/end-user-setup/#set-up-with-the-viam-mobile-app) over Bluetooth                     |
| Local network (iOS)         | Connect to machines on the same network as your phone                                                            |
| Location (Android)          | Find nearby devices during Bluetooth setup                                                                       |
| Camera                      | Take photos to upload, and track your phone's movement for [phone teleoperation](/teleop/phone/)                 |
| Photos                      | [Upload images](/data/capture-sync/upload-other-data/#upload-images-with-the-mobile-app) from your photo library |

### Sign in and find your machine

1. Sign in with the [same method you use on the web](/organization/overview/#create-an-account-and-log-in): email and password, Google, GitHub, or, on iOS, Apple.
   If you don't have an account, tap **Create account**. If someone invited you to an organization, [accept the invitation](/organization/access/#accept-or-decline-an-invitation) first. If you don't belong to any organization, the app asks you to create one.
1. Tap the organization name at the top of the screen.
   If you belong to more than one organization, choose one under **Other organizations**.
1. Tap **Locations** and select the location.
   Each machine in the list shows its status: **LIVE**, **OFFLINE**, or **AWAITING SETUP**.
1. Tap the machine name to open it.
   If the machine is offline, [check its connection](/monitor/troubleshoot/#machine-shows-as-offline).
1. To get back to this machine quickly, tap **...** > **Add to favorites**.
   Favorites appear on the **Favorites** tab and [sync with the web app](/monitor/monitor/#favorite-machines) in version 1.31.0 and later.

If you can't sign in or don't see your machine, see [Can't sign in or find a machine in the mobile app](#cant-sign-in-or-find-a-machine-in-the-mobile-app).

## Find your way around a machine

A machine's screen has these tabs:

- **Details** identifies the machine and its main part, and lists the part's modules. To restart a module, tap the refresh icon next to it.
- **Control** shows live readings and controls for each resource.
- **Logs** shows events and errors.

The **...** menu at the top of a machine holds machine-level actions such as favorites, **View machine config** (read-only JSON), restart, rename, and delete.

## What you can do in the mobile app

| Task                                    | Where in the app                           | Guide                                                                                             |
| --------------------------------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| Check machine status                    | Machine name and **Details**               | [Monitor machine status](/monitor/monitor/)                                                       |
| Watch a camera feed or sensor readings  | **Control** > camera or sensor card        | [Check a live reading](/monitor/default-interface/#check-a-live-reading)                          |
| Operate a motor, gripper, or arm        | **Control** > resource card                | [Viam mobile app controls](/monitor/default-interface/#viam-mobile-app)                           |
| Move an arm with your phone or hands    | **Control** > arm card                     | [Teleoperate an arm with your phone](/teleop/phone/)                                              |
| Change which cards appear               | **Control** > grid icon                    | [Choose a layout](/monitor/default-interface/#choose-a-layout)                                    |
| Check that captured data is syncing     | **Control** > data manager card            | [Verify sync on your phone](/data/capture-sync/capture-and-sync-data/#verify-sync-on-your-phone)  |
| Receive alerts                          | Push notifications                         | [Receive alerts on your phone](/monitor/alert/#receive-alerts-on-your-phone)                      |
| Read logs and restart a machine         | **Logs** and **...** > **Restart machine** | [Investigate a problem on your phone](/monitor/troubleshoot/#investigate-a-problem-on-your-phone) |
| Ask the AI assistant about your fleet   | **Ask AI**                                 | [Use Ask AI on your phone](/hardware/ai-assistant/#use-ask-ai-on-your-phone)                      |
| Upload, tag, and organize images        | **Data** > **Images**                      | [Images on mobile](/data/mobile-images/)                                                          |
| Set up a new device over Bluetooth      | **Locations** > new or unset machine       | [End-user device setup](/fleet/end-user-setup/#set-up-with-the-viam-mobile-app)                   |
| Invite or remove organization members   | Organization name > **Manage access**      | [Manage access on your phone](/organization/access/#manage-access-on-your-phone)                  |
| Open an app hosted by your organization | Organization name > **Apps**               | Opens in your phone's browser. To build your own, see [Build apps](/build-apps/overview/).        |
| Rename or delete a machine              | **...** > **Rename** or **Delete machine** | [Rename or delete a machine](#rename-or-delete-a-machine)                                         |

## Can't sign in or find a machine in the mobile app

| What you see                                      | What to do                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A "Login method denied" message                   | Tap **Back to Login** and use a sign-in method [allowed by the organization](/organization/overview/#restrict-sign-in-methods).                                                                                                                                                                 |
| Forgot your password                              | Tap **Forgot password?**, enter your email, and tap **Send reset link**.                                                                                                                                                                                                                        |
| Your organization is missing                      | Different sign-in methods can create separate accounts with the same email. Tap your initials > **Log out**, then sign in with the method you used to accept the invitation. If it's still missing, ask an owner to check your [invitation](/organization/access/#manage-access-on-your-phone). |
| The organization opens but the machine is missing | Ask an owner to check your [access to that location or machine](/organization/rbac/#machines).                                                                                                                                                                                                  |

## Rename or delete a machine

You need the [Owner role](/organization/rbac/#machines) on the machine, its location, or its organization.
Check the machine and part IDs in **Details** before you continue.

- **Rename**: tap **...** > **Rename**, enter the new name, and tap **Save**.
  Everyone sees the new name. The machine keeps its ID.
- **Delete**: first check each part's [data deletion setting](/data/reference/#platform-managed-service-settings).
  Deleting a machine removes all its parts, configurations, and configuration history.
  By default, captured cloud data stays in Viam. If a part has `delete_data_on_part_deletion` set to `true`, deleting the machine also deletes that part's captured cloud data.
  To proceed, tap **...** > **Delete machine**, check the name, and tap **Delete**. You can't undo this action.
