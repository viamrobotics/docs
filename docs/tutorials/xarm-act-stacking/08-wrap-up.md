---
title: "Wrap-up and next steps"
linkTitle: "Wrap-up"
type: "docs"
layout: "docs"
date: "2026-12-02"
slug: "wrap-up"
weight: 80
description: "Review what you built in the Teach an xArm6 to Stack Blocks workshop, the parts of the Viam platform you exercised, and where to take your policy next."
capabilities: ["teleop", "sequences", "ml-training", "ml-models", "docs"]
diataxis: workshop
workshop: "xarm-act-stacking"
toc_hide: true
prev: "/tutorials/xarm-act-stacking/evaluate-and-iterate/"
---

You've finished the Teach an xArm6 to Stack Blocks workshop. Starting from a leader arm and a follower arm, you recorded your own demonstrations, trained a policy on them, and watched the xArm6 stack the red block on the green one on its own.

{{< imgproc src="/tutorials/xarm-act-stacking/hero-rollout.jpg" resize="1200x" declaredimensions=true alt="The xArm6 lowering the red block onto the green block while running the trained policy, with the SO-ARM101 leader arm idle behind it." >}}

## What you built {#what-you-built}

- **Milestone one.** You trained an ACT (Action Chunking with Transformers) model version from your own demonstrations, and it's now in the registry as `xarm-stacking`.
- **Milestone two.** You deployed that model on the machine, and the xArm6 stacked the red block on the green one with no human input.

If you completed the optional [Phase 7](/tutorials/xarm-act-stacking/evaluate-and-iterate/), you also measured success rates across two model versions, so you know whether your extra demonstrations helped.

## What you exercised on the platform {#what-you-exercised-on-the-platform}

This workshop touched most of the moving parts of the Viam data and machine learning pipeline:

- **Configuration and modules:** one config that defines the whole cell, the leader-follower teleop service, the capture control sensor and webapp, and the `viam-labs:vla` module that runs the policy and controller services.
- **Frame system and motion:** leader-follower teleop across two arms with different kinematics, where the leader's tool pose becomes the follower's target and the motion service solves the joints.
- **Data:** capture on demand, sequences, sequence datasets, and tags.
- **Training:** custom training scripts on cloud GPUs, and model versions in the registry.
- **Deployment:** registry packages, and the generic service `DoCommand` pattern for starting and stopping a policy.

## Where to go next {#where-to-go-next}

A few directions to take it next:

- **Try language-conditioned policies.** The same training script trains SmolVLA with `policy=smolvla`. SmolVLA learns a single policy for multiple tasks that you steer with a text instruction, so record a few tasks, train once, and pick the task with the controller's `task`.
- **Try end-effector actions.** The `delta-ee` action space in [vla-inference-service](https://github.com/viam-labs/vla-inference-service) runs policies that output end-effector pose changes instead of joint angles.
- **Use the same pipeline on other robots.** Any arm with teleop and cameras records the same way.
- **Deploy to a fleet.** Turn your machine's config, with the `vla` module and your model package, into a fragment, and [roll the policy out to many machines](/fleet/reuse-configuration/).

When you're ready to build on your own hardware, start with the [Viam documentation](/) and the [module registry](https://app.viam.com/registry).

{{< workshop-nav >}}
