---
title: "Phase 4: Draw a 4 from Python"
linkTitle: "4. Draw a 4"
weight: 40
type: "docs"
layout: "docs"
slug: "draw-a-four"
description: "Write a Python script a few lines at a time that stands six simulated arms up and lays four of them down to draw a 4."
capabilities: ["sdks", "hw-arm"]
diataxis: workshop
date: "2026-12-02"
workshop: "arm-clock"
phase: 4
phase_total: 7
time_estimate: "25 minutes"
prev: "/tutorials/arm-clock/build-a-digit-with-ai/"
next: "/tutorials/arm-clock/draw-any-digit/"
toc_hide: true
---

At the end of this phase, your own Python code draws a 4 on the wall.
You write it a few lines at a time and run it after each step: stand the arms up, lay one down, then work out which arms make a 4.
Last, you make all six arms move at once, and time how much faster the 4 appears.
The script runs on your computer and connects to your machine with the Viam Python SDK.

## Set up the project {#set-up-the-project}

Your code is a Python script that runs on your computer, separate from `viam-server`.
It connects to your machine over the internet with the Viam Python SDK, the same way an app or a robot controller would, so it can drive the simulated arms wherever the machine runs.
To connect, the script needs your machine's address and an API key, which you copy from the [Viam app](https://app.viam.com) and paste into the code.

The [companion repo](https://github.com/viam-devrel/robot-arm-clock) holds the starter file, `clock.py`, which you fill in over these phases: [Phase 4](/tutorials/arm-clock/draw-a-four/) to [Phase 7](/tutorials/arm-clock/tell-the-time/).
For now, it only connects to your machine and lists what's on it.
The repo also holds `solution.py`, the finished code, if you want to check your work or catch up.

1. In a terminal, clone the companion repo and go into it:

   ```sh {class="command-line" data-prompt="$"}
   git clone https://github.com/viam-devrel/robot-arm-clock.git
   cd robot-arm-clock
   ```

1. Install the project's dependencies:

   ```sh {class="command-line" data-prompt="$"}
   uv sync
   ```

   `uv sync` creates a virtual environment in the `.venv` folder and installs the Viam Python SDK into it, along with a matching version of Python if your computer doesn't have one.

1. In the Viam app, open your machine's **CONNECT** tab, select **Python SDK**, and click **Show secrets**.
1. Open `clock.py` and paste the machine address from the code sample, and the API key and API key ID from the environment variable lines above it, between the quotes of these three lines:

   ```python
   MACHINE_ADDRESS = "<paste from Connect tab>"
   API_KEY = "<paste from Connect tab>"
   API_KEY_ID = "<paste from Connect tab>"
   ```

   {{% snippet "secret-share.md" %}}

1. Run the starter file:

   ```sh {class="command-line" data-prompt="$"}
   uv run clock.py
   ```

The API key lets anyone who has it control your machine.
Once `clock.py` holds it, don't share the file or commit it to a public repo.

{{< checkpoint >}}
The script prints `Connected. The machine has 10 resources:` and their names, including `d1-arm-1` to `d1-arm-6`, `front-camera`, `sim-world` and `wall`.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Stand the arms up {#stand-the-arms-up}

The five arms you added in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/) are still in their home position, bent out from the wall into each other's segments.
Before any arm can lie down, every arm has to point at the camera, as you saw in [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/).
Your first code does that, one arm at a time.

Two SDK calls do the work.
`Arm.from_robot(robot, "d1-arm-1")` looks up an arm on your machine by name and returns an object you control it with.
`move_to_joint_positions` sends that arm a pose, joint 0 first, and waits until the arm arrives.
The loop reads each arm's joint positions first and keeps joint 0 where it is, so the arm rises straight out from the wall without swinging across its neighbors.

1. In `clock.py`, replace the line `# Phase 4: add the arm poses here.` with the poses from [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/):

   ```python
   # Joint 0 angles that lay an arm toward each neighbor, as the camera sees it.
   LEFT, DOWN, RIGHT, UP = 0, 90, 180, -90

   # Joints 1 to 5 for an arm laid flat along the wall,
   # and for an arm pointing straight out at the camera.
   LAID = [100, 170, 0, 0, 0]
   UPRIGHT = [0, 170, 0, 0, 0]
   ```

   These arms have 6 degrees of freedom and therefore 6 joint positionings. When we store our variables like this is allows us to use python addition to create an array with 6 values.

   ```text
   example = [LEFT] + UPRIGHT

   #example would be equal to [0, 0, 170, 0, 0, 0]
   ```

1. Replace the whole `main` function, from `async def main():` down to its last line, with:

   ```python
   async def main():
       robot = await connect()
       try:
           for n in range(1, 7):
               arm = Arm.from_robot(robot, f"d1-arm-{n}")
               joints = await arm.get_joint_positions()
               j0 = joints.values[0]
               await arm.move_to_joint_positions(JointPositions(values=[j0] + UPRIGHT))
           print("All six arms are upright.")
       finally:
           await robot.close()
   ```

1. Run:

   ```sh {class="command-line" data-prompt="$"}
   uv run clock.py
   ```

{{< checkpoint >}}
The arms rise one after another, and after about 20 seconds the script prints `All six arms are upright.`
In the camera image, each arm shows as a short stub at its mount.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Lay an arm down {#lay-an-arm-down}

Now it's your turn to write the code.
Arm 1 lying down draws the upper-left side of the digit.
A pose is joint 0 followed by joints 1 to 5, so lying down is `[DOWN] + LAID`, and pointing at the camera after turning is `[DOWN] + UPRIGHT`.
Turn joint 0 while the arm is upright, then lay it down, so it doesn't sweep across the wall.
Every arm is upright now, so arm 1 has nothing in its way.

1. In `main`, below the line `print("All six arms are upright.")`, add code that looks up `d1-arm-1`, turns it to `DOWN` while it's upright, then lays it down.
   Indent your lines to line up with the `print` line.
1. Run `uv run clock.py` again.

{{% expand "Show the answer" %}}

```python
        print("All six arms are upright.")
        arm = Arm.from_robot(robot, "d1-arm-1")
        await arm.move_to_joint_positions(JointPositions(values=[DOWN] + UPRIGHT))
        await arm.move_to_joint_positions(JointPositions(values=[DOWN] + LAID))
        print("Arm 1 is lying down.")
```

The new lines go inside `main`'s `try` block, indented like the `print` line above them.
Each move waits until the arm arrives, so the arm finishes turning before it starts to lie down.

{{% /expand %}}

{{< checkpoint >}}
After the arms are upright, arm 1 turns in place and lies down below its mount, and the script prints `Arm 1 is lying down.`
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Work out the 4 {#work-out-the-4}

A 4 has four segments: the upper left, the upper right, the middle and the lower right.
Each arm can only draw the segments next to its mount, depending on which way it lies:

| Arm | Lying `RIGHT` | Lying `DOWN` | Lying `LEFT` | Lying `UP`  |
| --- | ------------- | ------------ | ------------ | ----------- |
| 1   | top           | upper left   |              |             |
| 2   |               | upper right  | top          |             |
| 3   | middle        | lower left   |              | upper left  |
| 4   |               | lower right  | middle       | upper right |
| 5   | bottom        |              |              | lower left  |
| 6   |               |              | bottom       | lower right |

Pick one arm for each segment of the 4.
An arm that the 4 doesn't need stays upright, which you write as `None`.

1. In `clock.py`, below `UPRIGHT = [0, 170, 0, 0, 0]`, start this dictionary and replace each `...` with a direction or `None`:

   ```python
   FOUR = {
       "d1-arm-1": ...,
       "d1-arm-2": ...,
       "d1-arm-3": ...,
       "d1-arm-4": ...,
       "d1-arm-5": ...,
       "d1-arm-6": ...,
   }
   ```

1. Check your answer.

{{% expand "Show the answer" %}}

```python
# The direction of each arm in the first digit for a 4. None leaves the arm upright.
FOUR = {
    "d1-arm-1": DOWN,
    "d1-arm-2": DOWN,
    "d1-arm-3": RIGHT,
    "d1-arm-4": DOWN,
    "d1-arm-5": None,
    "d1-arm-6": None,
}
```

Arm 4 lying `LEFT` draws the middle too, and arm 6 lying `UP` draws the lower right, so other answers work as long as each segment has exactly one arm.
The rest of the workshop uses this one, so use it if yours is different.

{{% /expand %}}

{{< checkpoint >}}
Your `FOUR` dictionary matches the answer.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Draw the 4 {#draw-the-4}

The new `main` uses `FOUR` to draw.
It raises every arm, the same way as before, then turns and lays down each arm in `FOUR` that has a direction, one arm at a time.
A small `move` function saves writing `JointPositions` in every call.

1. Replace the whole `main` function with:

   ```python
   async def move(arm, joints):
       await arm.move_to_joint_positions(JointPositions(values=joints))


   async def main():
       robot = await connect()
       try:
           arms = {name: Arm.from_robot(robot, name) for name in FOUR}
           # 1. Raise every arm to point at the camera, without turning it.
           for name, arm in arms.items():
               joints = await arm.get_joint_positions()
               await move(arm, [joints.values[0]] + UPRIGHT)
           # 2. Turn each arm that draws a segment, then lay it down.
           for name, direction in FOUR.items():
               if direction is not None:
                   await move(arms[name], [direction] + UPRIGHT)
                   await move(arms[name], [direction] + LAID)
           print("Drew a 4.")
       finally:
           await robot.close()
   ```

1. Optional: Run it with `time` in front, which prints how long the command took:

   ```sh {class="command-line" data-prompt="$"}
   time uv run clock.py
   ```

{{< checkpoint >}}
The arms rise, then four arms turn and lie down one after another until the wall shows a 4, and the script prints `Drew a 4.`
The `real` line from `time` shows about 30 seconds.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Move the arms together {#move-the-arms-together}

Most of those 30 seconds, five arms sat still while one moved.
The arms don't depend on each other, so they can all move at once.

`await` waits for one thing to finish before the code goes on.
Calling `move(...)` without `await` creates a move that hasn't started yet.
`asyncio.gather` starts every move you give it at the same time, and waits until they've all finished.
Each step still finishes for every arm before the next step starts: no arm turns until they're all upright, and none lies down until they've all turned.

1. Replace the `main` function with:

   ```python
   async def main():
       robot = await connect()
       try:
           arms = {name: Arm.from_robot(robot, name) for name in FOUR}
           segments = {name: d for name, d in FOUR.items() if d is not None}
           # 1. Raise every arm to point at the camera, without turning it.
           raises = []
           for arm in arms.values():
               joints = await arm.get_joint_positions()
               raises.append(move(arm, [joints.values[0]] + UPRIGHT))
           await asyncio.gather(*raises)
           # 2. Turn the arms that draw segments while they're upright.
           turns = [move(arms[name], [d] + UPRIGHT) for name, d in segments.items()]
           await asyncio.gather(*turns)
           # 3. Lay them down.
           lays = [move(arms[name], [d] + LAID) for name, d in segments.items()]
           await asyncio.gather(*lays)
           print("Drew a 4.")
       finally:
           await robot.close()
   ```

1. Optional: Run it again with `time` to see how much faster it was than above:

   ```sh {class="command-line" data-prompt="$"}
   time uv run clock.py
   ```

{{< checkpoint title="Milestone" >}}
All six arms rise together, the four that draw the 4 turn together, then lie down together, and the `real` time is about 10 seconds instead of 30.
Your code draws a digit on the wall.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "The script can't connect to the machine" %}}
Check that your machine shows **Live** in the Viam app, and that `viam-server` is running.
Then copy the address, API key and API key ID from the **CONNECT** tab again, and paste them into `clock.py` again, between the quotes.
A missing character, or a value pasted into the wrong line, stops the connection.
{{% /expand %}}

{{% expand "Python reports an error with a line number" %}}
Part of the code was probably pasted in the wrong place, or indented differently from the lines around it.
The poses, `FOUR` and the functions start at the left margin, and the lines inside a function are indented by four spaces.
{{% /expand %}}

{{% expand "An arm lies in the wrong place" %}}
If it's the wrong arm, check its translation against the table in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/#check-the-arms-positions).
If it's the right arm pointing the wrong way, check its direction in `FOUR` against the answer.
{{% /expand %}}

{{% expand "The script stops with an error that an arm didn't reach its target" %}}
An arm was blocked for 30 seconds, usually by another arm that wasn't upright yet, or one you moved by hand from its **TEST** section.
Run the script again: it raises every arm before any of them turns.
{{% /expand %}}

In the next phase, you work out every digit the way you worked out the 4, and draw any digit you give the script.

{{< workshop-nav >}}
