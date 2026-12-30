---
title: "Composite models"
linkTitle: "Composite models"
weight: 21
type: "docs"
layout: "docs"
description: "How one model serves several resource APIs as a single device, and when a module should provide one."
capabilities: ["module-development"]
diataxis: explanation
date: "2026-11-23"
---

A composite model is one model that serves more than one resource API.
A device that is both a camera and a movement sensor can be a single composite: one config entry, one name, one running instance, reachable as a camera and as a movement sensor.

Without composites, a module author has two choices for a multi-capability device: pick one API and expose the rest through `DoCommand`, or ship one model per API and ask users to configure each one separately.
For a depth camera with a built-in IMU, the second choice means two config entries, such as `my-cam` (camera) and `my-cam-imu` (movement sensor), that both open the same USB device.
As a composite, it's one entry, `my-cam`, that serves both APIs.
This page explains how a composite behaves on a machine, which API handles shared methods, and when to build one.

## One model, several APIs {#one-model-several-apis}

A module registers a composite model under every API it serves.
A user adds it to a machine with one config entry, and the `api` in that entry can be any one of the model's APIs.
`viam-server` reads the full set from the module, so the entry doesn't list the others.

When the entry's `api` is a service API, the entry still takes a `frame`, set the same way as a component's.
The frame system uses it on `viam-server` v1.20.0 and later; earlier versions drop it from a service entry in the config the machine gets from Viam.

On the machine, the composite is one resource with one lifecycle.
`viam-server` constructs it once, reconfigures it once, and closes it once.
It advertises the resource once per API, under the same name:

```text
rdk:component:camera/combo
rdk:component:movement_sensor/combo
```

Because resource names are unique across a machine, clients use the shared name to tell that these entries are one device.

## How clients reach each API {#how-clients-reach-each-api}

In the Go and Python SDKs, each API's usual getter reaches a composite, with no changes to client code.
In Go, `camera.FromProvider(machine, "combo")` returns the camera, and `movementsensor.FromProvider(machine, "combo")` returns the movement sensor of the same device.

The Go SDK also has helpers for working with the device as one handle:

| Helper                                       | What it returns                                                                                                             |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `resource.NamedFromProvider(provider, name)` | The resource with that name, without naming an API. For a composite, one handle that serves every API.                      |
| `resource.APIsOf(res)`                       | The APIs the handle serves.                                                                                                 |
| `resource.AsType[T]`                         | Called on the handle, the part of it that serves the API with interface `T`, or a `TypeError` if it doesn't serve that API. |

Other SDKs don't have these helpers yet, and composite models can only be written in Go.

A module's constructor can call `resource.NamedFromProvider` on the `resource.Dependencies` it receives, if the module is built with RDK v1.22.0 or later.
For a composite dependency, it returns one handle over every API the resource depended on it under.

## Depend on a composite {#depend-on-a-composite}

Another resource can depend on a composite under any API the composite serves, not only the API in the composite's config entry.
For example, a resource's `Validate` can return `movementsensor.Named("combo").String()` for a composite configured under `rdk:component:camera`.

This needs `viam-server` v1.22.0 or later.
On earlier versions, the dependent resource isn't built, and the composite disappears from the machine with no error naming the cause.

## Which API handles shared methods {#which-api-handles-shared-methods}

A call through one API's client goes to the part that serves that API.
For example, `GetImages` on the composite's camera client goes to the camera part.

`DoCommand`, `Status`, and `Close` belong to every API, so every part has them.
Whether a composite is one struct or a base struct behind per-API facades, every part's `DoCommand` and `Status` are that one struct's methods.
A call reaches the same implementation whether it goes through an API's client or through the composite's own handle, such as the one `resource.NamedFromProvider` returns.
Don't define `DoCommand` or `Status` on a facade.
The handle sends these calls to the part for its canonical API, the API that sorts first alphabetically, so a facade's own version would answer some calls and not others.
The one exception is `rdk:service:mlmodel`, which always sorts last because its gRPC service has no `DoCommand` method, so it is never the canonical API on `viam-server` v1.22.0 and later.
For a model serving `rdk:component:camera` and `rdk:component:movement_sensor`, the canonical API is the camera.

The handle exposes only these shared methods, not any one API's own methods.
To call an API's own methods, get its part with that API's getter or `resource.AsType`.
Closing the handle closes each distinct part once.
Facades that embed one base struct each close that struct, so its `Close` must be idempotent.

Data capture tags each captured method with the API that owns it.
A method only one of the composite's APIs captures, such as `GetImages` on a camera, is tagged with that API, even if the resource's config entry names another of its APIs.
A method that several of its APIs capture, such as `DoCommand`, is tagged with the API in the resource's config entry, unless the capture config names a different one.
See [Capture from a composite](/data/capture-sync/capture-and-sync-data/#capture-from-a-composite).

## Why one resource instead of several {#why-one-resource-instead-of-several}

A multi-capability device usually has one connection and one set of state: a serial port, a USB handle, a calibration.
Separate models for each capability each open that connection, or they coordinate through a shared global inside the module.
Either way, each copy can be configured, restarted, and fail on its own, while the hardware can't.

A composite keeps one owner for that state.
The module builds one object, `viam-server` manages one lifecycle for it, and the user configures it once.
Separate models are still the right choice for some devices:

| The device                                                                                                        | Build                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Is one physical unit with one connection, such as a depth camera with a built-in IMU                              | A composite                                                                                                                                      |
| Has parts that users mount, move, or replace on their own, such as a mobile base and the lidar bolted to it       | Separate models in one module                                                                                                                    |
| Needs a separate frame for each capability, such as a camera offset from a sensor                                 | Separate models: a composite has one frame                                                                                                       |
| Has optional capabilities, such as a sensor board with a GPS receiver that many users don't connect an antenna to | Separate models: a composite always serves all of its APIs, so users without an antenna still get a movement sensor that can't report a position |
| Combines more than one kinematic API, such as an arm with a built-in gripper                                      | Separate models: a composite can serve at most one of the arm, gantry, and gripper APIs                                                          |

## What composites don't do {#what-composites-dont-do}

- **Serve more than one kinematic API.** The arm, gantry, and gripper APIs are kinematic: their resources have moving parts that the frame system models with [kinematics](/motion-planning/reference/kinematics/).
  These three are the only kinematic APIs.
  The frame system handles one kinematic part per resource, so a composite can include at most one of them.
  An arm with a built-in gripper is two models, an arm and a gripper.
  A model that registers more than one panics when the module starts.
- **Have a frame per API.** A composite has one frame in the frame system, set in its config entry, whichever of its APIs the entry uses.
- **Let users turn off one API.** Every config entry for the model serves all of its APIs, whether or not the user calls them.
- **Run on older `viam-server` versions.** Composites need `viam-server` v1.17.0 or later.

## What's next {#whats-next}

- [Build a composite model](/build-modules/build-a-composite-model/): register a Go model under several APIs and declare them in `meta.json`.
- [Write a driver module](/build-modules/write-a-driver-module/): build a single-API module first, if you haven't written one.
- [Module developer reference](/build-modules/module-reference/#metajson-schema): the `apis` field in `meta.json`.
