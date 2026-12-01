---
linkTitle: "Overview"
title: "What is Viam?"
weight: 10
layout: "docs"
type: "docs"
no_list: true
images: ["/general/understand.png"]
imageAlt: "Viam platform overview"
description: "Understand the core concepts behind Viam: machines, parts, resources, models, and modules, and where to go next."
capabilities: ["docs", "viam-server", "viam-agent"]
diataxis: explanation
aliases:
  - /what-is-viam/
  - /architecture/
  - /architecture/machine-to-machine-comms/
  - /reference/architecture/
  - /reference/architecture/machine-to-machine-comms/
  - /operate/reference/architecture/
  - /operate/reference/architecture/machine-to-machine-comms/
  - /dev/reference/architecture/
  - /internals/robot-to-robot-comms/
  - /internals/machine-to-machine-comms/
  - /dev/
  - /understand/
  - /understand/what-is-viam/
  - /what-is-viam/problems-viam-solves/
  - /what-is-viam/what-is-viam/
  # Moved from docs/_index.md when / became a real homepage, so these old
  # entry points keep landing here.
  - /getting-started/
  - /getting-started/high-level-overview
  - /product-overviews/
  - /viam/
  - /viam/app.viam.com/
  - /get-started/
  - /platform/
  - /operate/
date: "2026-09-23"
---

Viam is a software platform for building, deploying, and managing robotics applications.

The core concepts are **machines** and the **parts** they run on, the **components** and **services** a machine's configuration declares, the **models** that implement each one, and the **modules** that package models you install from the registry or write yourself.
The [core concepts](#core-concepts) section explains each one.

You tell Viam what hardware and software capabilities your machine needs, and Viam handles the drivers, networking, and infrastructure so you can focus on what your machine actually does.

It is the development workflow you already know, applied to physical devices: version control, remote monitoring and diagnostics, staged rollouts, and a registry of modules and models you can build on.
You can also build and test against a simulated machine, with the same config and code you'll run on the real one.

<img src="/what-is-viam-technical.svg" alt="How a Viam machine fits together: your code runs on any computer and reaches the machine over WebRTC and gRPC. app.viam.com holds the module registry, data and ML, and fleet management, and sends configuration, modules, and ML models down to the machine, which sends data, logs, and status back up. On the machine's compute (the part), viam-agent supervises viam-server, which exposes resources: components for physical hardware and services for software capabilities. Components connect to cameras, motors, arms, sensors, boards, grippers, and other hardware over USB, GPIO, Ethernet, serial, or CAN." style="width:100%;max-width:720px;height:auto;display:block" >

## Core concepts

This section covers the building blocks you'll see throughout Viam: machines and parts, components and services, models, and modules.
It explains what a machine is, how you describe its hardware, and where the software that controls it comes from.

### Machines and parts

On the Viam platform, a **machine** is the combination of your compute resources and hardware that you want to control using Viam. A machine might be a robot arm with a gripper and a camera, a Raspberry Pi wired to some sensors, or a laptop collecting data through a webcam.

Every machine has at least one **part**: the computer that runs Viam's software and is connected to one or more physical devices.

A part can be almost any computer, including your own Mac or PC.
[Installing Viam](/set-up-a-machine/viam-agent-and-server/) on a part sets up two programs:

- `viam-agent` installs `viam-server`, supervises it, and keeps it up to date.
- `viam-server` is the core runtime. It pulls your machine's configuration from Viam's cloud, downloads the software that configuration needs, and keeps everything running.

### Configuration, resources, and models

Every part has a JSON [configuration](/hardware/machine-configuration/) describing what hardware is connected to the part and what that hardware can do.
You edit it on app.viam.com or the CLI, and the machine picks up your changes automatically.

Everything in the configuration is a **resource**. Resources come in two kinds:

- **Components** represent physical hardware: a camera, a motor, a sensor, an arm, a gripper, or a board. Each one wraps a piece of hardware and exposes a standard API for it (for example, an arm API with move commands or a camera API that returns images).
- **Services** are software capabilities running on the machine, such as computer vision, motion planning, data management, and any other code that controls the machine.

Every resource has an API, and a **model** is a specific implementation of that API.
For example, an SO-101 arm and a uFactory xArm6 arm are both models of the arm component API: they expose the same methods (`MoveToPosition`, `GetEndPosition`, and so on) even though the underlying hardware and protocols differ.
The same applies to services: the ML model service API has models for TFLite, ONNX, and other inference runtimes, each implementing the same `Infer` method.

When you configure a resource, you choose both the API (what kind of resource it is) and the model (which implementation to use).

### Built-in resources and modules

Some resources are **built-in**, meaning viam-server ships with them by default. These include services like [motion planning](/motion-planning/) and [computer vision](/vision/), as well as basic hardware drivers like [arms](/reference/components/arm/) and [cameras](/reference/components/camera/).

See [built-in components](/reference/components/) and [services](/reference/services/) for the full list.

Beyond builtins, the [Viam registry](https://app.viam.com/registry) has modules for thousands of hardware drivers and software capabilities, maintained by Viam and the community.
Before building something yourself, check the registry and the built-in services to see if your use case already exists.

If nothing in the registry fits, you can [write and publish your own module](/build-modules/overview/).

{{< course id="viam-101" eyebrow="New to Viam? Start with a free course" >}}

## What you can do with Viam

| To do this                                                                   | Go here                                                           |
| ---------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Get a camera, motor, arm, or sensor running                                  | [Configure hardware](/hardware/)                                  |
| Simulate a robot before you have the hardware, or test code on a copy of one | [Simulate a machine](/simulate/)                                  |
| Capture data on the machine and sync it to the cloud                         | [Manage data](/data/)                                             |
| Train machine learning models on what you captured                           | [Train and deploy ML models](/train/)                             |
| Detect and classify objects in a camera feed                                 | [Computer vision](/vision/)                                       |
| Plan and execute motion for arms and mobile robots                           | [Motion planning](/motion-planning/)                              |
| Write code that controls a machine over the network                          | [Viam SDKs](/reference/sdks/)                                     |
| Control a machine from an AI agent or LLM                                    | [Use Viam from an AI agent](/build-apps/use-viam-from-an-agent/)  |
| Package your own logic and deploy it to machines                             | [Build and deploy modules](/build-modules/)                       |
| Build a web or mobile app for your customers                                 | [Build apps](/build-apps/overview/)                               |
| Monitor machine status and receive alerts, stream data, and teleoperate      | [Monitor and operate](/monitor/)                                  |
| Configure and update many machines at once                                   | [Fleet deployment](/fleet/)                                       |
| Configure and reuse a configuration across machines                          | [Reuse configuration with fragments](/fleet/reuse-configuration/) |
| Organize machines and control who can reach them                             | [Admin and access](/organization/overview/)                       |

## Next steps

- [Try Viam](/try/overview/) to work through a complete project without buying any hardware.
- [Set up your first machine](/set-up-a-machine/first-machine/) when you have a device ready to connect.
- [How to use Viam](/overview/interfaces/) to compare the web app, mobile app, CLI, SDKs, and MCP server, and pick the one that fits your task.
- [Ways to write control code](/overview/control-code/) to choose between the code sandbox, a script on your laptop, an inline module, and an externally managed module.
