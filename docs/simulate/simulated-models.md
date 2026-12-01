---
title: "Simulated and hardware models"
linkTitle: "Simulated and hardware models"
weight: 70
type: "docs"
layout: "docs"
description: "Which MuJoCo and Isaac Sim model stands in for each piece of real hardware, and which hardware model replaces each simulated one."
capabilities: ["simulation", "machine-config"]
diataxis: reference
date: "2026-12-01"
---

A simulated machine and a real one share every resource `name`, `api`, and `frame`.
Only each hardware component's `model` and `attributes` differ.
Use this table to swap them in either direction: when you [simulate a machine you already have](/simulate/simulate-an-existing-machine/), or when you [move a simulated machine to real hardware](/simulate/move-to-real-hardware/).

## Models {#models}

<!-- prettier-ignore -->
| Hardware | Real hardware model | MuJoCo model | Isaac Sim model |
| --- | --- | --- | --- |
| (none) | (none) | World: `viam-labs:mujoco-sim:world` | World: `viam-labs:isaac-sim:world` |
| UFactory Lite6 arm | The `viam:ufactory` module; see [Add an arm](/hardware/common-components/add-an-arm/) | `viam-labs:mujoco-sim:arm`, `asset` `lite6` | `viam-labs:isaac-sim:arm`, `asset` `lite6` |
| Universal Robots UR5e arm | The `viam:universal-robots` module; see [Add an arm](/hardware/common-components/add-an-arm/) | `viam-labs:mujoco-sim:arm`, `asset` `ur5e` | `viam-labs:isaac-sim:arm`, `asset` `ur5e` |
| Another Universal Robots arm, such as a UR20 | The `viam:universal-robots` module; see [Add an arm](/hardware/common-components/add-an-arm/) | Your own model; see [Add your own robot model](/simulate/add-a-robot-model/) | `viam-labs:isaac-sim:arm`, `asset` such as `ur20` |
| UFactory Lite6 gripper | The `viam:ufactory` module's xArm Lite gripper; see [Add a gripper](/hardware/common-components/add-a-gripper/) | `viam-labs:mujoco-sim:gripper`, `asset` `lite6_gripper`, `mount` the arm's name | `viam-labs:isaac-sim:gripper`, `asset` `lite6_gripper`, `arm` the arm's name |
| Robotiq 2F-85 gripper | The `viam:robotiq` module; see [Add a gripper](/hardware/common-components/add-a-gripper/) | `viam-labs:mujoco-sim:gripper`, `asset` `robotiq_2f85`, `mount` the arm's name | `viam-labs:isaac-sim:gripper`, `asset` `robotiq_2f_85`, `arm` the arm's name |
| Camera | Your camera's model, such as `webcam` for a USB camera or the `viam:realsense` module for an Intel RealSense depth camera; see [Add a camera](/hardware/common-components/add-a-camera/) | `viam-labs:mujoco-sim:camera` | `viam-labs:isaac-sim:camera` |
| Any other hardware component, such as a motor or a sensor | Its model under [Common components](/hardware/common-components/) | `rdk:builtin:fake`, no attributes | `rdk:builtin:fake`, no attributes |

## Attributes {#attributes}

- Every simulated component names the world component in its `world` attribute.
- `asset` picks the robot the simulator loads.
- A simulated gripper names the arm it's mounted on: `mount` in MuJoCo, `arm` in Isaac Sim.
- None of these attributes apply to hardware. A hardware model takes the attributes its own page lists.

For every simulated model and attribute, see the [MuJoCo module README](https://github.com/viam-labs/viam-mujoco-sim#models) and the [Isaac Sim module README](https://github.com/viam-modules/viam-isaac-sim#readme).

## Modules {#modules}

A simulated machine's `modules` array has the simulator's module, `viam-labs_mujoco-sim` or `viam-labs_isaac-sim`.
A real machine's has a module for each hardware model that comes from the registry, such as `viam_ufactory`.
Modules that run your own control logic are the same on both.
