---
title: "Video service API"
linkTitle: "Video"
weight: 95
type: "docs"
tags: ["video", "services", "camera"]
description: "Retrieve recorded video for a time range from a video service that stores a camera's footage on a machine."
capabilities: ["sdks", "hw-camera"]
diataxis: reference
icon: true
images: ["/icons/components/generic.svg"]
date: "2026-12-28"
# updated: ""  # When the content was last entirely checked
---

The video service API (`rdk:service:video`) lets a client retrieve recorded video from a machine for a given time range.
A video service records a camera's footage to the machine's local disk, and `GetVideo` streams back the stored video between a start time and an end time.
Video stays on the machine until a client asks for it, so you can keep recent footage on hand without syncing all of it to the cloud.

To watch a camera live, use the camera's video stream instead, from the **CONTROL** tab or the [camera API](/reference/apis/components/camera/).

## Models

`viam-server` does not include a video service that records video.
The [`viam:viamrtsp`](https://app.viam.com/module/viam/viamrtsp) module's `viam:viamrtsp:video-service` model records a camera to a rolling buffer on disk.
It records the module's own RTSP cameras, and any other camera that returns JPEG images, such as a [webcam](/reference/components/camera/webcam/) with its `format` set to `MJPEG`.
You set the buffer's maximum size in gigabytes, and the model deletes the oldest video when the buffer is full.
How many hours of video that holds depends on the camera's resolution and bitrate.
The model stores video in 30-second segments, so the stored video may not include the most recent 30 seconds.
The model's `DoCommand` can also save a clip to a folder that the [data manager](/data/capture-sync/) syncs, so you can upload only the clips you need.

A minimal configuration names the camera to record and the buffer size:

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "video-1",
  "api": "rdk:service:video",
  "model": "viam:viamrtsp:video-service",
  "attributes": {
    "camera": "my-camera",
    "storage": {
      "size_gb": 10
    }
  }
}
```

See the module's README on its registry page for its other configuration attributes and its commands.

{{< alert title="Note" color="note" >}}
The `viam:viamrtsp:video-service` model ignores the `video_codec` argument to `GetVideo` and chooses the codec itself.
It supports the `mp4` and `fmp4` containers, and uses `mp4` if you don't set one.
{{< /alert >}}

To test client code without a camera, configure the built-in `fake` model.
Its `GetVideo` sends six chunks of placeholder bytes, not playable video, and its `DoCommand` returns the command it receives:

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "video-1",
  "api": "rdk:service:video",
  "model": "rdk:builtin:fake",
  "attributes": {}
}
```

The video service supports the following methods:

{{< readfile "/static/include/services/apis/generated/video-table.md" >}}

## API

{{< readfile "/static/include/services/apis/generated/video.md" >}}
