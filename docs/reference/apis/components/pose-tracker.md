---
title: "Pose tracker API"
linkTitle: "Pose tracker"
weight: 145
type: "docs"
description: "Get the poses of the bodies a pose tracker component tracks, such as AprilTags, calibration boards, or grasp candidates."
capabilities: ["hw-sensing", "frame-system", "sdks"]
diataxis: reference
icon: true
date: "2026-11-30"
# updated: ""  # When the content was last entirely checked
---

The pose tracker API allows you to get the poses of the bodies that a pose tracker component tracks.

A _body_ is any named thing that a pose tracker reports a pose for.
What counts as a body depends on the model: an AprilTag, a calibration board, a tracked controller, or a candidate grasp for an object.
For example, the `viam:apriltag:pose_tracker` model names each body by its tag ID, such as `"0"` or `"7"`.

Each pose is a `PoseInFrame`: a position and orientation, plus the name of the [reference frame](/reference/services/frame-system/) the pose is relative to.
Each model chooses that frame.
For example, `viam:apriltag:pose_tracker` reports poses in the frame of its camera, and `viam-labs:grasp-pose:top-down` reports poses in the world frame.

## Pose tracker models

The following public models in the [Viam registry](https://app.viam.com/registry) implement the pose tracker API:

<!-- prettier-ignore -->
| Model | Bodies |
| ----- | ------ |
| [`viam:apriltag:pose_tracker`](https://app.viam.com/module/viam/apriltag) | AprilTags a camera sees |
| [`viam:camera-calibration:charuco`](https://app.viam.com/module/viam/camera-calibration) | A ChArUco calibration board |
| [`viam:opencv:charuco`](https://app.viam.com/module/viam/opencv) | A ChArUco calibration board |
| [`viam:opencv:chessboard`](https://app.viam.com/module/viam/opencv) | A chessboard calibration pattern |
| [`viam-labs:grasp-pose:top-down`](https://app.viam.com/module/viam-labs/grasp-pose) | Ranked top-down grasp poses for the objects a vision service detects |
| [`viam-labs:teach-frames:pose-tracker`](https://app.viam.com/module/viam-labs/teach-frames) | Workcell frames you teach by moving an arm |

## Methods

The pose tracker component supports the following methods:

{{< readfile "/static/include/components/apis/generated/pose_tracker-table.md" >}}

## API

{{< readfile "/static/include/components/apis/generated/pose_tracker.md" >}}
