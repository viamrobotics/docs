---
linkTitle: "Camera"
title: "Add a camera"
weight: 25
layout: "docs"
type: "docs"
description: "Add and configure a camera component, verify the feed, and capture an image programmatically."
capabilities: ["hw-camera"]
diataxis: how-to
date: "2025-01-30"
aliases:
  - /operate/reference/components/camera/
  - /build/foundation/add-a-camera/
  - /foundation/add-a-camera/
  - /hardware-components/add-a-camera/
  - /hardware/add-a-camera/
  - /hardware/components/add-a-camera/
---

Add a camera to your machine's configuration so you can capture images and video from the Viam app and from code.

## Concepts

The camera API gives you `GetImages` (capture frames), `GetPointCloud` (depth data), and stream access regardless of the underlying hardware.

### Built-in models

- [**webcam**](/reference/components/camera/webcam/): USB cameras and built-in laptop cameras on Linux, macOS, and Windows. Auto-detects available devices.
- [**ffmpeg**](/reference/components/camera/ffmpeg/): a camera device, video file, or stream that `ffmpeg` can read. For RTSP IP cameras, prefer the `viam:viamrtsp` registry module listed under Registry modules.
- [**transform**](/reference/components/camera/transform/): applies transformations (crop, resize, rotate, overlay) to another camera's output.
- [**fake**](/reference/components/camera/fake/): a camera model for testing.
- [**image_file**](/reference/components/camera/image-file/): serves color or depth image frames from a file path.

For Micro-RDK, see [Micro-RDK camera models](/reference/components/camera/micro-rdk/).

### Registry modules

Viam-maintained camera modules:

| Module                                                         | Cameras supported                                                                       |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| [`viam:viamrtsp`](https://app.viam.com/module/viam/viamrtsp)   | RTSP IP cameras (autodetect, H.264, H.265, MJPEG, MPEG-4) plus ONVIF and UPnP discovery |
| [`viam:realsense`](https://app.viam.com/module/viam/realsense) | Intel RealSense depth cameras                                                           |
| [`viam:orbbec`](https://app.viam.com/module/viam/orbbec)       | Orbbec 3D cameras                                                                       |
| [`viam:csi-cam`](https://app.viam.com/module/viam/csi-cam)     | CSI cameras on Raspberry Pi and NVIDIA Jetson                                           |
| [`viam:rplidar`](https://app.viam.com/module/viam/rplidar)     | RPLidar 2D lidar (exposed as a point-cloud camera)                                      |

For cameras not covered above, search for `camera` in the [Viam registry](https://app.viam.com/registry).

## Steps

### 1. Open your machine in the Viam app

Go to [app.viam.com](https://app.viam.com) and navigate to your machine.
Confirm it shows as **Live** in the upper left.
If it shows as offline, verify that `viam-server` is running on your machine.

### 2. Add a camera component

1. Click the **+** button.
2. Select **Blocks**.
3. Search for the model that matches your camera:
   - For a USB webcam or built-in laptop camera, search for **webcam**.
   - For an IP camera that supports RTSP, search for **rtsp** and pick one of the `viam:viamrtsp` models (`rtsp` autodetects codec; specific codecs like `rtsp-h264` or `rtsp-h265` are also available).
   - For an Intel RealSense depth camera, search for **realsense**.
4. Name your camera (this guide uses `my-camera`) and click **Add to machine**.

{{< alert title="Finding your camera" color="tip" >}}

For network cameras you can't locate manually, use a discovery module to find them for you: `viam:viamrtsp` supports ONVIF and UPnP discovery for RTSP cameras, and vendor-specific modules like `viam:realsense` and `viam:orbbec` discover their own cameras over USB.

{{< /alert >}}

### 3. Configure camera attributes

After creating the component, you'll see its configuration panel.

**For a USB webcam (`webcam` model):**

Most USB webcams work with no additional configuration.
If you have multiple cameras connected, specify which one to use:

```json
{
  "video_path": "video0"
}
```

To find available video devices on Linux:

```bash
ls /dev/video*
```

On any platform, you can use the `find-webcams` discovery service to find video paths and generate a working configuration.
Identical cameras get different names, and on Windows the service sets up the built-in `webcam` model with MJPEG configurations.
See [Find a video path using a discovery service](/reference/components/camera/webcam/#find-a-video-path-using-a-discovery-service).

You can also set resolution and frame rate:

```json
{
  "width_px": 640,
  "height_px": 480,
  "frame_rate": 30
}
```

**For an Intel RealSense camera (`realsense` module):**

```json
{
  "sensors": ["color", "depth"],
  "align_color_depth": true
}
```

List `color` and `depth` in `sensors` to get both image types from `GetImages`.
With both sensors listed, set `align_color_depth` to `true` to align the depth image to the color image.
Point clouds from `GetPointCloud` line up with the color image whether or not you set `align_color_depth`.

Recent versions of the module recover on their own when frames go stale or a camera drops off the USB bus, so update to the latest module version.
See the [RealSense module README](https://github.com/viam-modules/viam-camera-realsense) for all attributes.

### 4. Configure a frame (recommended)

If you plan to use motion planning, computer vision with spatial context, or pose queries that include the camera, add a frame to define where the camera sits in your workspace.

**Wrist-mounted on an arm.**
Set `parent` to the arm's name so the camera's pose tracks the end effector as the arm moves.
The translation offsets the camera's optical center from the arm's flange; measure your physical mount.

```json
{
  "frame": {
    "parent": "my-arm",
    "translation": { "x": 0, "y": 0, "z": 0 },
    "orientation": {
      "type": "ov_degrees",
      "value": { "x": 0, "y": 0, "z": 1, "th": 0 }
    }
  }
}
```

**Fixed in the workspace.**
Set `parent` to `"world"` with the absolute position of the camera's mounting point.

**Mounted on a mobile base.**
Set `parent` to the base's name. The camera's pose is a static offset from the base's mounting frame.
Unlike an arm (whose kinematics update the tip frame live from joint positions), a base's frame does not automatically track the robot's position as it drives; live world-space tracking requires a movement sensor or odometry that updates the base's frame.

If the camera lives on a separate machine from the main compute (for example, an end-effector Raspberry Pi that exposes the camera as a remote), see [Frames across machines](/hardware/multi-machine/cross-machine-frames/).

See [Frame System](/motion-planning/frame-system/) for the full frame configuration reference.

### 5. Save the configuration

Click **Save** in the upper right of the configuration panel.

When you save, `viam-server` automatically reloads the configuration and initializes the new component.
You do not need to restart anything.

### 6. Test the camera

Camera components have a built-in **Test** section on their configuration card in the **CONFIGURE** tab.
The Test section uses the exact same APIs your code will use, so if the camera works here, it will work in your programs.
Its controls work only while the machine part is online.

1. Find your camera component in the configuration view.
2. Expand the **Test** section at the bottom of the component panel.
3. Open the refresh-interval dropdown and select **Live** to see a live video feed from the camera.
4. Click **Screenshot** to download a single frame, or click **Add to dataset** to save the current frame to a dataset.

You should see a live feed from the camera.

The panel in the Test section is headed **GetImages** because it shows what the camera returns from `GetImages`, the same call your code makes.
The refresh-interval dropdown sets how often the panel calls `GetImages`: **Refresh every second** (the default), **Refresh every 5 seconds**, or **Manual refresh**.
**Live** shows the camera's video stream instead of calling `GetImages` repeatedly.
With **Manual refresh**, each click of the refresh button next to the dropdown makes one `GetImages` call; with any other option, that button pauses the panel by switching to **Manual refresh**.
When the dropdown isn't set to **Live** and the camera returns images from named sources, such as `color` and `depth`, the **Source** dropdown picks which one to show.
None of these controls change the camera's configuration.

## Try it

Capture an image from your camera programmatically.

To get the credentials for the code below, go to your machine's page in the Viam app, click the **CONNECT** tab, and select **API keys**.
Copy the **Key** and **ID**.
Then click the **CONFIGURE** tab, and click **Details**, and copy the **Remote address**.

When you run the code below, it saves an image file to your current directory. Check that the image shows what the camera sees.
{{< tabs >}}
{{% tab name="Python" %}}

Install the SDK if you haven't already:

Install the Viam Python SDK in a virtual environment by following [Install the Python SDK](/reference/sdks/python/python-venv/).

Save this as `camera_test.py`:

```python
import asyncio
from io import BytesIO
from PIL import Image as PILImage
from viam.robot.client import RobotClient
from viam.components.camera import Camera


async def main():
    opts = RobotClient.Options.with_api_key(
        api_key="YOUR-API-KEY",
        api_key_id="YOUR-API-KEY-ID"
    )
    robot = await RobotClient.at_address("YOUR-MACHINE-ADDRESS", opts)

    camera = Camera.from_robot(robot, "my-camera")
    images, metadata = await camera.get_images()
    image = PILImage.open(BytesIO(images[0].data))
    image.save("test-capture.png")
    print(f"Captured {image.size[0]}x{image.size[1]} image")

    await robot.close()

if __name__ == "__main__":
    asyncio.run(main())
```

Run it:

```bash
python camera_test.py
```

You should see output like:

```text
Captured 640x480 image
```

And a file called `test-capture.png` in your current directory.

{{% /tab %}}
{{% tab name="Go" %}}

Initialize a Go module and install the SDK if you haven't already:

```bash
mkdir camera-test && cd camera-test
go mod init camera-test
go get go.viam.com/rdk
```

Save this as `main.go`:

```go
package main

import (
    "context"
    "fmt"
    "image/png"
    "os"

    "go.viam.com/rdk/components/camera"
    "go.viam.com/rdk/logging"
    "go.viam.com/rdk/robot/client"
)

func main() {
    ctx := context.Background()
    logger := logging.NewLogger("camera-test")

    robot, err := client.New(ctx, "YOUR-MACHINE-ADDRESS", logger,
        client.WithDialOptions(client.WithEntityCredentials(
            "YOUR-API-KEY-ID",
            client.Credentials{
                Type:    client.CredentialsTypeAPIKey,
                Payload: "YOUR-API-KEY",
            })),
    )
    if err != nil {
        logger.Fatal(err)
    }
    defer robot.Close(ctx)

    cam, err := camera.FromProvider(robot, "my-camera")
    if err != nil {
        logger.Fatal(err)
    }

    img, _, err := cam.Images(ctx, nil, nil)
    if err != nil {
        logger.Fatal(err)
    }

    f, err := os.Create("test-capture.png")
    if err != nil {
        logger.Fatal(err)
    }
    defer f.Close()

    image, err := img[0].Image(ctx)
    if err != nil {
        logger.Fatal(err)
    }

    if err := png.Encode(f, image); err != nil {
        logger.Fatal(err)
    }

    fmt.Printf("Captured image and saved to test-capture.png\n")
}
```

Run it:

```bash
go run main.go
```

{{% /tab %}}
{{< /tabs >}}

## Troubleshooting

{{< expand "Camera not appearing as a component option" >}}

- Confirm your machine is **Live** in the Viam app.
- Refresh the page and try again.

{{< /expand >}}

{{< expand "Test panel shows no image or a black frame" >}}

- **USB webcam:** Check the physical connection. Unplug and replug the camera. On Linux, verify the device exists with `ls /dev/video*`.
- **Raspberry Pi camera module:** Ensure the ribbon cable is fully seated and the camera is enabled in `raspi-config`.
- **`video_path` wrong:** If you have multiple cameras, the default device may not be the one you expect. Try different `video_path` values (`video0`, `video1`, etc.).

{{< /expand >}}

{{< expand "\"Failed to find the best driver\" or driver errors" >}}

- On Linux, install required video drivers: `sudo apt install v4l-utils`.
- On macOS, grant camera permissions to the terminal application running `viam-server`.

{{< /expand >}}

{{< expand "Code connects but get_images fails" >}}

- Verify the camera name in your code matches the name in the Viam app exactly (names are case-sensitive).
- Check that the camera test panel works in the Viam app first. If it doesn't work there, the issue is with the camera configuration, not your code.
- Ensure `viam-server` is still running and the machine is online.

{{< /expand >}}

{{< expand "CONTROL tab shows \"no stream for\"" >}}

On `viam-server` versions before v1.15.0, a camera that was ready while the machine was starting up, or one you added while the machine was running, could fail to stream on the **CONTROL** tab with `no stream for`.
Update `viam-server` to v1.15.0 or later.

{{< /expand >}}

{{< expand "RealSense camera stops returning frames" >}}

Update the RealSense module to the latest version.
Recent versions restart the camera pipeline when frames go stale and reattach a camera that drops off the USB bus.
If the problem repeats, check the machine's logs for the USB connection diagnostics the module writes at startup.
A bad cable or port shows up there.

{{< /expand >}}

{{< expand "Image is very dark or overexposed" >}}

- Some cameras need a few seconds to adjust exposure after starting. Try adding a short delay before capturing, or capture and discard a few frames first.
- Check if the camera has a physical lens cap or privacy shutter.

{{< /expand >}}

{{< expand "No visible live video feed" >}}

Restart `viam-server`:

1. Navigate to your machine's page.
1. Select the part status dropdown to the right of your machine's name on the top of the page.
1. If you installed `viam-server` with `viam-agent` you will see a **Restart** button. Click it.
   Both `viam-server` and `viam-agent` will restart.

   The **Restart** button only appears when the part is online and running `viam-agent`, and you have permission to edit the machine.
   If you do not see it, or if restarting does not resolve the issue, ssh into the machine and stop and restart `viam-server` manually.

If this doesn't work, you can reboot your machine by running the following command on the machine:

```sh {class="command-line" data-prompt="$"}
sudo reboot
```

{{< /expand >}}

{{< expand "Images are dim on start up when capturing data" >}}

If you are capturing camera data, it can happen that the camera captures and syncs discolored or dark images upon start up. The camera typically stabilizes after a short warm-up period.

{{< /expand >}}

{{< expand "High CPU usage" >}}

Camera streams use a significant amount of CPU resources. The more CPU resources a device has, the more camera streams you can run simultaneously. If your device doesn't have enough CPU resources to support your use case, try lowering the image resolution to decrease the CPU load of the camera streams.

{{< /expand >}}

## Camera calibration

If you are using a camera with the motion service for arm movement or pick-and-place, you may need to calibrate it. Calibration computes the camera's intrinsic and distortion parameters so the motion service can project 2D image coordinates into 3D workspace coordinates accurately. See [Calibrate a camera for motion planning](/motion-planning/frame-system/camera-calibration/).

## Related

- [Camera API reference](/reference/apis/components/camera/): full method documentation.
- [Capture and Sync Data](/data/capture-sync/capture-and-sync-data/): configure your camera to automatically capture images and sync them to the cloud.
- [Add Computer Vision](/vision/configure/): run ML models on your camera feed to detect or classify objects.
