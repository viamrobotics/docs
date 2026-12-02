---
title: "Phase 5: Train an ACT policy"
linkTitle: "5. Train a policy"
type: "docs"
layout: "docs"
date: "2026-12-02"
slug: "train-a-policy"
weight: 50
description: "Submit a custom training job that trains an ACT policy on your sequence dataset, then check the loss charts."
workshop: "xarm-act-stacking"
toc_hide: true
phase: 5
phase_total: 7
time_estimate: "20 minutes"
prev: "/tutorials/xarm-act-stacking/review-and-build-a-dataset/"
next: "/tutorials/xarm-act-stacking/deploy-the-policy/"
capabilities: ["ml-training", "sequences", "docs"]
diataxis: workshop
draft: true
---

You have a sequence dataset of reviewed demonstrations. Now you train an ACT (Action Chunking with Transformers) policy on it. You submit one custom training job, wait for it to finish, and check that the model learned something. This is the first milestone: a trained `xarm-stacking` model in your registry.

## What the training script does {#what-the-training-script-does}

You don't write the training script. `devrel:lerobot-training` is published to the Viam registry, and the job runs it against your dataset. It trains any [LeRobot](https://github.com/huggingface/lerobot) policy, and this workshop uses ACT. For each job, the script:

1. Checks that every component you name appears in the dataset.
2. Copies the images from your organization's data storage to local disk.
3. Converts the dataset to a LeRobot dataset. Each frame pairs one image from each camera with the arm and gripper readings nearest in time. The gripper reading is scaled so that 0 is open and 1 is closed.
4. Holds out 10 percent of the episodes for evaluation.
5. Trains the policy with `lerobot-train`, and measures the loss on the held-out episodes every 1,000 steps.
6. Packages the checkpoint with the lowest evaluation loss, plus `model_metrics.json` and `train_metadata.json`.

For how custom training works in general, see [Custom training scripts](/train/custom-training-scripts/).

<!-- TODO(dep): devrel:lerobot-training and its container must be public before this page publishes -->

## Submit the job in the Viam app {#submit-the-job-in-the-viam-app}

1. Go to your [**DATASETS**](https://app.viam.com/data/datasets) and select `xarm-stacking-v1`.
2. Click **Train model**.
3. Select **Train on a custom training script** and follow the prompts. Name the model `xarm-stacking` when asked.
4. Choose `devrel:lerobot-training` as the training script. It's published with the **Robot policy** task type, so your model shows up as a robot policy. In the **Container version** dropdown, choose **LeRobot 02655292c slim-2 (ACT, diffusion, smolvla)**. LeRobot 02655292c is the LeRobot version the `viam-labs:vla` module runs in [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/).

   <!-- TODO(dep): public container name and ID -->

5. In the **Arguments** section, add these keys and values. Viam passes each one to the script as a command-line argument.

   | Argument         | Value                                                   | What it sets                                                                               |
   | ---------------- | ------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
   | `arm`            | `xarm`                                                  | The arm component                                                                          |
   | `grippers`       | `xarm-gripper`                                          | The gripper component                                                                      |
   | `gripper_key`    | `pos`                                                   | The key to read from the gripper's `DoCommand` response                                    |
   | `gripper_open`   | `840`                                                   | The gripper reading when fully open                                                        |
   | `gripper_closed` | `2`                                                     | The gripper reading when fully closed                                                      |
   | `cameras`        | `"'scene-cam wrist-cam'"`                               | The camera components, separated by a space and quoted. The first one sets the frame clock |
   | `policy`         | `act`                                                   | The policy type. `act` is the default, so this only makes the choice visible               |
   | `steps`          | `20000`                                                 | The number of training steps                                                               |
   | `extra`          | `"'--policy.chunk_size 20 --policy.n_action_steps 20'"` | Raw `lerobot-train` flags. These set a 2-second action chunk                               |

   <!-- TODO(dep): gripper_open/gripper_closed are on the unpushed gripper-normalize branch of viam-lerobot-training; merge and publish before this page publishes -->
   <!-- TODO(dep): xArm gripper open/closed native values (about 840 open, 2 closed) are unverified; confirm on hardware -->

   If your gripper reports different values, set `gripper_open` and `gripper_closed` to what it reports. Read them from a gripper `DoCommand` response while the gripper is open and closed. Without them, the script trains on the raw readings, and the controller in [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/) can't match them.

   Set `steps` yourself. Without it, LeRobot trains for 100,000 steps, several hours for this dataset. ACT's evaluation loss usually flattens well before 20,000 steps, and the script packages the checkpoint with the lowest evaluation loss, not the last one.

   `extra` shortens ACT's action chunk. ACT predicts a chunk of future actions at once, 100 by default. At 10 Hz, that's 10 seconds of motion, and in [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/) the controller runs nearly a whole chunk before it looks at the cameras again. A chunk of 20 actions is 2 seconds, so the arm reacts to what it sees every couple of seconds.

   <!-- TODO(dep): validate chunk_size 20 for ACT on hardware -->

   One more setting is optional. `image_size` downscales the images so the longest side is that many pixels, which makes the job faster. Without it, each camera keeps its own size.

## Submit the job with the CLI {#submit-the-job-with-the-cli}

You need the dataset ID from [Phase 4](/tutorials/xarm-act-stacking/review-and-build-a-dataset/), your organization ID, and the container ID. List the containers to find the ID of **LeRobot 02655292c slim-2**:

```sh {class="command-line" data-prompt="$"}
viam train containers list --org-id=<org-id>
```

Then submit the job. This needs CLI version 1.12.0 or later.

<!-- TODO(dep): pin the published script version -->

```sh {class="command-line" data-prompt="$"}
viam train submit custom from-registry --dataset-id=<dataset-id> \
  --org-id=<org-id> --model-name=xarm-stacking \
  --model-version=1 --version=<script-version> \
  --script-name=devrel:lerobot-training \
  --container-id=<container-id> \
  --args=arm=xarm,grippers=xarm-gripper,gripper_key=pos,gripper_open=840,gripper_closed=2,cameras="'scene-cam wrist-cam'",policy=act,steps=20000,extra="'--policy.chunk_size 20 --policy.n_action_steps 20'"
```

A few things to know:

- `--version` is the version of the training script, not of the model.
- Every `--model-version` must be new. To retrain, increase it.
- Viam splits `--args` on commas, so a value with a space needs its own quotes, as `cameras` and `extra` have. The script removes the inner quotes.
- The CLI refuses an `--args` value that contains `=`, so `extra` gives each `lerobot-train` flag and its value separated by a space: `--policy.chunk_size 20`, not `--policy.chunk_size=20`.
- The first camera in `cameras` sets the frame clock. Keep `scene-cam` first.
- The script rejects an argument it doesn't know, so a typo fails the job right away instead of being ignored.

## Watch it run {#watch-it-run}

Copy the job ID from the command's output, or find it in the app. In the [Viam app](https://app.viam.com), go to the **DATA** page, click the [**MODELS** tab](https://app.viam.com/models), and expand **Active Training**. Click a job ID to view its logs.

From the CLI, stream the logs:

```sh {class="command-line" data-prompt="$"}
viam train logs --job-id=<job-id>
```

The first lines say whether the job found a GPU. Then the script copies the images and converts the dataset, which takes a few minutes. After that, it logs the training loss every 100 steps and the evaluation loss every 1,000 steps.

For more on job status and logs, see [Monitor and debug](/train/custom-training-scripts/#monitor-and-debug).

## Take a break {#take-a-break}

The job takes about 30 to 45 minutes. You don't need to watch it. Viam emails you when it succeeds or fails. While you wait, read [Phase 6](/tutorials/xarm-act-stacking/deploy-the-policy/) to see how you deploy the model.

<!-- TODO(dep): measure the job time for 20000 ACT steps on the workshop dataset -->

## Read the loss charts {#read-the-loss-charts}

When the job finishes, open it from the **MODELS** tab. The job page charts the metrics from `model_metrics.json`. Two of them matter:

- `loss` is the training loss, on the episodes the policy trained on.
- `eval_loss` is the same loss on the 10 percent of episodes the policy never trained on.

A healthy run looks like this:

- Both curves fall, then flatten. The policy learned what it could from the data.
- `eval_loss` flattens a little above `loss`. If `eval_loss` turns back up while `loss` keeps falling, the policy is memorizing its training episodes. The packaged checkpoint is the one from before the rise, so the model is still usable.
- A `loss` that's flat from the start means a data problem. Check that the dataset holds enough sequences, and that the gripper value changes across an episode.

`train_metadata.json`, in the model version's files, records which step was packaged, the final losses, and how many episodes and frames were used.

{{< checkpoint >}}
The job shows **Completed**, and your registry has a new `xarm-stacking` model version.
{{< /checkpoint >}}

## If the job fails {#if-the-job-fails}

The script checks its inputs and stops with a clear message. The common failures:

- **Components not found in the export.** A name in `arm`, `grippers`, or `cameras` doesn't match any component in the dataset. The message lists the components the dataset has. Fix the argument and submit again with a new `--model-version`.
- **No numeric `pos` in the gripper's `DoCommand` output.** The dataset has no gripper readings, or `gripper_key` names the wrong field. Check the gripper's capture config from [Phase 3](/tutorials/xarm-act-stacking/record-demonstrations/), and record again if the readings are missing.
- **No convertible episodes.** The converter skipped every sequence. Every frame needs a reading from every component within 50 milliseconds, so this usually means one component was captured at a different rate. Check that every episode was captured at 10 Hz.
- **No GPU available.** The job logs a warning and trains on the CPU, which is far too slow. Cancel it, check that you chose the training container, and submit again.

{{< workshop-nav >}}
