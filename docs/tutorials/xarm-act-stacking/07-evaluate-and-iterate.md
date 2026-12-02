---
title: "Phase 7: Evaluate and iterate"
linkTitle: "7. Evaluate and iterate"
type: "docs"
layout: "docs"
date: "2026-12-02"
slug: "evaluate-and-iterate"
weight: 70
description: "Optional: measure your policy, find where it fails, record targeted demonstrations, retrain, and compare."
workshop: "xarm-act-stacking"
toc_hide: true
phase: 7
phase_total: 7
time_estimate: "90 minutes"
prev: "/tutorials/xarm-act-stacking/deploy-the-policy/"
next: "/tutorials/xarm-act-stacking/wrap-up/"
capabilities: ["ml-training", "sequences", "datasets", "docs"]
diataxis: workshop
draft: true
---

This phase is optional. The previous phase already gave you a working policy: the xArm stacks a block with no human input. This phase makes it measurably better. You measure where it fails, record demonstrations aimed at those failures, retrain, and compare. It's also the jumping-off point for hackathon teams, who can take this loop and run it on their own tasks.

## Measure {#measure}

You can't improve what you haven't counted. Run 10 trials, two in each zone of the mat. Run every trial the same way. Before each one, send `{"command": "stop"}` to `act-controller`, home the arm with the `follower-home` switch (position 2), and reset the blocks into the trial's zone. Then send `start`, as in [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/#run-it). Copy this table and fill it in as you go:

<!-- TODO(dep): zone count on the printables/ mat -->

```markdown
| Trial | Zone | Result       | Failure type |
| ----- | ---- | ------------ | ------------ |
| 1     | A    | success/fail |              |
| 2     | A    | success/fail |              |
| 3     | B    | success/fail |              |
| 4     | B    | success/fail |              |
| 5     | C    | success/fail |              |
| 6     | C    | success/fail |              |
| 7     | D    | success/fail |              |
| 8     | D    | success/fail |              |
| 9     | E    | success/fail |              |
| 10    | E    | success/fail |              |
```

If your mat has a different number of zones, spread the 10 trials across them evenly. Call a trial a success only if the red block rests on the blue block when the arm stops. For each failure, record one failure type:

- **Missed grasp:** the gripper closed without the block.
- **Dropped:** the arm grasped the block, then lost it on the way.
- **Misaligned stack:** the red block landed on the blue block but fell off or sits crooked.
- **Froze:** the arm stopped moving partway through the task.

Your success rate is the number of successes divided by 10. Write it down. This is your baseline for model version 1.

## Find the pattern {#find-the-pattern}

Sort your failures by zone and by type.

- **Failures that cluster in one zone** point to missing coverage. The policy hasn't seen enough starts like that one.
- **Failures at the grasp** (missed grasps, drops) point to precision. Add demonstrations with slower, more deliberate grasps.
- **Froze** may be the gripper latency described in the [Phase 6 troubleshooting table](/tutorials/xarm-act-stacking/deploy-the-policy/#troubleshooting). If the arm pauses for seconds at each gripper change, more data won't fix it.

## Record targeted demonstrations {#record-targeted-demonstrations}

Record 15 to 20 more episodes aimed at your failure cases. For example, if zone D failed twice, record several episodes that start in zone D. Use the same task, `stack the red block on the blue block`, and leave **FPS** at 10, so the new episodes match the old ones. Training rejects sequences with mixed rates.

Before you record with teleop, send `{"command": "stop"}` to `act-controller`, so only one thing drives the xArm. Then press **T** to start teleop. Follow [Phase 3](/tutorials/xarm-act-stacking/record-demonstrations/) to record, and review the new episodes the way you did in [Phase 4](/tutorials/xarm-act-stacking/review-and-build-a-dataset/#review-in-the-webapp): tag each one `review:keep` or discard it.

## Version the dataset {#version-the-dataset}

Create a new dataset named `xarm-stacking-v2`. It holds all the kept episodes from v1 plus the new keepers. Don't overwrite or edit `xarm-stacking-v1`. Keeping v1 intact means you can still reproduce model version 1, and the comparison stays honest.

Use the script from [Phase 4](/tutorials/xarm-act-stacking/review-and-build-a-dataset/#create-the-sequence-dataset). Change the dataset name from `xarm-stacking-v1` to `xarm-stacking-v2`, or create it in the [Viam app](https://app.viam.com) the same way. The script keeps every sequence tagged `review:keep`, which now includes your new episodes.

## Retrain {#retrain}

Submit the same training job as [Phase 5](/tutorials/xarm-act-stacking/train-a-policy/), with two changes: select `xarm-stacking-v2` (or pass its dataset ID with the CLI) and give the model a new version, for example `2` (`--model-version=2` with the CLI). Keep every other argument the same, so the dataset is the only variable. Every `--model-version` must be new.

## Compare {#compare}

When the job finishes, point the policy at the new model.

1. In your machine's JSON config, change the `version` of the `xarm-stacking` package to the version your retrain produced, as in [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/#add-the-policy).
2. Save, and wait until `act-policy` reports `"state": "ready"` from `status`.
3. Run the same 10 trials, in the same zones, with the same block starts.
4. Fill in a second copy of the table and compute the success rate.

{{< checkpoint >}}
You have a success rate for model version 1 and one for model version 2, from the same 10 trials.
{{< /checkpoint >}}

Ten trials is a small sample. A difference of one trial can be noise. Look at which failure types went away, not only the total.

## Other knobs {#other-knobs}

If more demonstrations don't help, or you want to tune something else, these are the settings to try.

- **Chunk size:** The `extra` flags in [Phase 5](/tutorials/xarm-act-stacking/train-a-policy/) set a 20-action chunk, 2 seconds at 10 Hz. A shorter chunk reacts to the cameras more often, but needs faster inference to stay in the `overlap` regime. A longer one runs longer without new camera input. Change both `--policy.chunk_size` and `--policy.n_action_steps`, then retrain. See [How the controller paces the chunks](/tutorials/xarm-act-stacking/deploy-the-policy/#how-the-controller-paces-the-chunks).
- **Training `steps`:** [Phase 5](/tutorials/xarm-act-stacking/train-a-policy/) uses 20,000. Raise it when `eval_loss` is still falling at the end of the job, which means the model is underfit. Each extra 10,000 steps adds about 14 minutes on an NVIDIA A100. To stop a long run once `eval_loss` stops improving, set `early_stop_patience`, for example to `5`, which stops after five evaluations in a row without improvement.
- **`state_noise_std` and `state_dropout`:** These perturb the joint state during training, so the policy relies more on the cameras. Try them when the policy replays a memorized path instead of reacting to where the blocks are. Start with `state_noise_std=0.2` or `state_dropout=0.25`.
- **`image_size`:** Without it, each camera trains at its own size. Set it, for example to `224`, to downscale the images and shorten training, at the cost of detail such as the block edges.
- **Fine-tune instead of starting over:** `pretrained=viam:<org-id>/xarm-stacking@<model-version>` starts the retrain from an earlier model version instead of from scratch. Comparisons stay fairest when every version trains from scratch, so use this when training time matters more than a clean comparison.

- **More demonstrations or more steps:** When failures cluster by situation, more demonstrations usually beat more steps. More steps on the same data can't teach the policy situations it never saw.

{{< workshop-nav >}}
