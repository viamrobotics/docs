---
title: "Wrap-up and next steps"
linkTitle: "Wrap-up"
weight: 70
type: "docs"
layout: "docs"
slug: "wrap-up"
description: "Review the robot arm clock you built in simulation and find where to go next with arms, AI configuration and modules."
capabilities: ["hw-arm", "inline-modules", "machine-config"]
diataxis: workshop
date: "2026-12-01"
draft: true
workshop: "arm-clock"
prev: "/tutorials/arm-clock/tell-the-time/"
toc_hide: true
---

Your wall of 24 simulated arms tells the time, redraws itself every minute, and drops a block every second, all from configuration you checked and code you wrote in the Viam app.

## What you built {#what-you-built}

- A MuJoCo world running on your computer, with a wall, 24 wall-mounted Lite6 arms, a camera, and props for the colon, the 8s and the seconds.
- An inline module that draws any four characters by moving every arm at once, in an order that keeps the arms from colliding.
- A clock that runs in the background of that module, in 12-hour time with no leading zero.

## What you learned {#what-you-learned}

- Running a MuJoCo simulation on your machine with the `mujoco-sim` module.
- Placing components with frames, including turning an arm's base to mount it on a wall.
- Moving an arm to joint positions from its card's **TEST** section.
- Using the Viam AI assistant or Claude Code to write repetitive configuration, and checking what it wrote.
- Moving many arms at the same time from Python with `asyncio.gather`, in steps that avoid collisions.
- Running background tasks in a module, and stopping them when the configuration changes.

## What's next {#whats-next}

- [Write an inline module](/build-modules/write-an-inline-module/): add more commands to `clock`, such as a countdown timer or a scrolling message.
- [Configure a machine with the AI assistant](/hardware/ai-assistant/): see what else the assistant can change, and how to review each edit.
- [MCP server](/reference/mcp/): give Claude Code or another AI client access to the rest of your Viam fleet.
- [Arm API](/reference/apis/components/arm/): see every method a simulated or real arm supports, including moving to a pose instead of joint positions.
- [`mujoco-sim` module](https://app.viam.com/module/viam-labs/mujoco-sim): build other simulated cells, with grippers, conveyors and mobile bases.

{{< workshop-nav >}}
