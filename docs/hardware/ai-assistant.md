---
linkTitle: "AI assistant"
title: "Configure a machine with the AI assistant"
weight: 11
layout: "docs"
type: "docs"
description: "Configure components, services, and modules by describing the change to the AI assistant, then review and save each staged edit."
capabilities: ["machine-config"]
diataxis: how-to
date: "2026-07-15"
---

On any tab of your machine's page in the Viam app, you can describe a
configuration change in plain language and have the **AI assistant** propose it
for you, instead of adding each resource through the form fields or writing the
JSON by hand. You type a request such as "Add a fake sensor named test-sensor",
and the assistant replies in a panel and stages the change for you to review.
The change takes effect on your machine only when you click **Save**.

This page shows how to configure resources with the AI assistant, review each
staged edit, use the assistant on a fragment, and decide when to reach for it.

## What the AI assistant does

The **AI assistant** turns a plain-language request into a proposed
configuration change that you review before it takes effect.

- **Where it lives.** The assistant is available on any tab of your machine's
  page and on the [fragment](/hardware/fragments/) configuration page. Open it
  from the **AI assistant** button (sparkle icon) at the bottom right. The
  assistant opens in a panel on the right side of the page.
- **What it can change.** From your request, the assistant adds, updates, or
  deletes components, services, modules, remotes, and triggers.
- **What it can write.** The assistant can create an
  [inline module](/build-modules/write-an-inline-module/) in Python (the
  default) or Go. The module can implement any component or service API that
  the inline module editor offers, such as a sensor, an arm, or a vision
  service. If you don't name an API, the assistant creates a Generic service.
  The panel confirms each one with a step such as
  `Created inline module rdk:component:sensor (python)`. The assistant can also
  read and edit the code of an existing inline module, including changes not
  yet saved in the editor. A new module is staged like any other edit and is
  deployed when you save.
- **What it can run.** On a machine page (not a fragment), the assistant can
  propose shell commands for diagnostics such as checking network
  connectivity, listing USB devices, or reading system information. Each
  command requires your explicit approval before it runs. See
  [Run shell commands for diagnostics](#run-shell-commands-for-diagnostics).
- **What it can simulate.** On a machine page, the assistant can set up a
  simulation in your configuration as it sets up any other resource. For
  example, ask it to add a
  [MuJoCo simulation](/simulate/set-up-a-simulation/) to a machine
  running on your own computer, and it proposes the world, arm, gripper, and
  camera for you to review and save. Saving is what starts a MuJoCo
  simulation: `viam-server` on your computer starts the MuJoCo module and runs
  the scene, so there's no separate start step. For a cloud
  [Isaac Sim simulation](/simulate/set-up-a-simulation/), it can also
  check whether a machine part has one running, and start or stop one when you
  ask. Before it starts one, the panel shows an **Approve** button that notes
  the simulation is billed per minute; nothing starts until you approve. A
  cloud simulation runs from the part's saved configuration, so save staged
  edits first.
- **What it reads.** The assistant reads your current configuration (including
  unsaved edits and resolved fragments), your machine's status, its logs,
  validation errors, Viam documentation, the module registry, and your
  machine's metadata (operating system, location, and organization), and uses
  them when it generates a proposal. For example, when you ask it to fix a
  problem, it reads the error the machine reported and proposes a change that
  addresses it.

The assistant stages every proposal for your review, and you save it or discard
it (see [Review each staged edit](#review-each-staged-edit-then-save-or-discard)).

The panel also has these controls:

- **New conversation** starts a fresh conversation.
- **Conversation history** reopens a past conversation. Conversations are saved,
  so you can return to earlier requests.
- **Collapse** hides the panel.
- **AI assistant feedback** opens a form where you can report how a response
  worked for you.

## Configure a resource by describing it

Use the assistant to add or change a resource when you can describe what you
want in plain terms.

1. Open your machine's page in the [Viam app](https://app.viam.com).
2. Click the **AI assistant** button (sparkle icon) at the bottom right. The
   panel opens on the right.
3. In the input field (placeholder **Describe a task or ask a question…**),
   type the change you want, then click **Send**. For example: "Add a fake
   sensor component named test-sensor."

When the panel is empty, it shows suggested starter requests you can select
instead of typing your own.

You can also ask a question rather than request a change. For example, ask the
assistant to explain what a component does before you add it.

After you send a request, the assistant replies in the panel and stages the
change: the new or updated resource appears in the Builder marked as modified,
ready for you to review.

## Review each staged edit, then save or discard

A staged edit is a change the assistant has prepared for your review. You decide
whether it takes effect.

When the assistant stages a change, the config toolbar shows **Unsaved changes**
with **Save** and **Discard** controls:

1. Review the modified resource in the Builder. Confirm the model, name, and
   attributes match what you asked for.
2. To apply the change, click **Save** (or press **Cmd + S** / **Ctrl + S**).
   `viam-server` reloads the configuration and initializes the change. You do
   not need to restart anything.
3. To reject the change, click **Discard**. The staged edit reverts and your
   saved configuration is unchanged.

Because every proposal waits for you to save or discard it, you review each
change before it reaches your machine. You can also edit a staged resource by
hand in the Builder or in JSON before you save.

## Run shell commands for diagnostics

When you ask the assistant to troubleshoot a problem on a machine, it may
propose running a shell command on the machine to gather information. For
example, "Why can't my camera connect?" might prompt the assistant to run
`lsusb` to list USB devices, or "Why is my machine offline?" might prompt it to
check network interfaces.

Shell commands require your explicit approval every time:

1. The assistant displays the exact command in an approval box with an
   **Approve** and **Deny** button.
1. Review the command. Click **Approve** to run it on the machine, or
   **Deny** to skip it.
1. If you approve, the assistant shows the command output and uses it to
   continue troubleshooting or suggest a configuration change.

The assistant detects your machine's operating system and uses the appropriate
commands (Linux, macOS, or Windows PowerShell). Shell commands are available
only on machine pages, not on fragment pages.

If the machine does not have the shell service configured, the assistant adds
the
[`ViamShellDanger` fragment](https://app.viam.com/fragment/b511adfa-80ab-4a70-9bd5-fbb14696b17e/json)
to enable it and asks you to save the configuration before continuing.

## Use the assistant on a fragment

The AI assistant is also available when you edit a
[fragment](/hardware/fragments/), a configuration you define once and apply to
every machine that uses it.

1. Open the fragment on the **CONFIGURE** tab.
2. Open the **AI assistant** and describe the change you want, the same way you
   would for a machine. The assistant stages the edit for you to review.

Changes you save to a fragment apply to every machine that uses the fragment on
its next config sync, so you can make a shared change once and let it propagate
across the machines that share the fragment.

## When to use the assistant instead of editing the configuration directly

Reach for the **AI assistant** when:

- You know what you want but not the exact model name or JSON structure. For
  example, "add a webcam" rather than searching for the `webcam` model yourself.
- You want to add more than one related resource in a single request.
- You want to fix an error the machine reported. The assistant reads the
  validation error or log and proposes a change that addresses it.
- You want to troubleshoot a connectivity or hardware issue. The assistant
  can run diagnostic commands on the machine to check network settings, USB
  devices, or system information.
- You want to learn what a resource does before you add it.

Edit the configuration directly, through the form fields or in **JSON** mode,
when:

- You know the exact model and attributes you want to set.
- You are making a precise change to one attribute value.
- You are copying a configuration between machines or making bulk edits, which
  are faster in [JSON mode](/hardware/machine-configuration/#editing-configuration).

Because the assistant stages every change for review, you can start with a
request and then refine the result by hand before you save. The two approaches
edit the same configuration.

## What's next

{{< cards >}}
{{% card link="/hardware/machine-configuration/" %}}
{{% card link="/hardware/configure-hardware/" %}}
{{% card link="/hardware/fragments/" %}}
{{< /cards >}}
