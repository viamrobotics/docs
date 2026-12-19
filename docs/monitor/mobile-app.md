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

The Viam mobile app lets operators and machine owners check on, operate, and troubleshoot machines from a phone.
It uses the same account, organizations, and permissions as the [web app](https://app.viam.com).

The mobile app doesn't edit machine configuration.
To add or change components, services, or modules, use **CONFIGURE** in the web app.

## Get started

Before you start, you need a Viam account with access to an organization.

- If you just received a device with Viam preinstalled, follow [End-user device setup](/fleet/end-user-setup/) instead.
- If you're starting with bare hardware, [set up your first machine](/set-up-a-machine/first-machine/) first.

### Install the app

{{% snippet "mobile-app-install.md" %}}

The app asks for these permissions when a feature needs them.
You can change them later in your phone's settings.

| Permission                  | Used to                                                                                                          |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Notifications               | Receive [machine alerts](/monitor/alert/#receive-alerts-on-your-phone)                                           |
| Bluetooth or nearby devices | [Set up a new device](/fleet/end-user-setup/#set-up-with-the-viam-mobile-app) over Bluetooth                     |
| Camera                      | Take photos to upload, and track your phone's movement for [phone teleoperation](/teleop/phone/)                 |
| Photos                      | [Upload images](/data/capture-sync/upload-other-data/#upload-images-with-the-mobile-app) from your photo library |

### Sign in and find your machine

1. Sign in with the [same method you use on the web](/organization/overview/#create-an-account-and-log-in): email and password, Google, GitHub, or, on iOS, Apple.
1. Tap the organization name at the top of the screen.
   If you belong to more than one organization, choose one under **Other organizations**.
1. Tap **Locations**, select the location, then tap the machine name.
   A green dot next to the name means the machine is online.
1. To get back to this machine quickly, tap **...** > **Add to favorites**.
   Favorites appear on the **Favorites** tab and [sync with the web app](/monitor/monitor/#use-the-mobile-app) in version 1.31.0 and later.

If you can't sign in or don't see your machine, see [Can't sign in or find a machine](#cant-sign-in-or-find-a-machine).

## Find your way around a machine

<figure style="max-width: 23rem;">
  <div style="position: relative; aspect-ratio: 391 / 664; overflow: hidden;">
    <img src="/monitor/mobile-machine.png" alt="The Control tab on an example machine with a green status dot and a camera card marked Ready." width="1206" height="2622" style="display: block; width: 100%; height: auto; max-height: none;">
    <svg viewBox="0 0 391 664" aria-hidden="true" style="position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none;">
      <g fill="#0055ba" stroke="white" stroke-width="1.5">
        <circle cx="41" cy="107" r="10"/>
        <circle cx="114" cy="107" r="10"/>
        <circle cx="177" cy="107" r="10"/>
      </g>
      <g fill="white" text-anchor="middle" font-size="13" font-weight="bold">
        <text x="41" y="112">1</text>
        <text x="114" y="112">2</text>
        <text x="177" y="112">3</text>
      </g>
    </svg>
  </div>
  <figcaption style="margin-top: 0.75rem;">
    <strong>1. Details</strong> identifies the machine and its main part.
    <strong>2. Control</strong> shows live readings and controls for each resource.
    <strong>3. Logs</strong> shows events and errors.
  </figcaption>
</figure>

The **...** menu at the top of a machine holds machine-level actions such as favorites, **View machine config** (read-only JSON), restart, rename, and delete.

## What you can do

| Task                                    | Where in the app                           | Guide                                                                                             |
| --------------------------------------- | ------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| Check machine status                    | Machine name and **Details**               | [Monitor machine status](/monitor/monitor/#use-the-mobile-app)                                    |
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

## Can't sign in or find a machine

| What you see                                      | What to do                                                                                                                                                                                                                                                                                      |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Login method denied**                           | Tap **Back to Login** and use a sign-in method [allowed by the organization](/organization/overview/#restrict-sign-in-methods).                                                                                                                                                                 |
| Forgot your password                              | Tap **Forgot password?**, enter your email, and tap **Send reset link**.                                                                                                                                                                                                                        |
| Your organization is missing                      | Different sign-in methods can create separate accounts with the same email. Tap your initials > **Log out**, then sign in with the method you used to accept the invitation. If it's still missing, ask an owner to check your [invitation](/organization/access/#manage-access-on-your-phone). |
| The organization opens but the machine is missing | Ask an owner to check your [access to that location or machine](/organization/rbac/#machines).                                                                                                                                                                                                  |
| The machine shows as offline                      | [Check its connection](/monitor/troubleshoot/#machine-shows-as-offline).                                                                                                                                                                                                                        |

## Rename or delete a machine

You need the [Owner role](/organization/rbac/#machines) on the machine, its location, or its organization.
Check the machine and part IDs in **Details** before you continue.

- **Rename**: tap **...** > **Rename**, enter the new name, and tap **Save**.
  Everyone sees the new name. The machine keeps its ID.
- **Delete**: first check each part's [data deletion setting](/data/reference/#platform-managed-service-settings).
  Deleting a machine removes all its parts, configurations, and configuration history.
  By default, captured cloud data stays in Viam. If a part has `delete_data_on_part_deletion` set to `true`, deleting the machine also deletes that part's captured cloud data.
  To proceed, tap **...** > **Delete machine**, check the name, and tap **Delete**. You can't undo this action.
