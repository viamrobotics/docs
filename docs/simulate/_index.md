---
linkTitle: "Simulate a machine"
title: "Simulate a machine"
weight: 32
layout: "docs"
type: "docs"
no_list: true
description: "Run a simulated robot on Viam with MuJoCo on your own computer or Isaac Sim on a GPU, from scratch or from a machine you have."
capabilities: ["simulation", "section-index"]
diataxis: overview
date: "2026-11-24"
aliases:
  - "/set-up-a-machine/simulate/"
  - "/simulate/how-simulation-works/"
  - "/set-up-a-machine/simulate/how-simulation-works/"
  - "/simulate/move-to-real-hardware/"
  - "/set-up-a-machine/simulate/move-to-real-hardware/"
---

A simulated machine is a Viam machine whose arm, gripper, and cameras run in a physics simulator instead of on hardware.
You configure it on the **CONFIGURE** tab, watch it on the **CONTROL** and **3D SCENE** tabs, and program it with the same SDK code you'd run on a real robot.
When the real hardware arrives, you swap the simulated models for real ones and keep your code.

## Choose a simulator {#choose-a-simulator}

Viam supports two simulators.
Both implement the standard Viam component APIs, so the code you write doesn't depend on which one you choose.

<!-- prettier-ignore -->
| | MuJoCo | Isaac Sim |
| --- | --- | --- |
| **What it is** | [MuJoCo](https://mujoco.org/), a physics simulator that runs on the CPU | [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/), NVIDIA's simulator with RTX rendering |
| **Runs on** | An Apple Silicon Mac or a Linux computer, with `viam-server` installed | Ubuntu with an NVIDIA RTX GPU, your own or a Viam cloud container |
| **Cost** | Free | Free on your own GPU; counts toward usage per minute in the cloud |
| **Download and first start** | About 250MB, installed the first time the module starts | An Isaac Sim download of over 10 GB; the world's first start takes minutes while Isaac Sim boots and builds its caches |
| **Cameras** | OpenGL rendering, color and depth images | RTX rendering for realistic color images |
| **Robots included** | UFactory Lite6 and Universal Robots UR5e arms, several grippers, mobile bases, LIDARs and other sensors, and conveyor and scale parts; see the [README's models table](https://github.com/viam-labs/viam-mujoco-sim#models) | Several Universal Robots arms, a Franka arm, and a Jetbot base; see the [README's models table](https://github.com/viam-modules/viam-isaac-sim#models) |
| **Your own robot** | An MJCF or URDF file | A USD or URDF file |
| **After a config change** | The module rebuilds the affected components right away | Changes to the world or to where a component spawns take effect after the module restarts |
| **Choose it to** | Learn Viam, develop motion and pick-and-place code, and iterate quickly on a scene | Train or test a vision model on realistic images, or use a robot that's available as USD |

## Start a simulation {#start-a-simulation}

<!-- prettier-ignore -->
| If you want to | Start here |
| --- | --- |
| Learn Viam, or develop motion and pick-and-place code, on the computer you have | [Set up a simulation](/simulate/set-up-a-simulation/), with MuJoCo on your computer |
| Train or test a vision model on realistic images, or simulate a robot you have as USD | [Set up a simulation](/simulate/set-up-a-simulation/), with Isaac Sim on a Viam cloud GPU |
| Test code for a machine you already have on Viam, with real hardware or fake components | [Simulate a machine you already have](/simulate/simulate-an-existing-machine/) |
| Simulate a workcell that isn't on Viam yet | [Set it up on Viam](/set-up-a-machine/first-machine/) and then make a simulated copy, or start a new simulation and [add your own hardware](/simulate/add-a-robot-model/) |

Every simulation runs on a Viam machine, and where `viam-server` runs depends on the simulator:

- **MuJoCo, or Isaac Sim on your own GPU:** install `viam-server` on the computer that runs the simulation, and get the machine online first.
  See [Set up your first machine](/set-up-a-machine/first-machine/).
  Don't choose **No hardware yet • Simulate it** in the machine's setup wizard: that option starts an Isaac Sim simulation in the Viam cloud.
- **Isaac Sim on a Viam cloud GPU:** nothing to install.
  Create a machine in the Viam app, add the simulation's config, and then start the simulation, as [Set up a simulation](/simulate/set-up-a-simulation/) describes.
  Starting it before the config is done uses simulation time while you configure.
  Viam starts a container with a GPU, Isaac Sim, and `viam-server`, which runs as one of your machine's parts.
  It counts toward your organization's usage by the minute while it runs, after any monthly credit your organization has applies, and it stops after 60 minutes in which the machine doesn't actuate.

If a coding agent does any of the setup, connect it to the [Viam MCP server](/reference/mcp/) and [install the Viam CLI](/cli/overview/#install) where the agent runs.
The MCP server configures the machine from the agent, and the CLI runs commands on the machine from a shell.

## How a simulated machine works {#how-a-simulated-machine-works}

A simulated machine is an ordinary machine whose hardware layer is replaced by a simulator module.
`viam-server`, the machine's config, its services, and your code are the same ones a real machine uses.

- **A world component owns the scene.**
  Each simulator module provides a `world` model and component models for arms, grippers, cameras, bases, and other hardware.
  A machine has one world, which owns the floor, the objects, and the loop that steps the physics.
  Every other simulated component names it in its `world` attribute, so `viam-server` starts the world first.
- **Components answer the same API calls as hardware.**
  When your code calls `MoveToJointPositions` on a simulated arm, the simulator sets the arm's joint targets, and the world's step loop moves the joints toward them.
  The motion planner, the SDKs, data capture, and vision services work unchanged because they only talk to component APIs.
- **Frames place components in the scene.**
  A simulated component is placed by its standard Viam `frame`, in millimeters, so the frame system, the motion planner, and the **3D SCENE** tab all agree with the simulation.

You see a simulation in two ways:

- **The 3D SCENE tab** draws Viam's own model of the machine, which is what the motion planner sees: each component's frame and geometry, and the arm in its current joint positions.
  It doesn't render the simulator's textures or lighting, and it shows loose objects only if the machine has the simulator's world state service.
- **A camera component** renders the simulated scene itself, with the simulator's materials and lighting.
  It's the only way to see in the Viam app what the simulator sees, and it's what vision services and data capture read from.

Moving to real hardware is a config change, not a code change: swap each simulated model for a real one, remove the world, and keep the names and frames.
Objects that exist only in the simulated scene don't carry over, so configure anything the motion planner must avoid as an obstacle on the real machine.
Simulated sensor data is also cleaner than real data: depth images have no noise or holes, so code that works in simulation can still need tuning.

For each model, the robots it includes, and its attributes, see the [MuJoCo module's README](https://github.com/viam-labs/viam-mujoco-sim#models) and the [Isaac Sim module's README](https://github.com/viam-modules/viam-isaac-sim#models).

## Build out the scene {#build-out-the-scene}

Once a simulation runs, [Build a simulated scene](/simulate/build-a-scene/) covers making it match your cell, with steps for both simulators:

- [Place a component](/simulate/build-a-scene/#place-a-component) where it sits in your cell.
- [Add obstacles](/simulate/build-a-scene/#add-obstacles) for the arm to avoid, [add props](/simulate/build-a-scene/#add-props) for it to pick up, and [add cameras](/simulate/build-a-scene/#add-cameras).
- [Set lighting and textures](/simulate/build-a-scene/#set-lighting-and-textures), or [start from an example cell](/simulate/build-a-scene/#start-from-an-example-cell).
- [Match the real cell](/simulate/simulate-an-existing-machine/#match-the-real-cell) when the simulation is a copy of a machine you already have.
- [Add your own hardware](/simulate/add-a-robot-model/) when the simulator doesn't include it, from model files you find online.
- [Import a scene from the 3D SCENE tab](/simulate/build-a-scene/#import-a-scene-from-the-3d-scene-tab) (MuJoCo).
- [Move objects back to their starting poses](/simulate/build-a-scene/#move-objects-back-to-their-starting-poses) between test runs.

## Manage a cloud simulation {#manage-a-cloud-simulation}

A cloud Isaac Sim simulation counts toward your organization's usage by the minute while it runs.
[Check its status, stop it, or restart it](/simulate/set-up-a-simulation/#manage-the-simulation) from the Viam app, ask the [AI assistant](/hardware/ai-assistant/) on the machine's page, or use the [Viam MCP server's simulation tools](/reference/mcp/#simulation-tools).
