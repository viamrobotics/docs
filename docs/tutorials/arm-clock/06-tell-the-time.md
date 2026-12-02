---
title: "Phase 6: Tell the time"
linkTitle: "6. Tell the time"
weight: 60
type: "docs"
layout: "docs"
slug: "tell-the-time"
description: "Run background tasks in your inline module so the arms show the current time, redraw it every minute, and drop a block every second."
capabilities: ["inline-modules", "hw-arm"]
diataxis: workshop
date: "2026-12-01"
draft: true
workshop: "arm-clock"
phase: 6
phase_total: 6
time_estimate: "20 minutes"
prev: "/tutorials/arm-clock/build-the-four-digit-display/"
next: "/tutorials/arm-clock/wrap-up/"
toc_hide: true
---

At the end of this phase, your clock tells the time on its own.
The arms show the current time in 12-hour format and redraw it when the minute changes, and an orange block falls in front of the wall every second.
Until now, the `clock` module ran only when you sent it a command from the [Viam app](https://app.viam.com).
Here it starts two tasks that keep running in the background for as long as the module does.

## Add the seconds block {#add-the-seconds-block}

The seconds block is a prop, like the fill bars.
It starts on the floor behind the wall, out of the camera's view.
Once a second, the module moves it to a random spot 3 m up and 1.1 m out from the wall, clear of the arms, and lets gravity do the rest.
It takes about three quarters of a second to reach the floor, so it lands before the next drop.

1. On the **CONFIGURE** tab, click **JSON** in the left-hand menu.
1. In `sim-world`'s `props` list, add this entry after the last one, with a comma after the entry before it:

   ```json
   {
     "name": "seconds-block",
     "size": 0.12,
     "position": [0, 1.0, 0.06],
     "color": [1, 0.35, 0.1]
   }
   ```

1. Click **Save**.

{{< checkpoint >}}
The `sim-world` card shows no error, and the camera image hasn't changed, because the block is behind the wall.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Add the clock tasks {#add-the-clock-tasks}

A task is a piece of async Python code that runs alongside everything else in the module.
`asyncio.create_task` starts one and returns right away, so `new` can start two long-running loops and still finish.
`viam-server` calls `new` again after every configuration change, and calls `close` on the old copy of the service first, so `close` has to stop the tasks the old copy started.
Without that, every save would leave another clock running.

The code goes in three places.
First, paste these imports and settings below the `SHAPES` table you added in [Phase 4](/tutorials/arm-clock/draw-digits-from-python/), still above the `# IMPORTANT` comment:

```python
import random
import time
from datetime import datetime
from zoneinfo import ZoneInfo

# Where the seconds block starts each drop, in meters:
# anywhere across the display, 1.1 m out from the wall, 3 m up.
DROP_X = (-2.6, 2.6)
DROP_Y = -1.1
DROP_Z = 3.0
```

Next, find the `new` method, from its `@classmethod` line down to `return self`, and replace it with this version:

```python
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
        self.timezone = ZoneInfo(attrs["timezone"]) if attrs.get("timezone") else None
        self.seconds_block = attrs.get("seconds_block")
        self.showing = None
        self.tasks = []
        if attrs.get("run_clock"):
            self.tasks.append(asyncio.create_task(self.run_clock()))
            if self.seconds_block:
                self.tasks.append(asyncio.create_task(self.drop_seconds()))
        return self
```

Last, paste these methods at the end of the file, after `get_status`:

```python
    async def run_clock(self):
        while True:
            now = datetime.now(self.timezone)
            hour = now.hour % 12 or 12
            text = f"{hour:>2}:{now.minute:02}"
            if text != self.showing:
                try:
                    await self.show(text)
                    self.showing = text
                except Exception as err:
                    self.logger.error(f"Couldn't show {text}: {err}")
            await asyncio.sleep(1)

    async def drop_seconds(self):
        while True:
            await asyncio.sleep(1 - time.time() % 1)
            try:
                await self.world.do_command(
                    {
                        "command": "set_prop_pose",
                        "prop": self.seconds_block,
                        "position": [random.uniform(*DROP_X), DROP_Y, DROP_Z],
                        "orientation_wxyz": [1, 0, 0, 0],
                    }
                )
            except Exception as err:
                self.logger.error(f"Couldn't drop {self.seconds_block}: {err}")

    async def close(self):
        for task in self.tasks:
            task.cancel()
```

Here's what changed:

- `new` reads three more attributes: `run_clock`, `seconds_block`, and an optional `timezone`.
  When `run_clock` is `true`, it starts the clock task, and the seconds task if there's a seconds block.
- `run_clock` checks the time once a second.
  It shows the hour from 1 to 12 with no leading zero, so before 10 o'clock the first digit is blank and the text starts with a space.
  When the text differs from what's on the wall, it calls `show` and remembers the new text.
  It catches errors and logs them, so one failed move doesn't stop the clock; it tries again a second later.
- `drop_seconds` waits until the start of the next second, then moves the seconds block to a random spot above the floor.
  It runs separately from `run_clock`, so blocks keep falling while the arms redraw the time.
- `close` cancels both tasks.

{{< checkpoint >}}
The editor shows no red underlines in the code you pasted.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Start the clock {#start-the-clock}

The clock uses your computer's time zone unless you set `timezone` to a name from the [IANA time zone database](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones), such as `America/New_York`.
Leave it out to use the time your computer shows.

1. In the `clock` card's attributes, add these three lines after the opening `{`:

   ```json
   "run_clock": true,
   "seconds_block": "seconds-block",
   "timezone": "America/New_York",
   ```

1. Change `America/New_York` to your time zone, or delete that line.
1. Click **Save**.

Each redraw starts when the minute changes, and takes a few seconds while the arms move.

{{< checkpoint title="Milestone" >}}
Within about 10 seconds of saving, the arms show the current time, and an orange block falls in front of the wall every second.
When the minute changes, the arms that need to move redraw the last digit.
Your robot arm clock is running.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

To send your own digits again with `{"show": ...}`, set `run_clock` to `false` and save.
While the clock runs, it puts the time back on the wall at the next minute.

## Troubleshooting {#troubleshooting}

{{% expand "The clock shows the wrong hour" %}}
The clock uses `timezone` if it's set, and your computer's time zone if it isn't.
Check the `timezone` value, or delete it to use your computer's time.
An unknown time zone name makes the `clock` service fail to start, with an error on its card.
{{% /expand %}}

{{% expand "The arms don't move, but the block falls" %}}
Open the **LOGS** tab and look for an error that starts with `Couldn't show`.
An error that an arm didn't reach its target means an arm was blocked; the clock tries again a second later.
If the error repeats, set `run_clock` to `false`, send `{"show": "    "}` with four spaces to raise every arm, and set `run_clock` back to `true`.
{{% /expand %}}

{{% expand "The block doesn't fall" %}}
Check that `seconds_block` in the `clock` attributes matches the prop's name in `sim-world`, `seconds-block`.
Look on the **LOGS** tab for an error that starts with `Couldn't drop`.
{{% /expand %}}

{{% expand "clock shows an error after saving" %}}
A Python error with a line number usually means part of the code was pasted in the wrong place.
Check that there's only one `new` method, that it's the new version, and that the methods at the end of the file are indented under the class like `get_status`.
{{% /expand %}}

{{< workshop-nav >}}
