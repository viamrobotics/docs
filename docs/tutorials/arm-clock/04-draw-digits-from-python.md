---
title: "Phase 4: Draw digits from Python"
linkTitle: "4. Draw digits from Python"
weight: 40
type: "docs"
layout: "docs"
slug: "draw-digits-from-python"
description: "Write a Python inline module that moves six simulated arms at once, without collisions, to draw any digit."
capabilities: ["inline-modules", "hw-arm"]
diataxis: workshop
date: "2026-12-01"
draft: true
workshop: "arm-clock"
phase: 4
phase_total: 6
time_estimate: "25 minutes"
prev: "/tutorials/arm-clock/build-a-digit-with-ai/"
next: "/tutorials/arm-clock/build-the-four-digit-display/"
toc_hide: true
---

At the end of this phase, you send a digit to your machine and six arms draw it on the wall, all moving at the same time.
The code is a Python inline module that you write in the [Viam app](https://app.viam.com).
It turns each digit into a direction for each arm, then moves the arms in the raise, turn and lay order from [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/), so they never sweep into each other.

## Add a fill bar for the 8 {#add-a-fill-bar-for-the-8}

A seven-segment digit has seven segments, and a digit in this clock has six arms.
Each arm can draw only the segments next to its mount, and every digit except 8 needs six segments or fewer, so six arms can draw it.
An 8 needs all seven.
It's a 0 with a middle segment, so the clock draws a 0 with the arms and puts a white bar in the middle.

The bar is a prop: a loose object in the MuJoCo world that falls, slides and gets pushed like a real one.
A prop can't float, so a thin ledge, the same color as the wall, holds the bar up at the height of the middle segment.
The ledge is a fixed prop, which never moves.
When the digit isn't an 8, the code moves the bar back to where it starts: on the floor behind the wall, out of the camera's view.
Props are part of the world's configuration, and their sizes and positions are in meters.

1. On the **CONFIGURE** tab, click **JSON** in the left-hand menu.
1. In the `sim-world` entry's `attributes`, add this `props` list after the `lighting` entry, with a comma after `lighting`'s closing `}`:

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
With the raised light from [Phase 1](/tutorials/arm-clock/put-an-arm-on-the-wall/#add-the-wall-the-arm-and-the-camera), the ledge shows as a thin line under the middle of the first digit.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Create the module {#create-the-module}

An inline module is code you write in the Viam app that `viam-server` runs as part of your machine.
When you save, Viam deploys the code to your computer, so you don't need a terminal, a local Python install or an API key.
The module doesn't connect to the machine; it's already part of it.
Instead, you list the resources it uses in its configuration, and `viam-server` hands them to it when it starts.

The module is a generic service: a service with no fixed methods of its own.
You run it by sending it a command, a small piece of JSON such as `{"show": "7"}`, and its `do_command` method decides what to do.

1. On the **CONFIGURE** tab, click **+** and select **Code**.
1. Select **Viam-hosted** and click **Choose**.
1. Click **Proceed**.
1. Name the module `arm-clock`, select **Python**, and click **Create module**.
   The Viam app adds a generic service to your machine, with a name such as `code-1`, and opens its card with a code editor.
1. On the new service's card, click the **...** menu and select **Rename**.
   Enter `clock` as the new name.

{{< checkpoint >}}
The **CONFIGURE** tab shows a service named `clock` with a code editor, and the code starts with `from typing import ClassVar`.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Write the digit code {#write-the-digit-code}

The code goes in two places in the template.
The first part describes the clock: the five poses from [Phase 2](/tutorials/arm-clock/pose-an-arm-as-a-segment/), and which way each of the six arms points for every character it can show.
The second part is the service itself.

First, paste this code above the comment block that starts with `# IMPORTANT`, just before the line that starts with `class MyGenericService`:

```python
import asyncio

from viam.components.arm import Arm
from viam.components.generic import Generic as GenericComponent
from viam.proto.component.arm import JointPositions

# Joint 0 angles that lay an arm toward each neighbor, as the camera sees it.
LEFT, DOWN, RIGHT, UP = 0.0, 90.0, 180.0, -90.0

# Joints 1 to 5 for an arm laid flat along the wall,
# and for an arm pointing straight out at the camera.
LAID = [100.35, 169.94, -0.10, 0.05, 0.0]
UPRIGHT = [0.0, 169.96, 0.0, -0.05, 0.0]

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

`SHAPES` is the digit table.
For example, a 7 is arm 1 laid right for the top, and arms 2 and 4 laid down for the right side, with the other three arms upright.
The space character turns every arm upright, which leaves the digit blank.

Next, keep the `class MyGenericService` line and the `MODEL` line below it exactly as they are; Viam uses them to identify your module.
Select everything after the `MODEL` line, to the end of the file, and replace it with this code:

```python
    @classmethod
    def validate_config(
        cls, config: ComponentConfig
    ) -> Tuple[Sequence[str], Sequence[str]]:
        attrs = struct_to_dict(config.attributes)
        if not attrs.get("world"):
            raise ValueError("attribute 'world' is required")
        if not attrs.get("digits"):
            raise ValueError("attribute 'digits' is required")
        required_deps = [attrs["world"]]
        for digit in attrs["digits"]:
            if len(digit.get("arms", [])) != 6:
                raise ValueError("each digit needs exactly six arms")
            required_deps += digit["arms"]
        return required_deps, []

    @classmethod
    def new(
        cls, config: ComponentConfig, dependencies: Mapping[ResourceName, ResourceBase]
    ) -> Self:
        self = super().new(config, dependencies)
        attrs = struct_to_dict(config.attributes)
        self.world = dependencies[GenericComponent.get_resource_name(attrs["world"])]
        self.digits = attrs["digits"]
        self.arms = {}
        for digit in self.digits:
            for name in digit["arms"]:
                self.arms[name] = dependencies[Arm.get_resource_name(name)]
        self.lock = asyncio.Lock()
        return self

    async def move_arms(self, goals):
        await asyncio.gather(
            *(
                self.arms[name].move_to_joint_positions(JointPositions(values=joints))
                for name, joints in goals.items()
            )
        )

    async def show(self, text):
        chars = text.replace(":", "")
        if len(chars) != len(self.digits) or any(c not in SHAPES for c in chars):
            raise ValueError(f"Can't show {text!r} on {len(self.digits)} digits.")
        goals = {}
        for digit, char in zip(self.digits, chars):
            for name, direction in zip(digit["arms"], SHAPES[char]):
                if direction is None:
                    goals[name] = [0.0] + UPRIGHT
                else:
                    goals[name] = [direction] + LAID
        async with self.lock:
            names = list(goals)
            readings = await asyncio.gather(
                *(self.arms[name].get_joint_positions() for name in names)
            )
            start = {name: list(r.values) for name, r in zip(names, readings)}
            changing = {
                name: goal
                for name, goal in goals.items()
                if any(abs(a - b) > 1 for a, b in zip(start[name], goal))
            }
            # Take away the fill bars of digits that aren't 8, so no arm lands on one.
            not_eights = [d["fill"] for d, c in zip(self.digits, chars) if c != "8"]
            await self.world.do_command({"command": "park_props", "props": not_eights})
            # 1. Raise each moving arm to point at the camera, without turning it.
            await self.move_arms({n: [start[n][0]] + UPRIGHT for n in changing})
            # 2. Turn joint 0 toward the new direction while the arm is upright.
            await self.move_arms({n: [goal[0]] + UPRIGHT for n, goal in changing.items()})
            # 3. Lay down the arms that form segments.
            await self.move_arms({n: g for n, g in changing.items() if g[1:] == LAID})
            # Put a fill bar in the middle of each 8.
            for digit, char in zip(self.digits, chars):
                if char == "8":
                    await self.world.do_command(
                        {
                            "command": "set_prop_pose",
                            "prop": digit["fill"],
                            "position": digit["fill_position"],
                            "orientation_wxyz": [1, 0, 0, 0],
                        }
                    )
        return len(changing)

    async def do_command(
        self,
        command: Mapping[str, ValueTypes],
        *,
        timeout: Optional[float] = None,
        **kwargs
    ) -> Mapping[str, ValueTypes]:
        if "show" in command:
            moved = await self.show(str(command["show"]))
            return {"showing": command["show"], "arms_moved": moved}
        raise ValueError('Send a command such as {"show": "7"}.')

    async def get_status(
        self, *, timeout: Optional[float] = None, **kwargs
    ) -> Mapping[str, ValueTypes]:
        return {}
```

Here's what each part does:

- `validate_config` checks the configuration for a `world` and a list of `digits`, each with exactly six arms, and returns all of them as dependencies.
  `viam-server` then starts the module only after the world and every arm are running.
- `new` runs when the module starts and again after every configuration change.
  It looks up the world and each arm in the dependencies `viam-server` passes in.
- `move_arms` sends a joint move to several arms at once.
  `asyncio.gather` starts every arm's move without waiting for the one before it to finish, then waits until they've all arrived.
  Six arms take as long as the slowest one, not six times as long.
- `show` works out every arm's goal for the text, reads where each arm is now, and moves only the arms whose goal is different.
  It moves them in three steps, with every moving arm finishing each step before any arm starts the next: raise, turn, lay.
  Because no arm lies down until every moving arm is upright, no arm can lay into a segment that another arm is still leaving.
  It takes away the fill bar before the arms move and puts it back for an 8 after they've stopped, so no arm lands on the bar.
  The lock makes a second `show` wait until the first has finished.
- `do_command` runs `show` when the command has a `show` key, and returns how many arms moved.

{{< checkpoint >}}
The editor shows no red underlines in the code you pasted.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Configure and save {#configure-and-save}

The service's configuration lists the world and, for each digit, its six arms in order, its fill bar, and where the fill bar goes for an 8.
The fill bar's position is in meters: the middle of the digit, 30 mm out from the wall, resting on the ledge.

1. In the `clock` card, find its attributes and replace them with:

   ```json
   {
     "world": "sim-world",
     "digits": [
       {
         "arms": [
           "d1-arm-1",
           "d1-arm-2",
           "d1-arm-3",
           "d1-arm-4",
           "d1-arm-5",
           "d1-arm-6"
         ],
         "fill": "d1-fill",
         "fill_position": [-2.125, -0.03, 1.253]
       }
     ]
   }
   ```

1. Click **Save**.

Saving deploys your code to the machine.
Python inline modules run from source, so there's no build step; the module starts as soon as the machine receives it.

{{< checkpoint >}}
After a few seconds, `clock` shows no error on the **CONFIGURE** tab.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Draw a digit {#draw-a-digit}

The first command moves all six arms, because they all start in their home position.
After that, each command moves only the arms that change, so some digits take a few seconds and others take longer.
At 60 degrees a second, a digit takes 4 to 10 seconds to draw.

1. In the `clock` card, expand the **DoCommand** section.
1. Enter `{"show": "0"}` and click **Execute**.
1. Watch the `front-camera` card's **TEST** section while the arms move.
1. Try every digit from `1` to `9`, and `{"show": " "}` to blank the digit.

{{< imgproc src="/tutorials/arm-clock/digits-strip.jpg" resize="1400x" declaredimensions=true alt="Ten crops of the front camera's image of the first digit, showing 0 to 9. Laid-flat arms draw each segment, upright arms show as short stubs at their mounts, and the 8 has a white bar across its middle." >}}

{{< checkpoint title="Milestone" >}}
`{"show": "0"}` returns `{"showing": "0", "arms_moved": 6}`, and the arms draw a 0.
Every digit matches its picture above, including the white bar in the middle of the 8.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "clock shows an error after saving" %}}
Open the **LOGS** tab and read the error.
An error about a required attribute, or about a digit needing six arms, means the attributes don't match the JSON above.
A Python error with a line number usually means part of the code was pasted in the wrong place.
Check that the `MODEL` line is still there and that the methods are indented under the class.
{{% /expand %}}

{{% expand "An arm draws the wrong segment" %}}
Either the arm is in the wrong place, or the arms are listed in the wrong order.
Check the arm's translation against the table in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/#check-the-arms-positions), and check that the `arms` list goes from `d1-arm-1` to `d1-arm-6`.
{{% /expand %}}

{{% expand "The command returns an error that an arm didn't reach its target" %}}
An arm was blocked for 30 seconds, usually by another arm you moved by hand from its **TEST** section.
Send `{"show": " "}`, which raises every arm, then send the digit again.
{{% /expand %}}

{{% expand "The 8 has no bar, or the bar falls to the floor" %}}
Check that `fill_position` in the `clock` attributes is `[-2.125, -0.03, 1.253]`, and that the ledge in `sim-world` is at `[-2.125, -0.03, 1.2]`.
If the bar lands in front of the wall, send `{"show": "0"}`, which puts the bar back behind the wall, then send `{"show": "8"}` again.
{{% /expand %}}

In the next phase, you add three more digits and a colon, and show a time on all four.

{{< workshop-nav >}}
