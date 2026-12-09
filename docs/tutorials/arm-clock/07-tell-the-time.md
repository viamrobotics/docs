---
title: "Phase 7: Tell the time"
linkTitle: "7. Tell the time"
weight: 70
type: "docs"
layout: "docs"
slug: "tell-the-time"
description: "Run two asyncio tasks at once so the arms show the current time, redraw it every minute, and drop a block every second."
capabilities: ["sdks", "hw-arm"]
diataxis: workshop
date: "2026-12-01"
workshop: "arm-clock"
phase: 7
phase_total: 7
time_estimate: "20 minutes"
prev: "/tutorials/arm-clock/build-the-four-digit-display/"
next: "/tutorials/arm-clock/wrap-up/"
toc_hide: true
---

At the end of this phase, your clock tells the time on its own.
The arms show the current time in 12-hour format and redraw it when the minute changes, and an orange block falls in front of the wall every second.
Until now, your script drew one piece of text and stopped.
Here it keeps running and does two jobs at once, while you watch the clock in the [Viam app](https://app.viam.com).

## Add the seconds block {#add-the-seconds-block}

The seconds block is a prop, like the fill bars.
It starts on the floor behind the wall, out of the camera's view.
Once a second, the script moves it to a random spot 3 m up and 1.1 m out from the wall, clear of the arms, and lets gravity do the rest.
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

## Add the clock code {#add-the-clock-code}

The clock does two jobs at the same time: it redraws the time when the minute changes, which takes up to 17 seconds, and it drops the seconds block every second.
Each job is a loop, and the script runs both at once as asyncio tasks.
A task is a piece of async Python code that runs alongside the rest of the script; `asyncio.create_task` starts one and returns right away.
While `run` waits for the arms to finish a redraw, the seconds task keeps dropping blocks.

The code goes in four places in `clock.py`.
First, add these imports below `import sys`, at the top of the file:

```python
import random
import time
from datetime import datetime
from zoneinfo import ZoneInfo
```

Next, paste these settings below the `SHAPES` table:

```python
# The clock's time zone, such as "America/New_York". None uses your computer's.
TIMEZONE = None

# The seconds block, and where it starts each drop, in meters:
# anywhere across the display, 1.1 m out from the wall, 3 m up.
SECONDS_BLOCK = "seconds-block"
DROP_X = (-2.6, 2.6)
DROP_Y = -1.1
DROP_Z = 3.0
```

Then, paste these methods at the end of the `Clock` class, below the `show` method and above `async def connect():`:

```python
    async def run(self):
        """Show the time, redraw it when the minute changes, and drop the seconds block."""
        zone = ZoneInfo(TIMEZONE) if TIMEZONE else None
        seconds = asyncio.create_task(self.drop_seconds())
        showing = None
        try:
            while True:
                now = datetime.now(zone)
                hour = now.hour % 12 or 12
                text = f"{hour:>2}:{now.minute:02}"
                if text != showing:
                    try:
                        await self.show(text)
                        showing = text
                        print(f"Showing {text}")
                    except Exception as err:
                        print(f"Couldn't show {text}: {err}")
                await asyncio.sleep(1)
        finally:
            seconds.cancel()

    async def drop_seconds(self):
        """Drop the seconds block from a random spot at the start of every second."""
        while True:
            await asyncio.sleep(1 - time.time() % 1)
            try:
                await self.world.do_command(
                    {
                        "command": "set_prop_pose",
                        "prop": SECONDS_BLOCK,
                        "position": [random.uniform(*DROP_X), DROP_Y, DROP_Z],
                        "orientation_wxyz": [1, 0, 0, 0],
                    }
                )
            except Exception as err:
                print(f"Couldn't drop {SECONDS_BLOCK}: {err}")
```

Last, replace the whole `main` function with this version:

```python
async def main():
    robot = await connect()
    try:
        clock = Clock(robot)
        if len(sys.argv) > 1:
            await clock.show(sys.argv[1])
            print(f"Showing {sys.argv[1]!r}.")
        else:
            await clock.run()
    finally:
        await robot.close()
```

Here's what changed:

- `run` checks the time once a second.
  It shows the hour from 1 to 12 with no leading zero, so before 10 o'clock the first digit is blank and the text starts with a space.
  When the text differs from what's on the wall, it calls `show` and remembers the new text.
  It catches errors and prints them, so one failed move doesn't stop the clock; it tries again a second later.
  When `run` stops, it cancels the seconds task too.
- `drop_seconds` waits until the start of the next second, then moves the seconds block to a random spot above the floor.
  It runs as its own task, so blocks keep falling while the arms redraw the time.
- `main` still draws the text you give it, so `uv run clock.py 12:34` works as before.
  With no text, it runs the clock instead.

## Start the clock {#start-the-clock}

The clock uses your computer's time zone unless you set `TIMEZONE` to a name from the [IANA time zone database](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones), such as `"America/New_York"`.
Leave it as `None` to use the time your computer shows.

The clock runs for as long as the script does, so leave the terminal open.

1. Optional: in `clock.py`, set `TIMEZONE` to your time zone's name, in quotes.
1. Run the script with no text:

   ```sh {class="command-line" data-prompt="$"}
   uv run clock.py
   ```

1. Watch the `front-camera` card's **TEST** section in the Viam app.
1. When you're done, press **Ctrl+C** in the terminal to stop the clock.

Each redraw starts when the minute changes, and takes 5 to 18 seconds while the arms move.

{{< checkpoint title="Milestone" >}}
Within about 20 seconds, the script prints `Showing` and the current time, the arms show it, and an orange block falls in front of the wall every second.
When the minute changes, the arms redraw the time, and the script prints the new time.
**Ctrl+C** prints `Stopped.`, and the block stops falling.
Your robot arm clock is running.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "The clock shows the wrong hour" %}}
The clock uses `TIMEZONE` if it's set, and your computer's time zone if it's `None`.
Check the `TIMEZONE` value, or set it back to `None`.
An unknown time zone name stops the script with a `ZoneInfoNotFoundError`.
{{% /expand %}}

{{% expand "The arms don't move, but the block falls" %}}
Look in the terminal for a line that starts with `Couldn't show`.
An error that an arm didn't reach its target means an arm was blocked; the clock tries again a second later.
If the error repeats, press **Ctrl+C**, run `uv run clock.py "    "` with four spaces to raise every arm, then start the clock again.
{{% /expand %}}

{{% expand "The block doesn't fall" %}}
Check that `SECONDS_BLOCK` in `clock.py` matches the prop's name in `sim-world`, `seconds-block`.
Look in the terminal for a line that starts with `Couldn't drop`.
{{% /expand %}}

{{% expand "Python reports an error with a line number" %}}
Part of the code was probably pasted in the wrong place.
Check that the new methods are indented by four spaces, like `show`, and that there's only one `main` function.
Compare your file with `solution.py` in the companion repo.
{{% /expand %}}

{{< workshop-nav >}}
