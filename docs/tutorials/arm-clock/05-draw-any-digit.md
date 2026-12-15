---
title: "Phase 5: Draw any digit"
linkTitle: "5. Draw any digit"
weight: 50
type: "docs"
layout: "docs"
slug: "draw-any-digit"
description: "Work out every digit's arms, check them with a helper script, and turn your code into a class that draws any digit you give it."
capabilities: ["sdks", "hw-arm"]
diataxis: workshop
date: "2026-12-02"
workshop: "arm-clock"
phase: 5
phase_total: 7
time_estimate: "25 minutes"
prev: "/tutorials/arm-clock/draw-a-four/"
next: "/tutorials/arm-clock/build-the-four-digit-display/"
toc_hide: true
---

At the end of this phase, `uv run clock.py 7` draws a 7, and the script draws any other digit you give it.
You work out the arms for every digit the way you worked out the 4 in [Phase 4](/tutorials/arm-clock/draw-a-four/), and check your table with a helper script.
Then you turn your code into a `Clock` class that draws any text you give it.
Watch the arms in the [Viam app](https://app.viam.com) as they draw.

## Figuring out how to draw an 8 {#figuring-out-how-to-draw-an-8}

A seven-segment digit has seven segments, and a digit in this clock has six arms.
Each arm can draw only the segments next to its mount, and every digit except 8 needs six segments or fewer, so six arms can draw it.
An 8 needs all seven.
It's a 0 with a middle segment, so the clock draws a 0 with the arms and then as a hack to make the 8, the clock puts a white bar in the middle.

The bar is a prop: a loose object in the MuJoCo world that falls, slides and gets pushed like a real one.
A prop can't float, so a thin ledge, the same color as the wall, holds the bar up at the height of the middle segment.
The ledge (`d1-ledge`) is a fixed prop, which never moves.
When the digit isn't an 8, the code moves the bar (`d1-fill`) back to where it starts: on the floor behind the wall, out of the camera's view.
Props are part of the world's configuration, and their sizes and positions are in meters.

1. On the **CONFIGURE** tab, click the `sim-world` entry's `attributes`, add this `props` list after the `lighting` entry, with a comma after `lighting`'s closing `}`:

   ```json
   "props": [
     {
       "name": "d1-ledge",
       "fixed": true,
       "size": 0.05,
       "scale": [10, 1.2, 0.4],
       "position": [-2.125, -0.03, 1.2],
       "color": [0.15, 0.17, 0.22]
     },
     {
       "name": "d1-fill",
       "size": 0.05,
       "scale": [9, 0.8, 1.6],
       "position": [-2.125, 0.6, 0.05],
       "color": [1, 1, 1]
     }
   ]
   ```

1. Click **Save**.

A prop's `size` times its `scale` gives its width, depth and height, so the bar is 450 mm wide, 40 mm deep and 80 mm tall.
Its x position, -2.125 m, is halfway between the digit's two columns, and the ledge's top is 40 mm below the middle row of arms.

{{< checkpoint >}}
The `sim-world` card shows no error after the save.
The camera image looks the same as before: the ledge is the color of the wall, and the bar is behind it.
If you would like to see a shadow under the ledge as proof that is it there you can revisit [Phase 1](/tutorials/arm-clock/put-an-arm-on-the-wall/#add-the-simulation-world) and there are instructions on how to raise the lighting to see shadows. Once you change the lighting the ledge shows as a thin line under the middle of the first digit.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Fill in the digit table {#fill-in-the-digit-table}

Your `FOUR` dictionary gave a direction to each arm for one digit.
The digit table does the same for every character the clock can show: each row lists the directions of arms 1 to 6, in order.
The row for 4 is your `FOUR`, and a space turns every arm upright for a blank digit.
An 8 uses the same arms as a 0, because the fill bar draws its middle.

The companion repo includes `check_shapes.py`, a helper that reads your table, draws each row the way a digital clock would, and tells you what's wrong with any row that doesn't make its digit.
It doesn't connect to your machine, so you can run it as often as you like.

1. In `clock.py`, below the `FOUR` dictionary, paste this table:

   ```python
   # Where arms 1 to 6 of a digit point for each character.
   # None leaves the arm pointing at the camera.
   #   1 2
   #   3 4
   #   5 6
   SHAPES = {
       "0": [],
       "1": [],
       "2": [],
       "3": [],
       "4": [DOWN, DOWN, RIGHT, DOWN, None, None],
       "5": [],
       "6": [],
       "7": [],
       "8": [],  # a 0; the fill bar adds the middle
       "9": [],
       " ": [None, None, None, None, None, None],
   }
   ```

1. Fill in each empty row with six entries, one for each arm, using the table of segments in [Phase 4](/tutorials/arm-clock/draw-a-four/#work-out-the-4).
1. Run the helper:

   ```sh {class="command-line" data-prompt="$"}
   uv run check_shapes.py
   ```

1. Fix any row it reports, and run it again until every row is `OK`.

Each row's report shows the segments the row draws, then `OK` or what to fix.
For example, a 2 that uses both arm 3 and arm 4 for the middle reports:

```text
    2   _
        _|
       |_    two arms draw the middle segment
```

{{% expand "Show the answer" %}}

```python
# Where arms 1 to 6 of a digit point for each character.
# None leaves the arm pointing at the camera.
#   1 2
#   3 4
#   5 6
SHAPES = {
    "0": [RIGHT, DOWN, UP, DOWN, UP, LEFT],
    "1": [None, DOWN, None, DOWN, None, None],
    "2": [RIGHT, DOWN, RIGHT, None, UP, LEFT],
    "3": [RIGHT, DOWN, RIGHT, DOWN, None, LEFT],
    "4": [DOWN, DOWN, RIGHT, DOWN, None, None],
    "5": [DOWN, LEFT, RIGHT, DOWN, None, LEFT],
    "6": [DOWN, LEFT, RIGHT, DOWN, UP, LEFT],
    "7": [RIGHT, DOWN, None, DOWN, None, None],
    "8": [RIGHT, DOWN, UP, DOWN, UP, LEFT],  # a 0; the fill bar adds the middle
    "9": [RIGHT, DOWN, UP, LEFT, RIGHT, UP],
    " ": [None, None, None, None, None, None],
}
```

Some digits have other answers, such as arm 4 lying `LEFT` for a middle segment.
Any table that `check_shapes.py` reports as right works.

{{% /expand %}}

{{< checkpoint >}}
uv run check_shapes.py draws all ten digits and a blank, each with OK, and ends with "Every digit is right."
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Draw any digit {#draw-any-digit}

Your `main` draws one fixed digit.
The `Clock` class has a `show` method that draws whatever text you give it.
It uses the same three steps as your `main`, and the same `move` function: raise every arm, turn the arms that draw segments, then lay them down.

The class also needs to know which digits are on the wall.
`DIGITS` lists them, with one entry for each digit: the names of its six arms, laid out in the same two-by-three grid as the arms on the wall, its fill bar, and where the bar goes for an 8.
The fill bar's position is in meters: halfway between the digit's two columns, 30 mm out from the wall, resting on the ledge.
For now there's one digit; you add the other three in [Phase 6](/tutorials/arm-clock/build-the-four-digit-display/).

1. In `clock.py`, delete the `FOUR` dictionary; the table's row for 4 replaces it.
1. Below the digit table, paste:

   ```python
   # The world component's name, from Phase 1.
   WORLD = "sim-world"

   # The digits on the wall, from left to right: each digit's six arms, laid out
   # like the arms on the wall, its fill bar, and where the bar goes for an 8, in meters.
   DIGITS = [
       {
           "arms": [
               "d1-arm-1", "d1-arm-2",
               "d1-arm-3", "d1-arm-4",
               "d1-arm-5", "d1-arm-6",
           ],
           "fill": "d1-fill",
           "fill_position": [-2.125, -0.03, 1.253],
       },
   ]


   class Clock:
       def __init__(self, robot):
           self.world = Generic.from_robot(robot, WORLD)
           self.arms = {}
           for d in DIGITS:
               for name in d["arms"]:
                   self.arms[name] = Arm.from_robot(robot, name)

       async def show(self, text):
           """Draw text on the wall, one character per digit."""
           chars = text.replace(":", "")
           if len(chars) != len(DIGITS) or any(c not in SHAPES for c in chars):
               raise ValueError(f"Can't show {text!r} on {len(DIGITS)} digits.")
           # Look up the direction of every arm: pair each digit with its character,
           # then each of the digit's arms with its direction from SHAPES.
           directions = {}
           for d, char in zip(DIGITS, chars):
               for name, direction in zip(d["arms"], SHAPES[char]):
                   directions[name] = direction
           segments = {name: d for name, d in directions.items() if d is not None}
           # Take away every fill bar, so no arm lands on one.
           fills = [d["fill"] for d in DIGITS]
           await self.world.do_command({"command": "park_props", "props": fills})
           # 1. Raise every arm to point at the camera, without turning it.
           raises = []
           for arm in self.arms.values():
               joints = await arm.get_joint_positions()
               raises.append(move(arm, [joints.values[0]] + UPRIGHT))
           await asyncio.gather(*raises)
           # 2. Turn the arms that draw segments while they're upright.
           turns = [move(self.arms[name], [d] + UPRIGHT) for name, d in segments.items()]
           await asyncio.gather(*turns)
           # 3. Lay them down.
           lays = [move(self.arms[name], [d] + LAID) for name, d in segments.items()]
           await asyncio.gather(*lays)
           # Put a fill bar in the middle of each 8.
           for d, char in zip(DIGITS, chars):
               if char == "8":
                   await self.world.do_command(
                       {
                           "command": "set_prop_pose",
                           "prop": d["fill"],
                           "position": d["fill_position"],
                           "orientation_wxyz": [1, 0, 0, 0],
                       }
                   )
   ```

1. Replace `main` with this version, and keep the `move` function above it, because `show` uses it:

   ```python
   async def main():
       if len(sys.argv) != 2:
           sys.exit("Give the text to show, for example: uv run clock.py 7")
       robot = await connect()
       try:
           clock = Clock(robot)
           await clock.show(sys.argv[1])
           print(f"Showing {sys.argv[1]!r}.")
       finally:
           await robot.close()
   ```

1. Run:

   ```sh {class="command-line" data-prompt="$"}
   uv run clock.py 9
   ```

1. Try the other digits, and `uv run clock.py " "` to blank the digit.

Here's what `show` does, in order:

- It checks that the text has one character for each digit on the wall, and that each character is in `SHAPES`.
  `text.replace(":", "")` drops a colon first, ready for the four-digit clock in [Phase 6](/tutorials/arm-clock/build-the-four-digit-display/).
- It builds `directions`, a dictionary of every arm's direction.
  `zip` pairs up two lists in order.
  The outer loop pairs each digit in `DIGITS` with its character in the text, and the inner loop pairs that digit's six arms with the six directions in the character's row of `SHAPES`.
  For a 7, `directions` ends up as `{"d1-arm-1": RIGHT, "d1-arm-2": DOWN, "d1-arm-3": None, "d1-arm-4": DOWN, "d1-arm-5": None, "d1-arm-6": None}`.
- `segments` keeps only the arms that lie down, the same way as in your `main`.
- It moves every fill bar back behind the wall, so no arm lands on one.
- It raises, turns and lays the arms exactly the way your `main` did in [Phase 4](/tutorials/arm-clock/draw-a-four/#move-the-arms-together).
- Last, it puts a fill bar in the middle of each 8.

Every drawing starts by raising every arm, including arms that end up where they started, so a digit takes 5 to 18 seconds to draw.

{{< imgproc src="/tutorials/arm-clock/digits-strip.jpg" resize="1400x" declaredimensions=true alt="Ten crops of the front camera's image of the first digit, showing 0 to 9. Laid-flat arms draw each segment, upright arms show as short stubs at their mounts, and the 8 has a white bar across its middle." >}}

{{< checkpoint title="Milestone" >}}
uv run clock.py 9 prints "Showing '9'.", and the arms draw a 9.
Every digit matches its picture above, including the white bar in the middle of the 8.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "check_shapes.py stops with an error about a name" %}}
`check_shapes.py` reads `SHAPES`, `LEFT`, `DOWN`, `RIGHT` and `UP` from `clock.py`.
Check that the digit table is pasted below `FOUR`, at the left margin, and that `clock.py` still has the poses from [Phase 4](/tutorials/arm-clock/draw-a-four/#stand-the-arms-up).
{{% /expand %}}

{{% expand "The script stops with ValueError: Can't show" %}}
The text needs one character for each digit in `DIGITS`, and only digits and spaces.
With one digit, give one character, such as `uv run clock.py 7`.
{{% /expand %}}

{{% expand "An arm draws the wrong segment" %}}
Run `uv run check_shapes.py` to check the digit's row.
If the row is right, check the arm's translation against the table in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/#check-the-arms-positions).
{{% /expand %}}

{{% expand "The script stops with an error that an arm didn't reach its target" %}}
An arm was blocked for 30 seconds, usually by another arm you moved by hand from its **TEST** section.
Run `uv run clock.py " "`, which raises every arm, then draw the digit again.
{{% /expand %}}

{{% expand "The 8 has no bar, or the bar falls to the floor" %}}
Check that the ledge in `sim-world` is at `[-2.125, -0.03, 1.2]`, and that the first digit's `fill_position` in `DIGITS` is `[-2.125, -0.03, 1.253]`.
If the bar lands in front of the wall, run `uv run clock.py 0`, which puts the bar back behind the wall, then run `uv run clock.py 8` again.
{{% /expand %}}

In the next phase, you add three more digits and a colon, and show a time on all four.

{{< workshop-nav >}}
