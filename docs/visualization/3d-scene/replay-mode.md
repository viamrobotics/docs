---
linkTitle: "Replay mode"
title: "Replay mode"
weight: 35
layout: "docs"
type: "docs"
description: "Step through saved motion plans in the 3D scene, including the obstacles each plan was planned against."
capabilities: ["scene-3d", "motion-planning"]
diataxis: explanation
---

Replay mode loads plans the motion service saved and steps through them in the scene. It shows a plan the motion service already computed, whatever requested it: your code, a module, the CLI, or [Move mode](/visualization/3d-scene/move-mode/).

Replay also shows something the scene can't show otherwise: the obstacles a request passed in its `WorldState`. Those obstacles never appear in the live scene, but a saved plan records them, and a replayed plan draws them in place.

Replay needs saved plans: the motion service has to be configured to save them, and the files synced to the cloud. To set that up, see [Save plans for replay](/motion-planning/visualize-a-motion-plan/#save-plans-for-replay).

## Load and play a plan

In Replay mode, the panel lists the plan files the current part captured and synced to the cloud, newest first: files tagged `motion-plan`, which are plans that succeeded, and `motion-plan-err`, which are plans that failed. Scroll to the bottom of the list to load older plans. To replay a plan another machine saved, download its plan file, open the **Uploaded plans** section at the bottom of the panel, and click **Upload plan JSON** to load it from your computer.

Select a plan to display it in the scene. A failed plan has no trajectory, so it renders the scene it planned against with nothing to step through. Play, pause, step, or scrub through a plan: each step moves the arm's links and joints to their pose at that waypoint, with the plan's obstacles in place. Frames that move during the plan, and everything mounted on them, draw in blue. Frames that hold still through every step, such as obstacles, draw in gray.

## What replay shows

Replay steps through the plan's waypoints only. A plan with many closely spaced waypoints, such as one with a linear constraint, plays smoothly. A plan with just a start and an end jumps between them, so replay won't show how the arm got around an obstacle. To see the motion between waypoints, preview the same move in [Move mode](/visualization/3d-scene/move-mode/), where you can switch to **Interpolated** playback.

Saved plans include previews from Move mode, even ones you never ran, so the list can include plans that never moved the machine.

A loaded plan appears only in Replay mode. Switching to another mode hides it, so it doesn't affect the live scene or the **Collisions** readout in Move mode. When you return to Replay mode, the same plan and step are still selected.

While a plan shows, the scene hides the live machine's frames, point clouds, and point cloud objects, because the plan draws the machine as it was when it planned. The plan is listed in the **World** panel in a **Motion plan** folder. To compare the plan with the live machine, show the hidden folders again from the **World** panel.

## Debug a plan with Inspect IK

When a plan fails, the error tells you what collided, but not always whether the goal itself is impossible or only the route to it is blocked. When a plan succeeds but the arm takes a route you didn't expect, nothing tells you why. **Inspect IK** answers both. Each plan in Replay mode's list has an **Inspect IK** button, shown as a bug icon, which reruns the inverse kinematics (IK) for the plan's request and lists every solution it finds: a set of joint positions that would put the arm at the goal. A summary line at the top counts the solutions by outcome.

Solutions are grouped by outcome. Attempts that found no joint positions at all aren't solutions: the summary line counts them separately, and the list shows them in their own group, last:

- **Successful**: the end pose and the direct path to it are both clear.
- **Direct path blocked**: the end pose is fine, but the direct path to it hits an obstacle or a stationary part of the machine.
- **End collisions**: the end pose itself hits an obstacle or a stationary part of the machine.
- **Self-collisions**: the arm hits itself, at the end pose or along the direct path to it.
- **Constraint violations**: the end pose or the direct path breaks a constraint in the request, such as a linear or orientation constraint, without a collision.
- **Couldn't reach target**: attempts that found no joint positions that reach the target, so there's no pose to show.

Within each collision group, solutions are listed under subheadings that name the two geometries that collided, such as `gripper ↔ table`, with the most common pair first.

The search starts from several seeds: different starting joint positions, each searched separately. Several seeds often find the same pose, so solutions with the same outcome and nearly the same end pose merge into one row marked with how many seeds found it, such as `×4`. To list every solution under the seed that found it instead, set **Group** to **Seed**.

**Sort** orders the solutions in each group by **Travel**, the total joint rotation from the start pose, or by **Cost**, the score the solver gave each solution, lowest first. Cost is what the planner uses to choose among solutions.

Read the overall pattern first:

- **Every solution is in End collisions, or in Self-collisions at the end pose**: the goal is the problem. No joint positions reach it without a collision, so move the target, or the obstacle it hits.
- **Most solutions are in Direct path blocked, and none are in Successful**: the goal is reachable, but the route is obstructed. Look at what the path runs into.
- **The arm took a surprising route**: sort by cost. The planner moves straight to the cheapest successful solution, unless every successful one costs far more than the cheapest solution overall; then it searches for a route around the obstacles instead, and the result can have more waypoints. If the cheapest solutions are in **Direct path blocked**, something was in the way of the shorter routes.

In the scene, each solution draws as a dashed line that traces the end effector along its direct path, colored by outcome. When the plan has a trajectory, a solid line shows the route the planner chose, and the solution the planner moved to is marked **Ran** and listed first in its group.

Select a solution to show only its line and load its direct path into the scrubber. The path shows the blocked route as it is, so the arm passes through whatever blocks it. If the path fails partway, the scrubber marks the last pose that passed with **Before collision** or **Before failure**. If the end pose itself fails, the scrubber marks the end pose with **Collides here** or **Fails here**. On a collision mark, the two colliding geometries turn red.

**Details** lists the seeds that found the pose and their costs. For a collision, it also shows the raw error message.

The direct path is a straight line in joint space, not the path the planner would take. With a linear or orientation constraint in the request, nearly every direct path violates the constraint, so most solutions land in **Constraint violations** whatever else is in the way. For those plans, check which constraint failed before drawing conclusions: for a constraint violation, the raw error message shows directly under the selected solution's outcome, not in **Details**, and names the constraint.

For more about how Viam's motion planner chooses among candidates and plans a route, see [How motion planning works](/motion-planning/how-planning-works/).

## What's next

- [Save plans for replay](/motion-planning/visualize-a-motion-plan/#save-plans-for-replay): configure the motion service to save plans and sync them.
- [Move mode](/visualization/3d-scene/move-mode/): plan a move from the scene and preview it, including the motion between waypoints.
- [Debug a motion plan](/motion-planning/debug-motion-plan/): check frames, obstacles, and reach when a plan fails.
