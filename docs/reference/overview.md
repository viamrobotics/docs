---
linkTitle: "Overview"
title: "Reference"
weight: 1
layout: "docs"
type: "docs"
description: "Technical reference for the Viam platform: APIs, SDKs, built-in components and services, runtime behavior, supported hardware, and term definitions."
capabilities: ["section-index"]
diataxis: overview
date: "2026-04-18"
---

Technical reference for the Viam platform. Use this section when you need authoritative details on APIs, built-in models, SDKs, runtime behavior, or supported hardware.

| Section                                                    | Use it when you need to                                                                                                                                                                                                                                                                  |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [APIs](/reference/apis/)                                   | Look up a method you call from code: its parameters, return values, and an example in each SDK. Covers component, service, machine, fleet, data, ML training, and billing APIs.                                                                                                          |
| [Components](/reference/components/)                       | Configure a built-in hardware model: which models exist for a component type, what each attribute does, and a JSON template to copy.                                                                                                                                                     |
| [Services](/reference/services/)                           | Configure a built-in service such as motion, vision, or the frame system: its models, attributes, and JSON templates.                                                                                                                                                                    |
| [SDKs](/reference/sdks/)                                   | Pick a language (Python, Go, TypeScript, Flutter, or C++) and install its SDK, or look up behavior shared across SDKs: how clients pick a connection route, `DoCommand`, and the `extra` parameter.                                                                                      |
| [viam-server](/reference/viam-server/)                     | Look up how `viam-server`, the process that runs your machine's components and services, starts, applies config changes, and shuts down, plus its logging, command-line options, and environment variables.                                                                              |
| [viam-agent](/reference/viam-agent/)                       | Configure `viam-agent`, the service that installs and updates `viam-server` on a machine: pin versions, set up WiFi provisioning and network fallback, or manage OS updates and log forwarding.                                                                                          |
| [Machine config fields](/reference/machine-config-fields/) | Look up the exact name and JSON shape of a machine config key or block field when you edit config JSON directly or write a fragment.                                                                                                                                                     |
| [MCP server](/reference/mcp/)                              | Connect an AI assistant or other MCP client, such as Claude, Claude Code, or Codex, to your Viam organization so it can read machine logs, edit machine configuration, call APIs on live machines, and run training jobs. Lists every tool and which ones change machines or cost money. |
| [Triggers](/reference/triggers/)                           | Configure a trigger, which sends an email, webhook, or push notification when a machine goes online or offline, data syncs, a machine's logs contain errors, or a vision service detects something. Lists every trigger type, condition, and webhook attribute.                          |
| [Device setup](/reference/device-setup/)                   | Flash and prepare a specific board, such as a Raspberry Pi, Jetson, or ESP32, before installing Viam on it.                                                                                                                                                                              |
| [Glossary](/reference/glossary/)                           | Find out what a Viam or robotics term means.                                                                                                                                                                                                                                             |
