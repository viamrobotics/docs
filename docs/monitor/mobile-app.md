---
linkTitle: "Viam mobile app"
title: "Use the Viam mobile app on iOS and Android"
weight: 11
layout: "docs"
type: "docs"
description: "Install Viam Robotics on iOS or Android, find a machine in your organization, and check a live camera feed or sensor reading."
capabilities: ["mobile-app"]
diataxis: how-to
---

Use the Viam mobile app to check on a machine while you're away from a computer.
To follow this guide, you need access to a machine with a configured camera or sensor.

If you just received a device with Viam preinstalled, follow [End-user device setup](/fleet/end-user-setup/).
If you're starting with bare hardware, [set up your first machine](/set-up-a-machine/first-machine/).

## Install the app

{{% snippet "mobile-app-install.md" %}}

You can check readings without augmented reality (AR) tracking.
[Teleoperating an arm with your phone](/teleop/phone/#prerequisites) has additional hardware requirements.

Allow notifications when you sign in if you want [machine alerts](/monitor/alert/#receive-alerts-on-your-phone).
Allow Bluetooth or nearby device access for Bluetooth setup, camera access to take a photo or track your phone's movement, and photo access to upload images from your library.
You can change these permissions in your phone's settings.

## Sign in and find your machine

1. Use the [same sign-in method you use on the web](/organization/overview/#create-an-account-and-log-in).
   On iOS and Android, enter your email and password and tap **Log In**, or sign in with Google or GitHub.
   On iOS, you can also sign in with Apple.
   If you forgot your Viam password, tap **Forgot password?**, enter your email, and tap **Send reset link**.
1. Tap the organization name at the top of the screen.
   If you belong to multiple organizations, choose the one that contains your machine under **Other organizations**.
1. Tap **Locations**, select the location, then tap the machine name.

### My organization is missing

Different sign-in methods can create separate accounts with the same email address.
Tap your initials, tap **Log out**, and sign in with the method you used to accept the invitation.
If the organization is still missing, ask an owner to check your [invitation and access](/organization/access/#manage-access-on-your-phone).

### I can sign in but access is denied

If you see **Login method denied**, tap **Back to Login** and use a method [allowed by the organization](/organization/overview/#restrict-sign-in-methods).
If you can open the organization but can't see the machine, ask an owner to check your access to that location or machine.
If you can see the machine and it shows as offline, [check its connection](/monitor/troubleshoot/#machine-shows-as-offline).

## Check a live reading

1. Check the organization and machine name at the top of the screen.
   A green dot next to the machine name means it's online.
   In **Details**, compare **Machine ID** and **Part ID** with the IDs you expect. The app shows the main part.
1. Open **Control** and expand the camera or sensor card.
   For a camera, look for movement in the live feed.
   For a sensor, check **GetReadings** and watch **Updated at** advance, or tap the refresh icon to request another reading.
1. Tap **...** and select **Add to favorites**.
   Next time, open **Favorites** to go straight to the machine.
   [Favorites sync with the web app](/monitor/monitor/#use-the-mobile-app) in version 1.31.0 and later.

In version 1.30.0 and later, **Latest Capture** shows the last reading or image synced to the cloud.
Check its timestamp before using it to diagnose a problem. A camera's last synced image can still show a clear view after the lens is covered.
See [Verify sync on your phone](/data/capture-sync/capture-and-sync-data/#verify-sync-on-your-phone).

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
    <strong>1. Details</strong> identifies the machine and main part.
    <strong>2. Control</strong> shows live readings and controls.
    <strong>3. Logs</strong> shows events and errors.
  </figcaption>
</figure>

## Choose your next task

- [Find a missing control card or change the layout](/monitor/default-interface/#viam-mobile-app), or [teleoperate an arm](/teleop/phone/).
- [Receive alerts](/monitor/alert/#receive-alerts-on-your-phone), [inspect logs and restart a machine](/monitor/troubleshoot/#investigate-a-problem-on-your-phone), or [ask the AI assistant](/hardware/ai-assistant/#use-ask-ai-on-your-phone).
- [Browse images and add them to a dataset](/data/mobile-images/).
- [Invite or remove organization members](/organization/access/#manage-access-on-your-phone).

To edit the configuration directly, open **CONFIGURE** in the [web app](https://app.viam.com).
On your phone, **...** > **View machine config** shows read-only JSON.

## Open an organization's app

Tap the organization name, tap **Apps**, then tap an app under its module.
The link opens outside the Viam mobile app, usually in your phone's browser.
To build your own client, see [Build apps](/build-apps/overview/).

## Rename or delete a machine

You need the [Owner role](/organization/rbac/#machines) on the machine, its location, or its organization.
Check the machine and part IDs in **Details** before you continue.

- To change the name everyone sees, tap **...** > **Rename**, enter the new name, and tap **Save**. The machine keeps its ID.
- To permanently remove the machine, first check each part's [data deletion setting](/data/reference/#platform-managed-service-settings).
  Deleting a machine removes all its parts, configurations, and configuration history.
  By default, captured cloud data stays in Viam. If a part has `delete_data_on_part_deletion` set to `true`, deleting the machine also deletes that part's captured cloud data.
  To proceed, tap **...** > **Delete machine**, check the name, and tap **Delete**. You can't undo this action.
