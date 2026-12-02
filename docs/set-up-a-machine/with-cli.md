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

You'll need:

- An organization and a location in the Viam app. New to Viam? Use [Set up your first machine](/set-up-a-machine/first-machine/) to create them, then come back.
- An API key with access to your organization, location, or machine. See [Manage API keys](/cli/administer-your-organization/#manage-api-keys). If you authenticate the CLI interactively with `viam login`, you can create a machine-scoped API key after step 2.
- A Linux, macOS, or Windows compute device. For ESP32, use [Set up your first machine](/set-up-a-machine/first-machine/).

## 1. Install and authenticate the CLI

{{< readfile "/static/include/how-to/install-cli.md" >}}

In a script, authenticate with an API key:

```sh {class="command-line" data-prompt="$"}
viam login api-key --key-id=<key-id> --key=<key>
```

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

If you authenticated the CLI interactively with `viam login` and do not already have an API key ID and key value, create a machine-scoped API key now:

```sh {class="command-line" data-prompt="$"}
viam machines api-key create --machine-id=<machine-id>
```

Save the returned `<key-id>` and `<key>` for the next step.

## 4. Install and start Viam on the device

Choose whether to download the part's credentials file (`viam.json`) and run `viam-server` directly, or install `viam-agent` as a system service.

- **Run `viam-server` directly** (recommended on macOS, Intel Macs, containers, WSL, or whenever you do not want `sudo` or a root daemon).
- **Install `viam-agent`** (recommended on deployed 64-bit Linux devices; also supported on Apple Silicon Macs when you want cloud-managed version updates). For native Windows, see [Install `viam-server` without the web UI](/reference/viam-server/#install-viam-server-without-the-web-ui).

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

2. Download the part's machine cloud credentials file (`viam.json`):

   ```sh {class="command-line" data-prompt="$"}
   curl -fsSL \
     -H "key_id:<key-id>" \
     -H "key:<key>" \
     "https://app.viam.com/api/json1/config?id=<part-id>&client=true" \
     -o viam.json
   ```

   {{% alert title="Note" color="note" %}}
   `viam machines part config` prints the part's component and service configuration, not the cloud credentials file (`viam.json`) that `viam-server -config` expects. Use the `curl` command above to fetch `viam.json`.
   {{% /alert %}}

3. Start `viam-server` with the downloaded credentials file.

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

On the compute device that will run the machine, run:

```sh {class="command-line" data-prompt="$"}
sudo /bin/sh -c "FORCE=1 VIAM_API_KEY_ID=<key-id> VIAM_API_KEY=<key> VIAM_PART_ID=<part-id>; $(curl -fsSL https://storage.googleapis.com/packages.viam.com/apps/viam-agent/install.sh)"
```

The install script downloads `viam-agent`, fetches the machine's cloud credentials to `/etc/viam.json`, installs the system service (`systemd` on Linux, `launchd` on Apple Silicon macOS), and starts `viam-agent` and `viam-server`.
`FORCE=1` skips interactive confirmation prompts if `/etc/viam.json` or `viam-agent` already exists, which keeps scripted and automated runs from blocking.

{{% /tab %}}
{{< /tabs >}}

## 5. Verify the machine is online

```sh {class="command-line" data-prompt="$"}
viam machines status --machine=<machine-id>
```

If the machine is connected, the CLI prints its part list and status. If not, see [Troubleshoot problems](/monitor/troubleshoot/).

## 6. Apply a baseline configuration (optional)

If you have a fragment defining your standard component setup, attach it to the machine's main part:

```sh {class="command-line" data-prompt="$"}
viam machines part fragments add --part=<part-id> --fragment=<fragment-name-or-id>
```

See [Reuse machine configuration](/fleet/reuse-configuration/) for the fragment authoring workflow.

## Set up multiple machines

The pattern above handles one machine. To do this for many machines, wrap steps 2-6 in a script. See [Automate with scripts](/cli/automate-with-scripts/#provisioning-create-and-configure-a-machine) for a complete provisioning script.

## What's next

- [Configure hardware](/hardware/configure-hardware/) to add components and services.
- [Reuse machine configuration](/fleet/reuse-configuration/) to author the fragments your machines apply.
- [Automate with scripts](/cli/automate-with-scripts/) for bulk operations and CI/CD.
