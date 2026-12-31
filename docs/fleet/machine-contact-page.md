---
linkTitle: "Machine contact page"
title: "Let people report a problem with a machine"
weight: 55
layout: "docs"
type: "docs"
description: "Print a QR code label for a machine that opens a public contact form, and choose what the form shows and who receives its messages."
capabilities: ["fleet-deployment"]
diataxis: how-to
---

Every machine has a public contact page.
Anyone who scans the machine's QR code with a phone camera reaches a short form, with no sign-in, and can tell the people responsible for the machine that something is wrong: it is stuck, blocking a doorway, or misbehaving.
What they write is emailed to your organization.

Use it for machines that work where your team isn't, such as a rover on a sidewalk, a robot in a warehouse, or a kiosk in a lobby.

The contact page is always on for every machine, and has no on or off switch.
Until an organization owner configures it, the page shows no organization, location, or machine names, and messages go to every organization owner.
The page never shows the machine's configuration, status, or data, or the addresses that receive its messages.

## Print a QR code label

1. On your machine's **CONFIGURE** tab, select the machine in the builder sidebar to open its settings card.
1. Find the **Public contact page** section.
   It shows the QR code label, the page's link, and what happens when someone scans it.

   You can also open the same QR code from the machine's page: click the **...** button in the upper-right corner and select **Print QR code**.

1. To leave the machine name off the label, clear **Print the machine name on the label**.
   The name is printed by default, so you can tell printed labels apart.
1. Click **Print label**, **Download PDF**, or **Download SVG**.
   The PDF is sized for a label.
1. Stick the label on the machine.

The label reads **Scan to contact the owner of this machine**, followed by the machine name, if you kept it, and the page's link.
The link has the form `https://app.viam.com/m/<public-id>`, where the public ID is a random ID for that machine, not its machine ID.
To share the link without a label, click the copy icon next to it.

## Choose what the page shows and who receives messages

You must be an organization owner to change these settings.
Other members see a note that an owner chooses them.

1. On Viam, click on the organization dropdown in the top navigation bar.
1. Click on **Settings**.
1. Open the **Machine Contact Page** tab.

   From a machine's **Public contact page** section, the link **Choose what the page shows and who gets the emails** opens the same tab.

1. Configure the page:

   | Setting                                     | Description                                                                                                                                                                                |
   | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
   | **Show on the page**                        | Select **Organization name**, **Location name**, or **Machine name** to show them on the page. All three are off by default, because anyone who walks past the machine can read its label. |
   | **Support email**                           | The address that receives messages from every machine in the organization. Leave it empty to email every organization owner.                                                               |
   | **Also show this email on the page**        | Shows the support email on the page, so people can also write to it directly. Available only when **Support email** is set.                                                                |
   | **Message shown above the form (optional)** | Text shown above the form, up to 1000 characters. For example: "For urgent issues, call the front desk."                                                                                   |

1. Click **Save**.
1. Click **Send test email** to check that the saved address receives messages.
   The test goes to the support email, or to every organization owner if none is set.
   You can send 20 test emails an hour for each organization.

These settings apply to every machine in the organization.

## What someone sees when they scan the code

The page asks for:

- **Your name (optional)**, up to 100 characters
- **Your email**
- **What's wrong?**, up to 2000 characters

When they click **Send message**, Viam emails the message as plain text, with the subject `Someone reported an issue with your machine "<machine name>"`.
The email's Reply-To is the sender's address, so you can reply to them directly.
The sender doesn't see who received the message.

A sender who isn't signed in to Viam may have to solve a captcha first.
To limit abuse, each sender's IP address can send 5 messages an hour, and each machine can receive 20 messages an hour.
If a machine has been deleted, or the link is wrong, the page says **This page isn't available**.
