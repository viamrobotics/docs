---
linkTitle: "Set up machines with the CLI"
title: "Set up machines with the CLI"
weight: 2
layout: "docs"
type: "docs"
description: "Create and connect machines from the command line."
capabilities: ["cli"]
diataxis: how-to
aliases:
  - /set-up-a-machine/as-code/
---

Create and connect a machine to the Viam platform from the command line, instead of clicking through the Viam app.
Once you're signed in to the Viam CLI, every step on this page runs without further input, so an AI agent or a script can follow it end to end.

You'll need:

- An organization and a location in the Viam app. New to Viam? Use [Set up your first machine](/set-up-a-machine/first-machine/) to create them, then come back.
- A Linux, macOS, or Windows compute device. For ESP32, use [Set up your first machine](/set-up-a-machine/first-machine/).

## 1. Install the CLI and sign in

{{< readfile "/static/include/how-to/install-cli.md" >}}

Check whether you're already signed in:

```sh {class="command-line" data-prompt="$"}
viam whoami
```

If this prints your email address, you're signed in; go to step 2.
If it warns that you're not logged in, sign in with your Viam account:

```sh {class="command-line" data-prompt="$"}
viam login
```

The CLI prints a URL and waits until you approve the sign-in in a browser.
It opens the browser for you when it can; on a computer without one, open the URL on any other device.
After that, the CLI refreshes its session on its own.

{{% alert title="For AI agents" color="note" %}}
`viam login` waits for a person to approve the sign-in, so don't run it yourself.
If `viam whoami` warns that you're not logged in, ask the user to run `viam login`, then continue.
{{% /alert %}}

To sign in from a script or CI/CD pipeline with an API key instead, see [Authenticate in scripts and CI/CD](/cli/overview/#authenticate-in-scripts-and-cicd).

## 2. Create the machine

```sh {class="command-line" data-prompt="$"}
viam machines create --name=my-first-machine --location=<location-id>
```

The CLI prints the new machine's ID:

```sh {class="command-line" data-prompt="$" data-output="1"}
created new machine with id abc12345-1234-abcd-5678-ef1234567890
```

To find your location ID:

```sh {class="command-line" data-prompt="$"}
viam locations list
```

## 3. Get the part ID

Every machine has at least one part, and each part is one computer running `viam-server`. The part ID identifies the device you're about to set up:

```sh {class="command-line" data-prompt="$"}
viam machines part list --machine=<machine-id>
```

## 4. Download the machine's credentials file

`viam-server` connects to Viam using the part's cloud credentials file, `viam.json`.
Download it with your CLI session:

```sh {class="command-line" data-prompt="$"}
curl -fsSL \
  -H "Authorization: Bearer $(viam login print-access-token)" \
  "https://app.viam.com/api/json1/config?id=<part-id>&client=true" \
  -o viam.json
chmod 600 viam.json
```

`viam.json` holds the part's secret and an API key with full access to the machine, so keep it private.
If the compute device isn't the computer you ran the CLI on, copy `viam.json` to the device, for example with `scp viam.json <user>@<device>:~/viam.json`.

`viam login print-access-token` only works when you signed in with `viam login`.
If you signed in with an API key, pass the key in headers instead:

```sh {class="command-line" data-prompt="$"}
curl -fsSL \
  -H "key_id:<key-id>" \
  -H "key:<key>" \
  "https://app.viam.com/api/json1/config?id=<part-id>&client=true" \
  -o viam.json
```

{{% alert title="Note" color="note" %}}
`viam machines part config` prints the part's component and service configuration, not the cloud credentials file (`viam.json`) that `viam-server -config` expects.
{{% /alert %}}

## 5. Install and start Viam on the device

Choose whether to run `viam-server` directly or install `viam-agent` as a system service:

- **Run `viam-server` directly**: recommended on macOS, in containers, on WSL, or whenever you don't want `sudo` or a root daemon.
- **Install `viam-agent`**: recommended on deployed 64-bit Linux devices; also supported on Apple Silicon Macs when you want cloud-managed version updates.

For native Windows, see [Install `viam-server` without the web UI](/reference/viam-server/#install-viam-server-without-the-web-ui).

{{< tabs >}}
{{% tab name="Run viam-server directly" %}}

1. Install `viam-server` on the compute device if it is not already installed.

   - **macOS (Apple Silicon or Intel)**:

     ```sh {class="command-line" data-prompt="$"}
     brew trust viamrobotics/brews && brew tap viamrobotics/brews && brew install viam-server
     ```

   - **Linux (`x86_64`) or WSL**:

     ```sh {class="command-line" data-prompt="$"}
     curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-server/viam-server-stable-x86_64 -o viam-server && chmod 755 viam-server
     ```

   - **Linux (`aarch64`)**:

     ```sh {class="command-line" data-prompt="$"}
     curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-server/viam-server-stable-aarch64 -o viam-server && chmod 755 viam-server
     ```

2. Start `viam-server` with the credentials file from step 4.

   - To run in the foreground (macOS or Linux):

     ```sh {class="command-line" data-prompt="$"}
     viam-server -config viam.json
     ```

     If you downloaded a standalone Linux binary into the current directory, run `./viam-server -config viam.json`.

   - To run in the background on macOS as a Homebrew service:

     ```sh {class="command-line" data-prompt="$"}
     cp viam.json "$(brew --prefix)/etc/viam.json"
     brew services start viam-server
     ```

{{% /tab %}}
{{% tab name="Install viam-agent" %}}

Supported on 64-bit Linux (`aarch64` or `x86_64`) with systemd and on Apple Silicon Macs (Intel Macs are not supported).

On the compute device, move the credentials file from step 4 into place, then run the install script:

```sh {class="command-line" data-prompt="$"}
sudo install -m 600 viam.json /etc/viam.json
sudo /bin/sh -c "FORCE=1; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

The install script downloads `viam-agent`, uses the credentials in `/etc/viam.json`, installs the system service (`systemd` on Linux, `launchd` on Apple Silicon macOS), and starts `viam-agent` and `viam-server`.
`FORCE=1` skips the confirmation prompts the script shows when `viam-agent` is already installed, which keeps scripted and automated runs from blocking.

{{% /tab %}}
{{< /tabs >}}

## 6. Verify the machine is online

```sh {class="command-line" data-prompt="$"}
viam machines status --machine=<machine-id>
```

If the machine is connected, the CLI prints its part list and status. If not, see [Troubleshoot problems](/monitor/troubleshoot/).

## 7. Apply a baseline configuration (optional)

If you have a fragment defining your standard component setup, attach it to the machine's main part:

```sh {class="command-line" data-prompt="$"}
viam machines part fragments add --part=<part-id> --fragment=<fragment-name-or-id>
```

See [Reuse machine configuration](/fleet/reuse-configuration/) for the fragment authoring workflow.

## Set up multiple machines

The pattern above handles one machine. To do this for many machines, wrap steps 2-7 in a script. See [Automate with scripts](/cli/automate-with-scripts/#provisioning-create-and-configure-a-machine) for a provisioning script that creates machines and applies a fragment; add the step 4 download to connect each device.

## What's next

- [Configure hardware](/hardware/configure-hardware/) to add components and services.
- [Reuse machine configuration](/fleet/reuse-configuration/) to author the fragments your machines apply.
- [Automate with scripts](/cli/automate-with-scripts/) for bulk operations and CI/CD.
