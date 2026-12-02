---
title: "Build a robot arm clock in simulation"
linkTitle: "Robot arm clock workshop"
weight: 80
type: "docs"
layout: "docs"
description: "Build a wall clock from 24 simulated robot arms in MuJoCo, configure it with AI, and drive every arm at once from Python."
capabilities:
  ["hw-arm", "frame-system", "machine-config", "mcp", "inline-modules"]
diataxis: overview
date: "2026-12-01"
draft: true
authors: ["Mandy Meindersma"]
level: "Beginner"
languages: ["python"]
viamresources: ["arm", "camera", "generic"]
platformarea: ["mobility", "core"]
cost: "0"
images: ["/tutorials/arm-clock/hero-arm-clock.jpg"]
imageAlt: "A simulated grey wall with 24 white robot arms in four groups of six showing 10:09, two white blocks forming the colon, and an orange block falling in front."
tags: ["workshop", "arm", "simulation"]
workshop: "arm-clock"
workshop_overview: true
time_estimate: "120 minutes"
hardware:
  - "Apple silicon Mac or 64-bit x86 Linux computer"
no_list: true
---

In this workshop you build a digital clock out of robot arms. Kind of like a digital clock being build out of analog clocks like so:

{{< imgproc src="/tutorials/arm-clock/clock-example.jpg" resize="400x" declaredimensions=true alt="Three examples of anolog clocks showing digital time. The first displays 20:34, the next is just spinning, the last shows 20:35" >}}

Twenty-four simulated arms hang on a wall in four groups of six, and each group lays its arms flat to draw one digit, like a seven-segment display.
Two white blocks make the colon, the arms redraw the time when the minute changes, and an orange block drops in front of the wall every second.

If you have 24 $10,000 UFactory arms laying around, you could do this in real life too :P

{{< imgproc src="/tutorials/arm-clock/hero-arm-clock.jpg" resize="1200x" declaredimensions=true alt="A simulated grey wall with 24 white robot arms in four groups of six showing 10:09, two white blocks forming the colon, and an orange block falling in front." >}}

Everything runs in MuJoCo, a physics simulator, on your own computer, so you don't need any robot hardware.
The arms are UFactory Lite6 models that Viam treats exactly like real arms: the same configuration, the same test controls in the Viam app, and the same Python SDK.

You'll learn how to:

- Run a MuJoCo simulation on your machine with the `mujoco-sim` module
- Place components in the world with frames, including mounting an arm on a wall
- Move an arm to joint positions from the Viam app
- Use the Viam AI assistant or Claude Code to write repetitive configuration for you
- Write a Python inline module that moves many arms at once without collisions
- Run background tasks in a module, such as a clock that updates every minute

## Requirements {#requirements}

### Hardware {#hardware}

- An Apple silicon Mac, or a Linux computer with a 64-bit x86 processor.
  The `mujoco-sim` module is built for these two platforms, and the simulation runs on the computer's CPU.

### Software {#software}

- A Viam account and a machine running `viam-server` on your computer.
  See [Set up your first machine](/set-up-a-machine/first-machine/).
- Optional: [Claude Code](https://claude.com/claude-code), if you want to use it instead of the Viam AI assistant in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/) and [Phase 5](/tutorials/arm-clock/build-the-four-digit-display/).

Your Python code runs as an inline module that you write in the Viam app, so you don't need to install Python or the Viam SDK.

### What you should know first {#what-you-should-know-first}

- How machines, components and services fit together: [Viam platform overview](/overview/).
- How frames place components in the world: [Frame system](/motion-planning/frame-system/overview/).

### Check your setup {#check-your-setup}

On the computer that runs `viam-server`, run:

```sh {class="command-line" data-prompt="$"}
viam-server -version
```

The output includes a line with `viam-server` and its version, such as `{"version":"v1.17.0"}`.
This workshop was tested with v1.17.0.

Then open your machine's page in the [Viam app](https://app.viam.com) and check that it shows **Live**.
If it shows **Offline**, check that `viam-server` is running on your computer.

## Phases {#phases}

| Phase                                                                                 | What you'll have                                                                                                                         | Time       |
| ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [1. Put an arm on the wall](/tutorials/arm-clock/put-an-arm-on-the-wall/)             | A MuJoCo world with a wall, one arm mounted on it, and a camera facing it. **Milestone:** a simulated arm you control from the Viam app. | 20 minutes |
| [2. Pose an arm as a segment](/tutorials/arm-clock/pose-an-arm-as-a-segment/)         | The five joint positions that lay the arm flat in each direction or point it at the camera.                                              | 15 minutes |
| [3. Build a digit with AI](/tutorials/arm-clock/build-a-digit-with-ai/)               | Six arms in a two-by-three grid, the other five configured by AI.                                                                        | 20 minutes |
| [4. Draw digits from Python](/tutorials/arm-clock/draw-digits-from-python/)           | An inline module that draws any digit with six arms moving together. **Milestone:** the arms draw a number you send them.                | 25 minutes |
| [5. Build the four-digit display](/tutorials/arm-clock/build-the-four-digit-display/) | 24 arms and a colon showing `12:34`.                                                                                                     | 20 minutes |
| [6. Tell the time](/tutorials/arm-clock/tell-the-time/)                               | The arms show the current time and redraw it every minute, with a block falling every second. **Milestone:** a working clock.            | 20 minutes |

When you've finished, the [wrap-up](/tutorials/arm-clock/wrap-up/) reviews what you built and suggests where to go next.
