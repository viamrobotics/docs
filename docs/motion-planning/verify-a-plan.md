---
linkTitle: "Verify a plan before running it"
title: "Verify a motion plan without executing it"
weight: 82
layout: "docs"
type: "docs"
description: "Use armplanning.PlanMotion to compute and inspect a trajectory before the arm moves, and learn how to get the same plan over the motion service API."
capabilities: ["motion-planning"]
diataxis: how-to
---

Before an arm moves, you often want to know whether the motion is even possible:
whether a goal is reachable, whether a path exists around the obstacles you have
declared, or what trajectory the planner would produce. Running a `Move` to find out
makes the arm move, which is slow and, on real hardware, risky. Planning without
executing answers those questions first, then leaves it to you whether to run the result.

`armplanning.PlanMotion` runs the same planner the motion service uses, but
returns the `Plan` instead of moving the arm. This page shows how to compute and
inspect a plan in process, and shows how to get the same plan over the
motion service API from a remote client.

## When to plan without executing

- **Preview a motion.** Inspect the trajectory the planner produces before
  committing the arm to it.
- **Check feasibility.** Confirm a goal is reachable and a collision-free path
  exists, without driving the arm into a failed attempt.
- **Validate from a hypothetical state.** Plan from a start configuration other
  than the arm's current one, to test reachability before you move there.

## PlanMotion compared to Move

`Move` and `PlanMotion` share the planner, but differ in what they do with the
result and where they run:

- `Move` is a motion service API call. It plans, then executes, moving the arm.
- `PlanMotion` is an in-process Go function. It plans and returns the trajectory.
  Nothing moves until you run the result yourself.

## Assemble a PlanRequest

To use `PlanMotion` you build a `PlanRequest`. It carries the frame system, the start
state, and one or more goals, plus optional obstacles as a world state. Build the
frame system from the running machine, set the start state to the configuration
you want to plan from, and give the goal as a pose for a named frame.

```go
import (
    "github.com/golang/geo/r3"
    "go.viam.com/rdk/components/arm"
    "go.viam.com/rdk/motionplan"
    "go.viam.com/rdk/motionplan/armplanning"
    "go.viam.com/rdk/referenceframe"
    "go.viam.com/rdk/spatialmath"
)

// Get the frame system config from the running machine.
fsCfg, err := machine.FrameSystemConfig(ctx)
if err != nil {
    logger.Fatal(err)
}

// Create a frame system from the config.
fs, err := referenceframe.NewFrameSystem("robot", fsCfg.Parts, nil)
if err != nil {
    logger.Fatal(err)
}

// Read the arm's current joints so the plan starts from where the arm is now.
// JointPositions returns []referenceframe.Input, the same type a start
// configuration holds. The second argument, extra, passes optional
// driver-specific parameters to the component; nil means none.
myArm, err := arm.FromRobot(machine, "my-arm")
if err != nil {
    logger.Fatal(err)
}
current, err := myArm.JointPositions(ctx, nil)
if err != nil {
    logger.Fatal(err)
}

// Plan from that start configuration. Supply any joint values instead to test
// a hypothetical start without moving the arm.
startState := armplanning.NewPlanState(nil, referenceframe.FrameSystemInputs{
    "my-arm": current,
})

// Goal: place the gripper frame at a pose in the world frame.
goal := armplanning.NewPlanState(referenceframe.FrameSystemPoses{
    "my-gripper": referenceframe.NewPoseInFrame("world",
        spatialmath.NewPose(
            r3.Vector{X: 400, Y: 0, Z: 300},
            &spatialmath.OrientationVectorDegrees{OZ: -1},
        )),
}, nil)

// Set a max timeout so the plan fails quickly if it can't find a solution.
opts := armplanning.NewBasicPlannerOptions()
opts.Timeout = 15 // The default planner timeout is 300 seconds.

plan, _, err := armplanning.PlanMotion(ctx, logger, &armplanning.PlanRequest{
    FrameSystem:    fs,
    StartState:     startState,
    Goals:          []*armplanning.PlanState{goal},
    PlannerOptions: opts,
})
```

### Hold a frame still

When a frame system has more than one moving component, the planner can move any of them to reach the goal.
To keep one in place, for example a gantry that carries the arm, add a frozen frame constraint for it (RDK v1.19.0 and later).
The frame stays where the start state puts it, so the start state must include the frame's configuration:

```go
// Add the gantry's current inputs to the start state.
// Also import "go.viam.com/rdk/components/gantry".
myGantry, err := gantry.FromProvider(machine, "my-gantry")
if err != nil {
    logger.Fatal(err)
}
gantryInputs, err := myGantry.CurrentInputs(ctx)
if err != nil {
    logger.Fatal(err)
}
startState = armplanning.NewPlanState(nil, referenceframe.FrameSystemInputs{
    "my-arm":    current,
    "my-gantry": gantryInputs,
})

// Freeze the gantry at those inputs.
constraints := &motionplan.Constraints{}
constraints.AddFrozenFrameConstraint(motionplan.FrozenFrameConstraint{Frame: "my-gantry"})

plan, _, err := armplanning.PlanMotion(ctx, logger, &armplanning.PlanRequest{
    FrameSystem:    fs,
    StartState:     startState,
    Goals:          []*armplanning.PlanState{goal},
    Constraints:    constraints,
    PlannerOptions: opts,
})
```

The frozen frame stays at its start configuration for the whole plan:

- It is still an obstacle: its geometries are collision-checked where its start configuration puts them.
- Every step of the returned trajectory carries the frame's start inputs.
- The start state must include a configuration for the frame, and the frame must have degrees of freedom. Otherwise `PlanMotion` returns an error that begins `cannot freeze frame`.
- A goal can't move a frozen frame. If a goal gives the frame a configuration that differs from its start configuration by more than a small tolerance, `PlanMotion` returns an error saying the frame is frozen.

Frozen frame constraints work only with `armplanning`. The motion service API has no field for them, so a motion service `Move` call sent through a client returns an error if its constraints include one.

### Keep two frames at a fixed pose to each other

When two arms carry one object, such as a board held at both ends, each arm can move but neither can move relative to the other.
A relative pose constraint keeps frame B at a fixed pose in frame A for the whole move (RDK v1.21.0 and later).
`Offset` is frame B's pose in frame A:

```go
// Keep right-arm's end 500 mm along left-arm's x axis for the whole move.
// NewPoseFromPoint sets no rotation, so both arm ends must also keep the same orientation.
constraints := &motionplan.Constraints{
    RelativePoseConstraint: []motionplan.RelativePoseConstraint{{
        FrameA:                   "left-arm",
        FrameB:                   "right-arm",
        Offset:                   spatialmath.NewPoseFromPoint(r3.Vector{X: 500}),
        PositionToleranceMM:      2,
        OrientationToleranceDegs: 2,
    }},
}
```

If the arms already hold the object, compute the offset from a start state that includes both arms, and use it as `Offset`. It captures both the position and the orientation between the frames:

```go
startPoses, err := startState.ComputePoses(ctx, fs)
if err != nil {
    logger.Fatal(err)
}
offset := spatialmath.PoseBetween(startPoses["left-arm"].Pose(), startPoses["right-arm"].Pose())
```

Pass `constraints` in the `PlanRequest` as in the frozen frame example. The planner checks the constraint at every step of the trajectory:

- `Offset` is required, and both tolerances must be greater than zero. Otherwise `PlanMotion` returns an error before it plans.
- The start state must include a configuration for every arm or other moving component that positions either frame.
- The start state must already hold frame B within tolerance of the offset. Otherwise `PlanMotion` returns an error that begins `start state: relative pose constraint violated`.
- A pose goal needs a pose for both frames, and those poses must match `Offset` within tolerance.
- A joint-configuration goal needs no poses, but its configuration must also satisfy the constraint.

Relative pose constraints work only with `armplanning`. A motion service `Move` call sent through a client returns `relative_pose_constraints are only supported by armplanning and cannot be sent over the motion service API` if its constraints include one.

## Read the plan

If `PlanMotion` returns without an error, the goal is feasible from the start
state: the planner found a complete, collision-free trajectory. `plan.Trajectory()`
is that trajectory, a sequence of joint configurations the arm would pass
through. It's yours to inspect, log, compare against an expected path, or hand
to the arm for execution once you are satisfied.

```go
if err != nil {
    logger.Infof("goal is not feasible: %v", err)
    return
}

traj := plan.Trajectory()
logger.Infof("feasible: %d steps", len(traj))
for i, step := range traj {
    fmt.Printf("step %d: %v\n", i, step["my-arm"])
}
```

If `PlanMotion` returns an error, one of two things happened:

- **No plan was found within the timeout.** This is your feasibility answer.
- **The request is invalid.** Since RDK v1.17.0, `PlanMotion` checks each
  joint-configuration goal before it plans. It returns an error if a goal names
  a frame that isn't in the frame system, gives the wrong number of joint values
  for its frame, or puts a joint outside its
  [joint limits](/motion-planning/reference/kinematics/#joint-limits).

### Joint limit errors

A joint limit error names the goal, frame, and joint, counting from 0, and shows
the goal's value and the limits it falls outside:

```text
goal 0 frame "my-arm" joint 1 is 3.50000, outside its limits [-3.14159, 3.14159]
```

The values are in the planner's internal units: radians for revolute joints and
millimeters for prismatic joints. Kinematics files set revolute limits in
degrees, so this example is the second joint of the first goal, limited to -180
to 180 degrees, with a goal value of about 200.5 degrees.

Only goals are checked against the limits, not the start state, so you can
still plan for an arm that is parked outside them.

### Follow a frame through the plan

A trajectory holds joint values. To see where a particular frame goes, such as a
gripper or a tool frame mounted on the arm, convert each step to that frame's
pose. `motionplan.GetFramePosesFromTrajectory` returns the frame's pose in the
world frame at each step. It works for any frame in the frame system, including
static frames such as a tool tip that have no joints of their own.

To measure how far the frame travels, pass those poses to
`spatialmath.PathLengthMm`. It sums the straight-line distances between
consecutive poses, in millimeters, and ignores orientation. It returns 0 for
fewer than two poses.

```go
poses, err := motionplan.GetFramePosesFromTrajectory(traj, fs, "my-gripper")
if err != nil {
    logger.Fatal(err)
}
logger.Infof("gripper ends at %v after %.1f mm", poses[len(poses)-1].Point(), spatialmath.PathLengthMm(poses))
```

Both helpers are available in RDK v1.18.0 and later.

## Plan from a remote client

The examples above use `PlanMotion` through the armplanning Go library. A remote client
that only has the motion service API can still get a plan without executing, by
sending the plan request through the service's `DoCommand` method. The
built-in motion service handles a `"plan"` command that runs the same planner as
`Move` and returns the trajectory without moving the arm.

From Go, put a `motion.MoveReq` under the `motion.DoPlan` key. Since RDK v1.18.0,
the Go motion service client encodes the request for you and decodes the response
into a `motionplan.Trajectory`, the same type you get in process:

```go
req := motion.MoveReq{
    ComponentName: "my-gripper",
    Destination:   destination,
}

resp, err := motionService.DoCommand(ctx, map[string]interface{}{
    motion.DoPlan: req,
})
if err != nil {
    logger.Fatal(err)
}

traj, ok := resp[motion.DoPlan].(motionplan.Trajectory)
if !ok {
    logger.Fatal("response did not decode to a trajectory")
}
logger.Infof("feasible: %d steps", len(traj))
```

Check `ok`. A motion service other than the built-in one can handle `"plan"`
its own way, and the client then leaves its response as raw map data.

Clients in other languages, and Go code built against an RDK earlier than v1.18.0, use the
`MoveRequest` serialized as protojson, sent under the lowercase string key
`"plan"`:

```go
import "google.golang.org/protobuf/encoding/protojson"

// req is the motion.MoveReq from the previous example.
pbReq, err := req.ToProto("builtin")
if err != nil {
    logger.Fatal(err)
}
payload, err := protojson.Marshal(pbReq)
if err != nil {
    logger.Fatal(err)
}

resp, err := motionService.DoCommand(ctx, map[string]interface{}{
    "plan": string(payload),
})
if err != nil {
    logger.Fatal(err)
}
// resp carries the planned trajectory under the "plan" key as untyped map data.
```

With the protojson form, the trajectory comes back as generic map data whose
exact shape depends on the transport, so you parse it by hand.

If the request sets `return_partial_plan` to `true` in `Extra`, the planner can
return a trajectory that reaches only some of the goals. The response then also
carries `"plan_partialwp"` (`motion.DoPlanPartialWaypoint`), the number of goals
the trajectory reaches. A response without that key is a complete plan.
Some earlier viam-server releases return partial plans without marking them, so
with a viam-server release before v1.18.0, a response without the key may still
be a partial plan.

The trade-offs versus the in-process call:

- You need only the motion service, with no need to assemble the frame system
  or pull the planner into your process.
- Anything beyond the component and destination, such as planner options, a
  start state, or extra waypoints, goes in the request's `Extra` map under
  string keys (`return_partial_plan`, `start_state`, `waypoints`) instead of in
  typed fields, which can be tricky to get right.

Use the in-process `PlanMotion` when you have Go access to the machine's frame
system and want the plan from typed parameters. Use the `"plan"` `DoCommand`
when you are a remote client and the motion service is all you have.

## What's next

- [Move through waypoints](/motion-planning/move-an-arm/multiple-waypoints/):
  plan one trajectory through an ordered list of goals.
- [How motion planning works](/motion-planning/how-planning-works/):
  why a plan can be infeasible and what to adjust.
- [Debug a motion plan](/motion-planning/debug-motion-plan/):
  inspect frames and poses from the command line.
