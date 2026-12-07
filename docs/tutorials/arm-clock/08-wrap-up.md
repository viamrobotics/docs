---
title: "Wrap-up and next steps"
linkTitle: "Wrap-up"
weight: 80
type: "docs"
layout: "docs"
slug: "wrap-up"
description: "Review the robot arm clock you built in simulation and find where to go next with arms, AI configuration and Python."
capabilities: ["hw-arm", "sdks", "machine-config"]
diataxis: workshop
date: "2026-12-01"
workshop: "arm-clock"
prev: "/tutorials/arm-clock/tell-the-time/"
toc_hide: true
---

Your wall of 24 simulated arms tells the time, redraws itself every minute, and drops a block every second, all from configuration you checked in the Viam app and Python code you wrote.

{{< video webm_src="/tutorials/arm-clock/clock.webm" mp4_src="/tutorials/arm-clock/clock.mp4" alt="24 arms moving together on a wall to tell the time, with an orange block falling once a second." poster="/tutorials/arm-clock/hero-arm-clock.jpg" >}}

## What you built {#what-you-built}

- A MuJoCo world running on your computer, with a wall, 24 wall-mounted Lite6 arms, a camera, and props for the colon, the 8s and the seconds.
- A Python script that draws any four characters by moving every arm at once, in an order that keeps the arms from colliding.
- A clock in that script that shows the time in 12-hour format with no leading zero, while a block falls every second.

## What you learned {#what-you-learned}

- Running a MuJoCo simulation on your machine with the `mujoco-sim` module.
- Placing components with frames, including turning an arm's base to mount it on a wall.
- Moving an arm to joint positions from its card's **TEST** section.
- Using the Viam AI assistant or Claude Code to write repetitive configuration, and checking what it wrote.
- Moving many arms at the same time from Python with `asyncio.gather`, in steps that avoid collisions.
- Running two jobs at once with asyncio tasks, and stopping them cleanly.

## What's next {#whats-next}

- [Write an inline module](/build-modules/write-an-inline-module/): move the clock code into a module, so it runs on your machine with `viam-server` and keeps the time without a terminal open.
- [Configure a machine with the AI assistant](/hardware/ai-assistant/): see what else the assistant can change, and how to review each edit.
- [MCP server](/reference/mcp/): give Claude Code or another AI client access to the rest of your Viam fleet.
- [Arm API](/reference/apis/components/arm/): see every method a simulated or real arm supports, including moving to a pose instead of joint positions.
- [`mujoco-sim` module](https://app.viam.com/module/viam-labs/mujoco-sim): build other simulated cells, with grippers, conveyors and mobile bases.

{{< workshop-nav >}}
