---
title: "Build a robot arm clock in simulation"
linkTitle: "Robot arm clock workshop"
weight: 80
type: "docs"
layout: "docs"
description: "Build a wall clock from 24 simulated robot arms in MuJoCo, configure it with AI, and drive every arm at once from Python."
capabilities: ["hw-arm", "frame-system", "machine-config", "mcp", "sdks"]
diataxis: overview
date: "2026-12-01"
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
time_estimate: "150 minutes"
hardware:
  - "Apple silicon Mac or 64-bit x86 Linux computer"
companion_repo: "https://github.com/viam-devrel/robot-arm-clock"
no_list: true
---

In this workshop you build a digital clock out of robot arms. Kind of like a digital clock being built out of analog clocks like so:

{{< imgproc src="/tutorials/arm-clock/clock-example.jpg" resize="400x" declaredimensions=true alt="Three examples of analog clocks showing digital time. The first displays 20:34, the next is just spinning, the last shows 20:35" >}}

Twenty-four simulated arms hang on a wall in four groups of six, and each group lays its arms flat to draw one digit, like a seven-segment display.
Two white blocks make the colon, the arms redraw the time when the minute changes, and an orange block drops in front of the wall every second.

If you have 24 UFactory arms laying around, you could build this in real life too!

{{< imgproc src="/tutorials/arm-clock/hero-arm-clock.jpg" resize="1200x" declaredimensions=true alt="A simulated grey wall with 24 white robot arms in four groups of six showing 10:09, two white blocks forming the colon, and an orange block falling in front." >}}

Everything runs in MuJoCo, a physics simulator, on your own computer or on a cloud machine that Viam runs for you, so you don't need any robot hardware.
The arms are UFactory Lite6 models that Viam treats exactly like real arms: the same configuration, the same test controls in the Viam app, and the same Python SDK.

You'll learn how to:

- Run a MuJoCo simulation on your machine with the [`mujoco-sim` module](https://app.viam.com/module/viam-labs/mujoco-sim)
- Place components in the world with frames, including mounting an arm on a wall
- Move an arm to joint positions from the Viam app
- Use the Viam AI assistant or Claude Code to write repetitive configuration for you
- Write a Python script that moves many arms at once without collisions
- Run two jobs at once with asyncio tasks, such as a clock that updates every minute while a block falls every second

## Requirements {#requirements}

### Hardware {#hardware}

- To run the simulation on your own computer: an Apple silicon Mac, or a Linux computer with a 64-bit x86 processor. The `mujoco-sim` module is built for these two platforms.
- Otherwise, no hardware. When you set up your machine, choose to simulate it in the setup wizard, and `viam-server` runs in the cloud. Simulation counts toward your organization's usage by the minute. See [Simulate a machine](/set-up-a-machine/simulate-a-machine/).

### Software {#software}

- A Viam account and a machine running `viam-server` on your computer or in the cloud.
  See [Set up your first machine](/set-up-a-machine/first-machine/).
- Optional: [Claude Code](https://claude.com/claude-code), if you want to use it instead of the Viam AI assistant in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/) and [Phase 6](/tutorials/arm-clock/build-the-four-digit-display/).

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which runs the workshop's Python code and installs Python and the Viam Python SDK for it.
- Git, to clone the [companion repo](#companion-code).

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

On the computer where you'll run the Python code, run:

```sh {class="command-line" data-prompt="$"}
uv --version
```

The output starts with `uv` and its version, such as `uv 0.13.9`.

Then open your machine's page in the [Viam app](https://app.viam.com) and check that it shows **Live**.
If it shows **Offline** and `viam-server` runs on your computer, check that it's running. For a cloud simulation, check that the simulation is still running.

## Phases {#phases}

| Phase                                                                                 | What you'll have                                                                                                                               | Time       |
| ------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| [1. Put an arm on the wall](/tutorials/arm-clock/put-an-arm-on-the-wall/)             | A MuJoCo world with a wall, one arm mounted on it, and a camera facing it. **Milestone:** a simulated arm you control from the Viam app.       | 25 minutes |
| [2. Pose an arm as a segment](/tutorials/arm-clock/pose-an-arm-as-a-segment/)         | The five joint positions that lay the arm flat in each direction or point it at the camera.                                                    | 15 minutes |
| [3. Build a digit with AI](/tutorials/arm-clock/build-a-digit-with-ai/)               | Six arms in a two-by-three grid, the other five configured by AI.                                                                              | 20 minutes |
| [4. Draw a 4](/tutorials/arm-clock/draw-a-four/)                                      | Your own Python code stands the arms up and draws a 4, with all the arms moving together. **Milestone:** your code draws a digit.              | 25 minutes |
| [5. Draw any digit](/tutorials/arm-clock/draw-any-digit/)                             | A checked table of all ten digits, and a script that draws any digit you give it. **Milestone:** the arms draw any number you give the script. | 25 minutes |
| [6. Build the four-digit display](/tutorials/arm-clock/build-the-four-digit-display/) | 24 arms and a colon showing `12:34`.                                                                                                           | 20 minutes |
| [7. Tell the time](/tutorials/arm-clock/tell-the-time/)                               | The arms show the current time and redraw it every minute, with a block falling every second. **Milestone:** a working clock.                  | 20 minutes |

When you've finished, the [wrap-up](/tutorials/arm-clock/wrap-up/) reviews what you built and suggests where to go next.

## Companion code {#companion-code}

The [robot-arm-clock repo](https://github.com/viam-devrel/robot-arm-clock) holds the workshop's Python code:

- `clock.py`, the starter file. It connects to your machine and lists what's on it, and you fill in the rest in [Phase 4](/tutorials/arm-clock/draw-a-four/) to [Phase 7](/tutorials/arm-clock/tell-the-time/).
- `solution.py`, the finished code, to check your work or to catch up if you fall behind.

You clone it in [Phase 4](/tutorials/arm-clock/draw-a-four/#set-up-the-project).
Phases 1 to 3 happen entirely in the Viam app.
