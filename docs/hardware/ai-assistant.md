---
linkTitle: "AI assistant"
title: "Configure a machine with the AI assistant"
weight: 11
layout: "docs"
type: "docs"
description: "Configure components, services, and modules by describing the change to the AI assistant, which saves each configuration edit as it makes it."
capabilities: ["machine-config"]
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

The **AI assistant** turns a plain-language request into a configuration
change and saves it.

- **Where it lives.** The assistant is available on any tab of your machine's
  page and on the [fragment](/hardware/fragments/) configuration page. Open it
  from the **AI assistant** button (sparkle icon) at the bottom right. The
  assistant opens in a panel on the right side of the page.
- **What it can change.** From your request, the assistant adds, updates, or
  deletes components, services, modules, remotes, and triggers, and saves each
  change as it makes it.
- **What it can write.** The assistant can create an
  [inline module](/build-modules/write-an-inline-module/) in Python (the
  default) or Go. The module can implement any component or service API that
  the inline module editor offers, such as a sensor, an arm, or a vision
  service. If you don't name an API, the assistant creates a Generic service.
  The panel confirms each one with a step such as
  `Created inline module rdk:component:sensor (python)`. The assistant can also
  read and edit the code of an inline module in the saved configuration. It
  works on the module's saved code, not on unsaved changes in an open code
  editor. Like configuration edits, a new module and each code change are saved
  as the assistant makes them. A Go module then starts a cloud build. On a
  machine, a Python module is deployed to the machine, which restarts the module
  with the new code when it next fetches its configuration (Windows machines are
  skipped). On a fragment, a saved Python module is not deployed: the fragment's
  machines run the module's published versions.
- **What it can run.** On a machine page (not a fragment), the assistant can
  propose and, after you approve, run shell commands for diagnostics such as checking network
  connectivity, listing USB devices, or reading system information. Each
  command requires your explicit approval before it runs. See
  [Run shell commands for diagnostics](#run-shell-commands-for-diagnostics).
- **What it reads.** The assistant reads your current configuration (including
  unsaved edits and resolved fragments), your machine's status, its logs,
  validation errors, Viam documentation, the module registry, and your
  machine's metadata (operating system, location, and organization), and uses
  them when it makes a change. For example, when you ask it to fix a
  problem, it reads the error the machine reported and makes a change that
  addresses it.

The assistant saves its configuration edits without asking first, so check
what it changed after each request (see
[Check what the assistant saved](#check-what-the-assistant-saved)).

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

After you send a request, the assistant saves the change and tells you in the
panel what it saved. The Builder then shows the saved configuration.

## Check what the assistant saved

The assistant's configuration edits are saved as it makes them, with no
**Save** step. `viam-server` applies a saved change the next time it fetches its
configuration. You do not need to restart anything.

1. Read the assistant's reply, which says what it saved.
2. Review the new or changed resource in the Builder. Confirm the model, name,
   and attributes match what you asked for.
3. To change the result, edit the resource by hand, or ask the assistant for
   another change.
4. To undo a change, ask the assistant to reverse it, or restore an earlier
   version from the configuration
   [history](/monitor/troubleshoot/#revert-to-an-earlier-configuration).

If you have unsaved edits of your own in the Builder when the assistant saves,
the page combines the two:

- If your edits and the assistant's change don't conflict, the page adds the
  saved change to your unsaved edits, and the panel says
  `Added the saved change to your unsaved edits`. Your edits stay unsaved until
  you click **Save**.
- If they conflict, the page leaves your unsaved edits as they are, the Builder
  shows **Config out of date**, and the panel tells you to review your edits
  from the out-of-date banner. The assistant can't change your unsaved edits.
  Choose what to keep as described in
  [Editing configuration](/hardware/machine-configuration/#editing-configuration).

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
to enable it, saves the configuration, and checks that the machine has applied
it before it proposes a command.

## Use the assistant on a fragment

The AI assistant is also available when you edit a
[fragment](/hardware/fragments/), a configuration you define once and apply to
every machine that uses it.

1. Open the fragment on the **CONFIGURE** tab.
2. Open the **AI assistant** and describe the change you want, the same way you
   would for a machine. The assistant saves the edit to the fragment.

A change saved to a fragment applies to every machine that uses the fragment
without pinning a version, on its next config sync, so you can make a shared
change once and let it propagate across the machines that share the fragment.
Before the assistant edits a fragment that machines use, it tells you so.

## When to use the assistant instead of editing the configuration directly

Reach for the **AI assistant** when:

- You know what you want but not the exact model name or JSON structure. For
  example, "add a webcam" rather than searching for the `webcam` model yourself.
- You want to add more than one related resource in a single request.
- You want to fix an error the machine reported. The assistant reads the
  validation error or log and makes a change that addresses it.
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

You can start with a request and then refine the saved result by hand. The two
approaches edit the same configuration.

## What's next

{{< cards >}}
{{% card link="/hardware/machine-configuration/" %}}
{{% card link="/hardware/configure-hardware/" %}}
{{% card link="/hardware/fragments/" %}}
{{< /cards >}}
