---
title: "Raspberry Pi Setup Guide"
linkTitle: "Raspberry Pi Setup"
weight: 15
type: "docs"
description: "Image a Raspberry Pi to prepare it for viam-server installation."
capabilities: ["device-provisioning"]
diataxis: how-to
images: ["/installation/thumbnails/raspberry-pi-4-b-2gb.png"]
imageAlt: "Raspberry Pi"
no_list: true
aliases:
  - /operate/reference/wifi-credentials/
  - /operate/reference/prepare/rpi-setup/
  - /getting-started/rpi-setup/
  - /installation/rpi-setup/
  - /installation/prepare/rpi-setup/
  - /get-started/installation/prepare/rpi-setup/
  - /get-started/prepare/rpi-setup/
  - /operate/reference/prepare/rpi-enable-protocols/
  - /operate/reference/prepare/wifi-credentials/
# SME: James
date: "2022-01-01"
# updated: ""  # When the content was last entirely checked
---

Use Raspberry Pi Imager to install a 64-bit Raspberry Pi OS on a microSD card, with your hostname, user account, Wi-Fi, and SSH already configured.
When you finish, you can SSH into the Pi and [install `viam-server`](/set-up-a-machine/first-machine/).

We recommend using Viam on a 64-bit Linux distribution.
Support for older Raspberry Pis running on 32-bit ARM v7 is in beta.

If your {{< glossary_tooltip term_id="pi" text="Pi" >}} already runs a 64-bit Linux distribution and you can SSH into it, skip ahead to [install `viam-server`](/set-up-a-machine/first-machine/).

{{% expand "Click to check whether the Linux installation on your Raspberry Pi is 64-bit or 32-bit" %}}

[SSH into your Pi](#connect-to-your-pi) and run `lscpu`.

Example output:

{{< imgproc alt="Screenshot of a terminal running the 'lscpu' command. The output lists of this command on a Raspberry Pi. A red box highlights the command and the top of the output which reads 'Architecture: aarch64.'" src="/installation/rpi-setup/lscpu-output.png" resize="800x" declaredimensions=true class="shadow" >}}

If the value of `Architecture` is `aarch64` or otherwise ends in `64`, your installation is 64-bit and you can skip ahead to [install `viam-server`](/set-up-a-machine/first-machine/).

{{% /expand%}}

## Hardware requirements

- A [Raspberry Pi single-board computer](https://www.raspberrypi.com/products/)
- A microSD card
- An internet-connected computer
- A way to connect the microSD card to the computer (microSD slot or microSD reader)

## Install Raspberry Pi OS

The Raspberry Pi boots from a microSD card.
Raspberry Pi Imager walks you through a series of setup steps, listed in the left sidebar: **Device**, **OS**, **Storage**, **Customisation**, **Writing**, and **Done**.

1. Connect the microSD card to your computer.

1. Download [Raspberry Pi Imager](https://www.raspberrypi.com/software/) and launch it.
   These steps use Imager 2.0.
   If you have an older version with **CHOOSE DEVICE**, **CHOOSE OS**, and **CHOOSE STORAGE** buttons on one screen, download the latest version.

1. On the **Device** step, select your model of Raspberry Pi, then click **NEXT**.

   {{< imgproc alt="Raspberry Pi Imager on the Device step, titled 'Select your Raspberry Pi device', with Raspberry Pi 4 selected." src="/installation/rpi-setup/imager-choose-device.png" resize="700x" declaredimensions=true class="shadow" >}}

1. On the **OS** step, choose a 64-bit Raspberry Pi OS, then click **NEXT**:

   - **Raspberry Pi OS (64-bit)**, the first option in the list, includes the Raspberry Pi desktop.
     Choose it if you plan to connect a monitor, keyboard, and mouse to your Pi.
   - **Raspberry Pi OS Lite (64-bit)** has no desktop, so it's smaller and uses less memory.
     Choose it if you'll only access the Pi over SSH, which is common for machines.
     To find it, select **Raspberry Pi OS (other)**.

   {{< imgproc alt="Raspberry Pi Imager on the OS step, titled 'Choose operating system', listing Raspberry Pi OS (64-bit) as recommended, followed by Raspberry Pi OS (32-bit) and Raspberry Pi OS (Legacy, 32-bit)." src="/installation/rpi-setup/imager-choose-os.png" resize="700x" declaredimensions=true class="shadow" >}}

   Only choose a 32-bit OS if your Pi doesn't support 64-bit, such as a Raspberry Pi 2 or earlier.
   Viam support for 32-bit ARM v7 is in beta.

1. On the **Storage** step, select the microSD card you intend to use in your Raspberry Pi, then click **NEXT**.

   If your microSD card isn't listed, check that it's connected to your computer correctly.

1. On the **Customisation** steps, configure how you'll reach your Pi over the network.
   Click **NEXT** after each one.

   {{% alert title="Important" color="note" %}}
   Don't click **SKIP CUSTOMISATION**.
   Without these settings, your Pi won't join Wi-Fi or accept SSH connections, and you'd need a monitor and keyboard to finish setting it up.
   {{% /alert %}}

   1. **Hostname**: Enter the name you'll use to find your Pi on your network, such as `my-pi`.
      Use only letters, numbers, and hyphens, and don't add `.local`.
      You'll reach the Pi at `<hostname>.local`, for example `my-pi.local`.

      {{< imgproc alt="Raspberry Pi Imager on the Customisation: Choose hostname step, with the hostname set to my-pi." src="/installation/rpi-setup/imager-choose-hostname.png" resize="700x" declaredimensions=true class="shadow" >}}

   1. **Localisation**: Select your nearest capital city.
      Imager suggests a time zone and keyboard layout from your choice, and sets the Wi-Fi regulatory domain for your country.
      Check that the suggestions are right.

   1. **User**: Enter a username and password that you'll use to log into the Pi.
      The username must be lowercase and contain only letters, numbers, underscores, and hyphens.

      Don't use a widely known default like `pi` with a common password, which is a [security risk](https://www.zdnet.com/article/linux-malware-enslaves-raspberry-pi-to-mine-cryptocurrency/).

   1. **Wi-Fi**: Select **Secure network** and enter your Wi-Fi network name (SSID) and password.
      If your network doesn't broadcast its name, select **Hidden SSID**.

      Your Pi uses this network to connect to Viam, so use one that your Pi will be in range of.

   1. **Remote access**: Turn on **Enable SSH**, then choose an authentication mechanism:

      - **Use password authentication**: log in with the username and password from the **User** step.
        This is the simplest option for learning and hobby projects.
      - **Use public key authentication**: log in with an SSH key pair instead of a password.
        This is more secure and recommended for production.
        Add your public key to the list Imager shows.
        If you don't have a key, [generate one](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/generating-a-new-ssh-key-and-adding-it-to-the-ssh-agent) first.

   1. **Raspberry Pi Connect**: Optional.
      You don't need Raspberry Pi Connect to use Viam.
      Leave it off and click **NEXT**.

   Write down the hostname, username, and password you set.
   You need them to SSH into your Pi.

1. On the **Writing** step, check that the device, operating system, and storage are correct, then click **WRITE**.
   Imager warns that all data on the microSD card will be erased.
   Click **I UNDERSTAND, ERASE AND WRITE** to continue.

   Your computer's operating system may ask for an administrator password to allow Imager to write to the card.

   Imager writes the image to the microSD card and then verifies it.
   This takes several minutes.

   {{< alert title="Tip" color="tip" >}}
   While Imager writes the card, read [Set up your first machine](/set-up-a-machine/first-machine/).
   {{< /alert >}}

1. When Imager shows **Write complete!**, check that **Customisations applied** lists your hostname, user account, Wi-Fi, and SSH.
   Imager ejects the microSD card automatically.
   Remove it from your computer and click **FINISH**.

   {{< imgproc alt="Raspberry Pi Imager on the Done step, titled 'Write complete!', listing customisations applied: hostname, localisation, user account, Wi-Fi, and SSH enabled." src="/installation/rpi-setup/imager-write-complete.png" resize="700x" declaredimensions=true class="shadow" >}}

## Boot your Pi

1. Insert the microSD card into your Raspberry Pi.
1. Connect the Pi to power.
   A power LED lights up.

The first boot applies your customization settings and can take a few minutes, during which the Pi may restart.

## Connect to your Pi

From a computer on the same network as your Pi, open a terminal and SSH into the Pi with the username and hostname you set in Imager:

```sh {class="command-line" data-prompt="$"}
ssh <username>@<hostname>.local
```

For example, `ssh robota@my-pi.local`.
The first time you connect, type `yes` to trust the Pi's host key, then enter your password if you chose password authentication.

{{% expand "Can't connect?" %}}

- **Wait a few minutes and try again.** The first boot takes longer than later boots.
- **Check that your computer is on the same network as the Pi.** `<hostname>.local` only resolves on the local network.
- **Find the Pi's IP address and connect to that instead.** Look in your router's list of connected devices for your hostname, then run `ssh <username>@<ip-address>`.
- **Check your Wi-Fi settings.** If the Pi doesn't appear on your network, the SSID or password may be wrong, or the network may be out of range or 5 GHz-only on a Pi that only supports 2.4 GHz. Re-flash the microSD card with Imager and check the **Wi-Fi** step.
- **`Host key verification failed`**: If you re-flashed the card with the same hostname, your computer remembers the old host key. Run `ssh-keygen -R <hostname>.local` and try again.

{{% /expand %}}

## Change Wi-Fi networks

Raspberry Pi OS uses NetworkManager to manage Wi-Fi.
Older guides tell you to add a `wpa_supplicant.conf` file to the boot partition, but current Raspberry Pi OS ignores that file.

To connect your Pi to a different Wi-Fi network, SSH into it while it's still on a network you can reach, then run:

```sh {class="command-line" data-prompt="$"}
sudo nmcli device wifi connect "<SSID>" password "<password>"
```

NetworkManager saves the new network and reconnects to it automatically on later boots.
Your SSH session disconnects if the Pi switches away from the network your computer is on.

If you can't reach the Pi on any network, re-flash the microSD card with Raspberry Pi Imager and enter the new network on the **Wi-Fi** step.
Re-flashing erases everything on the card.

## Next steps

Continue setting up `viam-server` on your Raspberry Pi in [the Viam app](https://app.viam.com/):

{{< cards >}}
{{% card link="/set-up-a-machine/first-machine/" %}}
{{< /cards >}}
