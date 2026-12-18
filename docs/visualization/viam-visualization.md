---
linkTitle: "Viam Visualization"
title: "Viam Visualization"
weight: 30
layout: "docs"
type: "docs"
description: "Run the standalone Viam Visualization app locally and push geometries, point clouds, and frame systems to it from a Go client."
capabilities: ["scene-3d"]
diataxis: explanation
aliases:
  - /visualization/drawing-library/
---

Viam Visualization is a standalone 3D visualizer for monitoring, testing, and debugging
spatial data: you start it locally and push visuals to it from your own Go code while
you develop. It renders the same entities the in-app **3D SCENE** tab renders, built
with the same `draw` library, so the visuals you construct work in either place.

This page covers running the app, pushing visuals from a Go client, and saving scenes
as snapshots.

## Viam Visualization versus the 3D scene tab

The two render 3D visuals, but they are different tools for different moments:

- The **3D SCENE tab** lives in the Viam app and renders a configured machine:
  its frames, geometry, point clouds, and the custom visuals published to its
  world state store service. It is the in-app view of a machine.
- **Viam Visualization** is a standalone visualizer you run on your own machine and push
  to from a client. It is for previewing and debugging spatial data while you
  develop, without deploying a module or opening the Viam app.

Reach for the 3D scene tab to inspect a running machine; reach for Viam
Visualization to iterate on spatial data from a script or test.

## Run the app

The quickest way to run Viam Visualization is the Viam Visualizer desktop app.
Download it for your platform from the
[visualization releases page](https://github.com/viamrobotics/visualization/releases):

- macOS: the `.dmg` (or the `.app.tar.gz`) for Apple silicon (`aarch64`) or Intel (`x86_64`).
  From v4.9.0, the app is signed and notarized, so macOS opens it without a warning.
  Releases before v4.9.0 aren't notarized: macOS blocks them on first launch until you allow them under **System Settings** > **Privacy & Security** > **Open Anyway**.
- Linux (x86_64): the `.AppImage` or the `.deb`.
- Windows (x86_64): the `-setup.exe` installer, or the portable `.exe`, which runs without installing.

The app bundles the Go draw server and starts it on port `3030`, the port the Go client targets by default, so nothing else needs to be running.
If another process already holds port `3030`, the app picks a free port instead and prints it when you launch it from a terminal.
Set the `DRAW_SERVICE_PORT` environment variable to that port in the shell that runs your Go code, so the client draws into the app.

The macOS app, the Windows installer, the AppImage, and the `.deb` update themselves in the background when a new release is published.
Updating the `.deb` asks for an administrator password.
To turn updates off, set the `VIAM_VISUALIZER_NO_AUTO_UPDATE` environment variable before you start the app.
The portable Windows `.exe` doesn't update itself: download the new release instead.
A macOS app older than v4.9.0 doesn't update itself either: download v4.9.0 or later once, and it updates itself from then on.

To change the visualizer itself, run it from source instead: in the
[motion-tools repository](https://github.com/viam-labs/motion-tools), run
`make setup` once, then `make up` to start the app at `http://localhost:5173`. It
renders in your browser. For prerequisites and incremental-rebuild details, see the
[Running locally guide](https://viamrobotics.github.io/visualization/guides/local-usage/).

To try the visualizer before installing anything, open the hosted
[playground](https://viamrobotics.github.io/visualization/playground/snapshot), which
renders a sample scene snapshot in your browser.

## Push visuals from a Go client

With the app running, push visuals to it with the client API from
`github.com/viam-labs/motion-tools/client/api`. Reusing an entity ID updates that
visual in place, so an iterating script animates state instead of piling up duplicates;
a new or empty ID adds another entity:

```go
import (
    "github.com/viam-labs/motion-tools/client/api"
    "github.com/viam-labs/motion-tools/draw"
)

// Reuse an ID to update that visual in place; change or omit it to add another.
_, err := api.DrawGeometry(api.DrawGeometryOptions{
    ID:       "obstacle-1",
    Geometry: box,
    Color:    draw.NewColor(draw.WithName("red")),
})
```

The client API has a call per data kind: geometries, point clouds, lines, NURBS, GLTF
models, single frames, and whole frame systems. Beyond plain shapes, the `draw` package
supplies the primitives you push, arrows for directions and normals, lines for paths,
points for sampled data, and styling options for each:

```go
import "github.com/viam-labs/motion-tools/draw"

shape := draw.NewShape(center, "approach", draw.WithArrows(arrows))
```

This lets you preview spatial data, a point cloud, a set of detections, a planned
path, straight from a script or test. For every call and option, see the generated
[client API reference](https://viamrobotics.github.io/visualization/api/client-api/).

## Connect to a live machine

The visualizer can also connect to a Viam machine and render its frame system, arms, and
cameras, the way the in-app **3D SCENE** tab does.

To open the desktop app on a machine, use the [Viam CLI](/cli/) v1.19.0 or later.
Launched on its own, the app runs without a machine.

```sh {class="command-line" data-prompt="$"}
viam login
viam machines part visualize --part <part-id>
```

The first run downloads the app for your platform into <file>~/.viam/visualizer/</file>,
checks it against the release checksums, and opens it connected to that part with your CLI
login. Later runs reuse it. The command stays in the foreground while the app is open, and
<kbd>Ctrl+C</kbd> closes the app. Add `--update` to install a newer release first, or
`--app-version <version>` to run a specific one. Linux and Windows on arm64 have no build.

When you run the visualizer from source, run `make up`, open the machine config
panel (lower right), and click **Log in with Viam**. After you approve the login in your
browser, the panel lists the machines in your organizations, and you pick one.

To connect without logging in, put the machine's credentials in a <file>.env.local</file>
file at the repository root before you run `make up`, then pick the machine under
**Manual configs** in the same panel. For the credential format, see the
[Running locally guide](https://viamrobotics.github.io/visualization/guides/local-usage/#connecting-to-a-viam-machine).

## Save and load scene snapshots

A snapshot captures a scene as a JSON file you can share, commit as a test fixture, or
reload later. Build one in Go with the `draw` package, then drag the file onto either
viewer's viewport to load it:

```go
import "github.com/viam-labs/motion-tools/draw"

snapshot := draw.NewSnapshot(
    draw.WithSceneCamera(camera), // where the scene camera starts
    draw.WithGrid(true),
)
if _, err := snapshot.DrawGeometry(draw.DrawGeometryOptions{
    Geometry: box,
    Pose:     boxPose,
    Parent:   "world",
    Color:    draw.ColorFromName("dodgerblue"),
}); err != nil {
    return err
}
data, err := snapshot.MarshalJSON()
```

Name the output file with a `visualization_snapshot` prefix, for example
<file>visualization_snapshot_grasp_test.json</file>: the drag-and-drop loader accepts
only files that match that prefix.

## Export a scene for simulation

Viam Visualization, and the **3D SCENE** tab in the Viam app, can export the current scene
as URDF and MJCF, so you can load it into a simulator such as Gazebo, Isaac Sim, or MuJoCo.
Export it from the toolbar. The browser downloads <file>scene-urdf-mjcf.zip</file>, which
contains:

- <file>urdf/</file>: <file>scene.urdf</file>, its meshes, and a <file>model.config</file>
  that lets Gazebo load the folder as a model.
- <file>mjcf/</file>: <file>scene.xml</file> and its meshes, for MuJoCo.
- <file>export-notes.txt</file>: everything the export left out or approximated.

Each folder holds its own meshes, so you can move either one on its own. The export
includes what the scene draws, with arms articulated from their kinematics and joints set to
their current positions. URDF and MJCF have no way to describe point clouds, lines, or
arrows, so the export leaves those out, along with hidden objects. Read
<file>export-notes.txt</file> for anything else, such as components with
Denavit-Hartenberg kinematics, whose links the export welds in place.

## How updates reach the browser

The app runs a **draw service** that the client API calls. Each push becomes an
`AddEntity`, `UpdateEntity`, or `RemoveEntity` operation, and the service fans that
single change out over a `StreamEntity` stream the browser subscribes to. The browser
applies the one change instead of re-rendering the scene. This is the same add,
update, and remove model the world state store service uses to feed the in-app 3D
scene, so a busy scene stays in sync as your data changes.

## What's next

- [Publish visuals from a module](/visualization/publish-visuals-from-a-module/):
  use the same `draw` library to serve transforms to the in-app 3D scene.
- [Transform metadata](/visualization/reference/transform-metadata/):
  the styling attributes behind colors, opacity, and visibility.
- [Visuals and collisions](/visualization/visuals-and-collisions/):
  what a transform contains and how the scene renders it.
