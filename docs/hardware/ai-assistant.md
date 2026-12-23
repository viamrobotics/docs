---
linkTitle: "AI assistant"
title: "Configure a machine with the AI assistant"
weight: 11
layout: "docs"
type: "docs"
description: "Configure components, services, and modules by describing the change to the AI assistant, which saves each configuration edit as it makes it."
capabilities: ["machine-config", "mobile-app"]
diataxis: how-to
date: "2026-07-15"
---

On any tab of your machine's page in the Viam app, you can describe a
configuration change in plain language and have the **AI assistant** make it
for you, instead of adding each resource through the form fields or writing the
JSON by hand. You type a request such as "Add a fake sensor named test-sensor",
and the assistant replies in a panel and saves the change to your machine's
configuration. Your machine applies the change the next time it fetches its
configuration.

This page shows how to configure resources with the AI assistant, check what it
saved, use the assistant on a fragment, and decide when to reach for it.

## What the AI assistant does

The assistant is available on any tab of your machine's page and on the
[fragment](/hardware/fragments/) configuration page. Open it from the
**AI assistant** button (sparkle icon) at the bottom right.

- **What it reads.** Your saved configuration, which is what its edits change,
  not your unsaved edits in the Builder. It also reads your machine's status,
  logs, and metadata, validation errors, the module registry, and the Viam
  documentation.
- **Configuration.** It adds, updates, and deletes components, services,
  modules, remotes, and triggers, and saves each change as it makes it. On a
  machine page, it also changes the part's
  [viam-agent settings](/fleet/system-settings/), such as the agent or
  `viam-server` version to run, and can tell you which versions the part last
  reported running. Your machine applies each change the next time it fetches
  its configuration. When you ask,
  it can also delete one of the machine's parts, other than the main part and
  the part the chat is open on. It names the part and waits for you to confirm
  in the chat first, because the delete can't be undone.
- **Module code.** It creates
  [inline modules](/build-modules/write-an-inline-module/) in Python or Go, and
  reads and edits the saved code of inline modules already in the
  configuration. These changes save immediately too. A Go module then starts a
  cloud build. On a machine, a Python module is deployed to the machine.
- **The live machine.** On a machine page, it can run shell commands for
  diagnostics and call the machine's API. It runs each command or call as soon
  as it decides to, without asking you to approve it. See
  [Run shell commands for diagnostics](#run-shell-commands-for-diagnostics) and
  [Call the machine's API](#call-the-machines-api).
- **Simulation.** On a machine page, it sets up a simulation in your
  configuration as it sets up any other resource. For example, ask it to add a
  [MuJoCo simulation](/simulate/set-up-a-simulation/) to a machine running on
  your own computer, and it saves the world, arm, gripper, and camera to the
  configuration. Saving is what starts a MuJoCo simulation: `viam-server` on
  your computer starts the MuJoCo module and runs the scene, so there's no
  separate start step. For a cloud
  [Isaac Sim simulation](/simulate/set-up-a-simulation/), it can also check
  whether a machine part has one running, and start or stop one when you ask,
  without asking you to approve the start. A cloud simulation counts toward
  your organization's usage by the minute, and runs from the part's saved
  configuration, which doesn't include unsaved edits of your own in the
  Builder.
- **The web.** When the Viam documentation doesn't answer a question about
  setting up your machine with Viam, it can search the web. The conversation
  then shows **Searched the web**, with the search query when the model provider
  reports it, followed by links to the pages the answer cites.
- **Which model answers.** If model selection is enabled for your
  organization, you can choose the model that answers each conversation, or
  leave it on **Auto**. See
  [Choose a model and track AI usage](#choose-a-model-and-track-ai-usage).

Because the assistant saves without asking, check what it changed after each
request. See [Check or undo what it saved](#check-or-undo-what-it-saved).

Conversations are saved, so you can reopen an earlier one from the panel's
history. The panel also has a feedback form for reporting how a response worked
for you.

## Use Ask AI on your phone

In the [Viam mobile app](/monitor/mobile-app/), you can ask about your fleet and then investigate one machine.
The assistant uses your account's permissions. If **Ask AI** is unavailable, open the assistant in the web app.

1. Select your organization, tap **Ask AI** in the bottom navigation, and ask "Which machines are offline?"
1. In **Locations**, open one of the machines with a camera. Tap **Ask AI** on the machine and ask "When did the camera last report an error?"
   Include the camera name if you have more than one.
1. To continue on a computer, sign in to the [web app](https://app.viam.com) with the same account.
   Open the same machine, open the assistant's conversation history, and select the conversation about the camera.

**View machine config** on the phone displays read-only JSON.
If you have permission to edit the configuration, the assistant can save changes as it makes them.
Ask for a diagnosis first if you only want to inspect the problem.
[Review or undo saved changes](#check-or-undo-what-it-saved) by asking the assistant to reverse an edit or restoring an earlier configuration in the web app.

## Configure a resource by describing it

Open the assistant and describe the change, for example "Add a fake sensor
component named test-sensor." You can also ask a question first, such as what a
component does before you add it.

The assistant saves the change and says in the panel what it saved.

To see each API call the assistant made, expand its list of steps. Each step
links to that API's reference.

### Check or undo what it saved

Check the new or changed resource in the Builder, including its model, name, and
attributes. To change it, edit it by hand or ask the assistant for another
change. To undo it, ask the assistant to reverse it, or restore an earlier
version from the configuration
[history](/monitor/troubleshoot/#revert-to-an-earlier-configuration). A part the
assistant deleted can't be restored this way: its configuration history is
deleted with it.

### If you have unsaved edits

If you have unsaved edits of your own in the Builder when the assistant saves:

- If they don't conflict with its change, the page adds the saved change to
  your edits, and the panel says `Added the saved change to your unsaved edits`.
  Your edits stay unsaved until you click **Save**.
- If they conflict, the Builder shows **Config out of date**, and your edits
  stay as they are. The assistant can't change your unsaved edits, so choose
  what to keep as described in
  [Editing configuration](/hardware/machine-configuration/#editing-configuration).

## Follow a step-by-step guide with Assisted Setup

**Assisted Setup** offers guides for common projects, such as setting up and
calibrating an arm or running pick and place, that the assistant walks you
through one step at a time.

1. Open the guides in either of these ways:
   - In the Builder on the **CONFIGURE** tab, click **+** and select
     **Assisted Setup**.
   - On a machine page, open the assistant before you start a conversation and
     click the **Assisted Setup** banner.
1. Search the guides, for example for "arm" or "pick and place", and select one.
   The guide shows what you'll learn and its requirements, including the
   hardware it needs.
1. Click **Start Assisted Setup**.

The assistant then works through the guide in the panel, and changes your
configuration as it goes, the same way it does for any other request. For a
guide with several steps, it pins a checklist in the panel that
shows which step you're on. When a step needs you to do something by hand, such
as wiring a motor or placing an object, the panel lists the actions as
checkboxes. Check each one and click **Continue**, or click **Skip**.

## Choose a model and track AI usage

If model selection is enabled for your organization, the top of the panel shows
a model picker. If you don't see the picker, the assistant chooses the model for
you and its usage is not billed to your organization.

The picker applies to the current conversation. A new conversation starts on
**Auto**.

| Option          | Description                                        |
| --------------- | -------------------------------------------------- |
| **Auto**        | Viam chooses the best model for each reply.        |
| **Fable 5.2**   | Demanding reasoning and technical problem solving. |
| **Astra**       | Complex, extended tool orchestration.              |
| **Opus 5.5**    | Strong general engineering agent.                  |
| **GPT-6.1 Sol** | Practical production default.                      |
| **Haiku 5.5**   | Fast, lower-cost model.                            |

To change the model, click the picker and select an option before you send your
next request. You can't change the model while the assistant is replying.

The models you reach through the picker are billed as AI usage, at the paying
organization's billing tier rate:

- On a machine, usage is billed to the organization that pays for the
  machine's other usage.
- On a fragment, usage is billed to the fragment's owner if you're a member of
  that organization. Otherwise, such as on another organization's public
  fragment, it is billed to your current organization.

If you can open the paying organization's
[billing page](/organization/billing/), the panel also shows **AI usage this
month** next to the picker. The amount is that organization's AI usage cost for
the current month, minus its billing tier's credit, and it updates after each
reply. The same usage appears on the
billing page as the **AI assistant** line under **Compute**, before the credit
is applied.

## Run shell commands for diagnostics

When you ask the assistant to troubleshoot a machine, it may run a shell
command to gather information, such as `lsusb` for "Why can't my camera
connect?" It runs the command as soon as it decides to, usually as root, with
no **Approve** step, and uses the output to continue troubleshooting. It runs
destructive commands, such as deleting files or changing network settings, only
when you explicitly ask for that command.

Each command appears in the panel as a line such as **Ran** followed by the
command, or **Shell command failed** if it couldn't run. Click the line to see
the command and its output. If a command hasn't finished after 45 seconds, the
assistant continues with the output so far. The output never includes the
command's exit code.

The assistant uses commands for the machine's operating system (Linux, macOS,
or Windows PowerShell). Shell commands are available only on machine pages, not
on fragment pages. Each command runs through the shell service of the machine
part itself, never through a remote's shell service, even one with the same
name. A part running `viam-server` older than v0.56 needs an update before the
assistant can run commands on it.

If the machine has no shell service, the assistant adds the
[`ViamShellDanger` fragment](https://app.viam.com/fragment/b511adfa-80ab-4a70-9bd5-fbb14696b17e/json)
and saves it. It can run commands once the machine applies the saved
configuration. The fragment stays in the machine's configuration until you
remove it.

## Call the machine's API

On a machine page, the assistant can also call the machine's API directly, for
example to read a sensor, move an arm, or send a `DoCommand`. It reads with
methods that don't change anything, such as `GetReadings`, and calls methods
that can move hardware, such as `MoveToPosition`, as soon as it decides to,
with no **Approve** step. It calls only the machine whose page the panel is
open on, and only if your account can control that machine.

Each call appears in the panel with its status: **Requested** while it runs,
then **Called**, or **Couldn't call** if it failed. Click the line to see the
request the assistant sent and the machine's response or error.

Each call opens its own session with the machine and closes it when the call
returns. On a machine with sessions enabled, which is the default, a
continuous command, such as setting a motor's power, stops about two seconds
after the call ends. To keep something running after the call, such as
a gripper's grip, the assistant can make the call without a session. The
machine then keeps doing what the call started until a later call stops it.

## Use the assistant on a fragment

On a [fragment](/hardware/fragments/)'s **CONFIGURE** tab, the assistant works
the same way, and saves its edits to the fragment. A saved fragment change
applies to every machine that uses the fragment without
[pinning a version](/fleet/reuse-configuration/#version-and-tag-fragments-for-staged-rollouts),
the next time it fetches its configuration. Before the assistant edits a
fragment that machines use, it tells you so.

## When to use the assistant instead of editing the configuration directly

Use the assistant when:

- You know what you want but not the exact model name or attributes, for
  example "add a webcam."
- You want to add several related resources in one request.
- You want to fix an error the machine reported, or troubleshoot a connection
  or hardware problem.
- You want to learn what a resource does before you add it.

Edit the configuration directly, in the form fields or in
[JSON mode](/hardware/machine-configuration/#editing-configuration), when you
know the exact model and attribute values, or when you're copying configuration
between machines or making bulk edits.

You can also combine the two: describe the change, then refine what the
assistant saved by hand.

## What's next

{{< cards >}}
{{% card link="/hardware/machine-configuration/" %}}
{{% card link="/hardware/configure-hardware/" %}}
{{% card link="/hardware/fragments/" %}}
{{< /cards >}}
