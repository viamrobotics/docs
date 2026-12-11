---
linkTitle: "Publish visuals from a module"
title: "Publish custom visuals from a module"
weight: 20
layout: "docs"
type: "docs"
description: "Implement a world state store service that pulls data from other resources, builds transforms with the draw library, and streams them to the 3D scene."
capabilities: ["scene-3d"]
diataxis: how-to
---

The 3D scene shows your frame system and configured geometry by default. To draw
anything else, a detected object, a planned path, a sensor's live readings as
shapes, you implement a **world state store service**. A module that implements
this service is a producer: it reads data from other resources, turns that data
into transforms, and streams them to the scene as they change.

This page covers when to implement the service, the methods to implement, how
to build transforms with the `draw` library, and the poll-and-update loop that
keeps the scene in sync. The pattern throughout is **pull**: the module depends
on the resources it visualizes and reads their data, rather than having those
resources push into it.

## When to implement a world state store service

Implement one when you want custom visuals in the 3D scene beyond the default
content. The scene already draws component frames and configured geometry on its
own. A module adds anything computed or sensed at runtime: a vision service's
detections, a sensor's obstacle readings, a motion plan's trajectory, or any
annotation specific to your application.

If your code already knows the shapes and only needs somewhere to put them, you
don't need a module: add them to the
[built-in world state store](/reference/services/world-state-store/) with
DoCommand. For how the store compares with frame geometry and `WorldState`, see
[Choose a place for an object's geometry](/motion-planning/obstacles/overview/#choose-a-place-for-an-objects-geometry).

## Implement the service methods

The world state store service exposes three read methods, which the 3D scene
calls to discover and follow your visuals:

- `ListUUIDs`: return the UUID of every transform you currently publish.
- `GetTransform`: return the transform for a given UUID.
- `StreamTransformChanges`: return a stream of change events so the scene
  follows additions, updates, and removals without re-fetching everything.

A typical implementation keeps the current transforms in a map keyed by UUID,
serves `ListUUIDs` and `GetTransform` from that map, and fans out change events
to subscribers from `StreamTransformChanges`. In the snippets below, `commonpb`
is `go.viam.com/api/common/v1` and `pb` is
`go.viam.com/api/service/worldstatestore/v1`.

{{% alert title="Implementing in Python" color="tip" %}}
The Python SDK also includes the service, in `viam.services.worldstatestore`: implement
the same three methods there. The `draw` helper library below is Go-only; a Python
module builds its `Transform` protos directly, with the
[geometry constructors](/visualization/reference/geometry-constructors/).
{{% /alert %}}

```go
func (s *visualizer) ListUUIDs(
    ctx context.Context, extra map[string]any,
) ([][]byte, error) {
    s.mu.RLock()
    defer s.mu.RUnlock()
    uuids := make([][]byte, 0, len(s.transforms))
    for id := range s.transforms {
        uuids = append(uuids, []byte(id))
    }
    return uuids, nil
}
```

`GetTransform` is a map lookup by UUID. `StreamTransformChanges` hands the caller a
stream backed by a fresh subscriber channel and removes the subscriber when that
stream ends. The poll loop pushes each change onto every subscriber through a
small `emit` helper:

```go
func (s *visualizer) GetTransform(
    ctx context.Context, uuid []byte, extra map[string]any,
) (*commonpb.Transform, error) {
    s.mu.RLock()
    defer s.mu.RUnlock()
    tf, ok := s.transforms[string(uuid)]
    if !ok {
        return nil, fmt.Errorf("no transform with uuid %s", uuid)
    }
    return tf, nil
}

func (s *visualizer) StreamTransformChanges(
    ctx context.Context, extra map[string]any,
) (*worldstatestore.TransformChangeStream, error) {
    // Size the buffer to hold at least the most changes one poll can emit.
    ch := make(chan worldstatestore.TransformChange, 256)
    s.mu.Lock()
    s.subscribers = append(s.subscribers, ch)
    s.mu.Unlock()
    // Forget the subscriber when its stream ends, such as when a client
    // closes the 3D SCENE tab.
    context.AfterFunc(ctx, func() { s.unsubscribe(ch) })
    return worldstatestore.NewTransformChangeStreamFromChannel(ctx, ch), nil
}

func (s *visualizer) unsubscribe(ch chan worldstatestore.TransformChange) {
    s.mu.Lock()
    defer s.mu.Unlock()
    for i, sub := range s.subscribers {
        if sub == ch {
            s.subscribers = append(s.subscribers[:i], s.subscribers[i+1:]...)
            return
        }
    }
}

// emit fans one change out to every stream subscriber. A subscriber whose
// buffer is full has fallen behind, so emit closes its channel, which ends
// its stream, instead of skipping the change.
func (s *visualizer) emit(
    tf *commonpb.Transform, kind pb.TransformChangeType, updated []string,
) {
    change := worldstatestore.TransformChange{
        ChangeType: kind, Transform: tf, UpdatedFields: updated,
    }
    s.mu.Lock()
    defer s.mu.Unlock()
    live := s.subscribers[:0]
    for _, ch := range s.subscribers {
        select {
        case ch <- change:
            live = append(live, ch)
        default:
            close(ch)
        }
    }
    s.subscribers = live
}
```

Never skip a change for a slow subscriber. A skipped change leaves that client's
visuals stale, with no error, until the next change to the same visual happens
to correct them. Ending the stream is safe: the 3D scene reopens it and reloads
every transform from `ListUUIDs` and `GetTransform`. Ending it often is
wasteful, though, so size each subscriber's buffer for your largest poll: a
first poll that adds more transforms than the buffer holds ends every stream it
reaches.

## Build transforms with the draw library

Rather than assembling `commonpb.Transform` protos by hand, use the `draw`
library from `github.com/viam-labs/motion-tools/draw`. You wrap a
`spatialmath.Geometry` with styling, then `Draw` it with an ID and pose to get a
`*commonpb.Transform`:

```go
import (
    "github.com/viam-labs/motion-tools/draw"
    "go.viam.com/rdk/spatialmath"
)

func buildTransform(o obstacle) (*commonpb.Transform, error) {
    // Build the box at the origin; WithPose below places it at the obstacle pose.
    box, err := spatialmath.NewBox(spatialmath.NewZeroPose(), o.Dims, o.ID)
    if err != nil {
        return nil, err
    }
    drawn, err := draw.NewDrawnGeometry(box, draw.WithGeometryColor(colorFor(o)))
    if err != nil {
        return nil, err
    }
    return drawn.Draw(o.ID, draw.WithID(o.ID), draw.WithPose(o.Pose))
}
```

The library produces standard `commonpb.Transform` values, the same type the
service methods return, so the transforms you build this way flow straight
through `ListUUIDs`, `GetTransform`, and `StreamTransformChanges` to the scene.

## Drive a poll-and-update loop

The module owns its update cadence. A ticker drives a loop that reads the
module's dependencies, builds the current set of transforms, diffs it against the
cached set, and emits one change event per difference:

```go
func (s *visualizer) pollLoop() {
    for range s.ticker.C {
        readings, err := s.sensor.Readings(s.ctx, nil)
        if err != nil {
            continue
        }
        next := buildTransforms(readings)

        // Diff next against s.last and emit one event per change.
        for id, tf := range next {
            if prev, ok := s.last[id]; !ok {
                s.emit(tf, pb.TransformChangeType_TRANSFORM_CHANGE_TYPE_ADDED, nil)
            } else if changed(prev, tf) {
                s.emit(tf, pb.TransformChangeType_TRANSFORM_CHANGE_TYPE_UPDATED, changedFields(prev, tf))
            }
        }
        for id, tf := range s.last {
            if _, ok := next[id]; !ok {
                s.emit(tf, pb.TransformChangeType_TRANSFORM_CHANGE_TYPE_REMOVED, nil)
            }
        }
        s.last = next
    }
}
```

Emitting added, updated, and removed events (with `UpdatedFields` on updates)
lets the scene apply incremental changes instead of re-rendering. The diff
against cached state is what turns a full snapshot each tick into a stream of
minimal updates.

## Pull from the resources you visualize

The module is the producer, and the resources it visualizes are its
dependencies. The 3D scene reads only the world state store service; the service
reads everything else. Data flows one way:

> dependency resources → world state store module (reads, builds transforms) → 3D scene

This is why the loop above calls `s.sensor.Readings(...)`: the sensor is a
dependency, and the module pulls from it. The same pattern visualizes any other
resource. A module whose primary job is something else (an arm, a sensor, a
planner) stays focused on that job. To visualize it, you write a separate world
state store module that takes that resource as a dependency and pulls from its
existing API:

- a sensor's `Readings`
- a component's geometry getters
- any resource's `DoCommand`

The visualized resource needs no changes and no awareness that it is being drawn.
The store depends on it, not the other way around.

Take the resource's name as a config attribute and return it from `Validate` as an implicit
dependency, the same way any other module declares what it needs. See
[Dependencies](/build-modules/dependencies/) for the full pattern.

```go
type Config struct {
    ObstacleSensor string `json:"obstacle_sensor"`
}

func (cfg Config) Validate(path string) ([]string, []string, error) {
    if cfg.ObstacleSensor == "" {
        return nil, nil,
            resource.NewConfigValidationFieldRequiredError(path, "obstacle_sensor")
    }
    // Returning the name here makes it an implicit dependency, so the module
    // starts after the sensor and follows it when the sensor is renamed.
    return []string{cfg.ObstacleSensor}, nil, nil
}

func newVisualizer(deps resource.Dependencies, conf resource.Config) (worldstatestore.Service, error) {
    cfg, err := resource.NativeConfig[Config](conf)
    if err != nil {
        return nil, err
    }
    obstacleSensor, err := sensor.FromProvider(deps, cfg.ObstacleSensor)
    if err != nil {
        return nil, fmt.Errorf("getting %s: %w", cfg.ObstacleSensor, err)
    }
    // The module depends on that sensor and pulls its readings on a loop.
    return startVisualizer(obstacleSensor), nil
}
```

## Add the service to your machine

The module registers a model against the world state store API, so you configure it like
any other modular service: add the module to your machine, then add a service with
`"api": "rdk:service:world_state_store"` and your model. Name the resources the module
pulls from in its attributes; because `Validate` returns them as implicit dependencies,
you do not also need a `depends_on` list:

```json
"services": [
  {
    "name": "visualizer",
    "api": "rdk:service:world_state_store",
    "model": "<namespace>:<module-name>:<model-name>",
    "attributes": {
      "obstacle_sensor": "obstacle-sensor"
    }
  }
]
```

Once the machine is online with the service running, the **3D SCENE** tab discovers the
service and streams its transforms. For packaging and deploying the module itself, see
[Build modules](/build-modules/).

## What's next

- [Implementing WorldStateStoreService](https://viamrobotics.github.io/visualization/guides/worldstatestore/):
  the upstream guide this pattern follows, with a
  [complete runnable module](https://github.com/viam-labs/motion-tools/tree/main/docs/examples/worldstatestore).
- [Visuals and collisions](/visualization/visuals-and-collisions/):
  what a transform contains, and which geometry the planner collision-checks.
- [Viam Visualization](/visualization/viam-visualization/):
  preview the same visuals from a script with the standalone visualizer.
- [Transform metadata](/visualization/reference/transform-metadata/):
  the styling keys the scene reads and their wire formats.
- [Frame system](/motion-planning/frame-system/): position the transforms you
  publish.
