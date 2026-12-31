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

Use it for [machines in your fleet](/fleet/overview/) that work where your team isn't, such as a rover on a sidewalk, a robot in a warehouse, or a kiosk in a lobby.

The contact page is always on for every machine, and has no on or off switch.
Until an organization owner configures it, the page shows no organization, location, or machine names, and messages go to every organization owner.
The page never shows the machine's configuration, status, or data, or the addresses that receive its messages.

## Print a QR code label

On your machine's **CONFIGURE** tab, open the machine's settings card and find the **Public contact page** section.
Print the QR code label from there, or download it as a PDF or SVG, and stick it on the machine.

The label links to `https://app.viam.com/m/<public-id>`, where the public ID is a random ID for that machine, not its machine ID.
The section also shows this link, if you want to share it without a label.

## Choose what the page shows and who receives messages

You must be an [organization owner](/organization/rbac/) to change these settings.
They apply to every machine in the organization.

Go to your organization settings and open the **Machine Contact Page** tab:

| Setting                              | Description                                                                                                                                                                                |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Show on the page**                 | Select **Organization name**, **Location name**, or **Machine name** to show them on the page. All three are off by default, because anyone who walks past the machine can read its label. |
| **Support email**                    | The address that receives messages from every machine in the organization. Leave it empty to email every organization owner.                                                               |
| **Also show this email on the page** | Shows the support email on the page, so people can also write to it directly. Available only when **Support email** is set.                                                                |
| **Message shown above the form**     | Optional text shown above the form, up to 1000 characters. For example: "For urgent issues, call the front desk."                                                                          |

After you save, send a test email to check that the address receives messages.
The test goes to the support email, or to every organization owner if none is set.
You can send 20 test emails an hour for each organization.

## What someone sees when they scan the code

The page asks for the sender's name (optional, up to 100 characters), their email address, and a description of the problem (up to 2000 characters).

Viam emails the message as plain text.
The email's Reply-To is the sender's address, so you can reply to them directly.
The sender doesn't see who received the message.

A sender who isn't signed in to Viam may have to solve a captcha first.
To limit abuse, each sender's IP address can send 5 messages an hour, and each machine can receive 20 messages an hour.
