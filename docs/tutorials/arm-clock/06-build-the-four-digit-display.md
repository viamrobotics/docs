---
title: "Phase 6: Build the four-digit display"
linkTitle: "6. Build the four-digit display"
weight: 60
type: "docs"
layout: "docs"
slug: "build-the-four-digit-display"
description: "Have AI add 18 more arms and the clock's colon, then generate the four digits' entries with a function and show a time across them."
capabilities: ["machine-config", "mcp", "hw-arm"]
diataxis: workshop
date: "2026-12-01"
workshop: "arm-clock"
phase: 6
phase_total: 7
time_estimate: "20 minutes"
prev: "/tutorials/arm-clock/draw-any-digit/"
next: "/tutorials/arm-clock/tell-the-time/"
toc_hide: true
---

At the end of this phase, the wall holds a full clock: four digits of six arms each and a colon of two white blocks, showing `12:34`.
You have AI copy the first digit three times in the [Viam app](https://app.viam.com), then add the new digits to the `DIGITS` list in `clock.py`.
The rest of the code from [Phase 5](/tutorials/arm-clock/draw-any-digit/) works for any number of digits, so `DIGITS` is the only part you change.

## Ask AI to add three more digits {#ask-ai-to-add-three-more-digits}

Each new digit is a copy of the first, moved to the right: six arms, a ledge and a fill bar.
The digits are 1250 mm apart, except for a wider gap between the second and third digits that leaves room for the colon.
The colon is two fixed white cubes in that gap.
This request is longer than the one in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/) because it also copies props, which are in the world's configuration and use meters instead of millimeters.

Use the same AI tool as in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/).

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On your machine's page in the Viam app, click the **AI assistant** button (sparkle icon) at the bottom right.
1. In the input field, paste this request and click **Send**:

   ```text
   Copy the first digit of my clock three times. A digit is the six arms d1-arm-1 to d1-arm-6 plus the props d1-ledge and d1-fill in sim-world. Name the copies d2, d3 and d4, for example d2-arm-1 and d2-ledge. Keep everything the same except the x positions: add 1250 mm to every d1 arm's x for d2, 3000 mm for d3, and 4250 mm for d4. Shift each copied prop's x by the same amount, in meters. Also add two fixed white cube props to sim-world for the clock's colon: colon-top at [0, -0.1, 1.625] and colon-bottom at [0, -0.1, 0.875], with size 0.15 and color [1, 1, 1].
   ```

1. When the assistant has staged the changes, review the new arm cards and the `sim-world` card.
1. Click **Save**.

{{% /tab %}}
{{% tab name="Claude Code" %}}

1. Start Claude Code with `claude`.
1. Paste this request, with your machine's name in place of `<machine-name>`:

   ```text
   On my Viam machine <machine-name>, copy the first digit of my clock three times. A digit is the six arms d1-arm-1 to d1-arm-6 plus the props d1-ledge and d1-fill in sim-world. Name the copies d2, d3 and d4, for example d2-arm-1 and d2-ledge. Keep everything the same except the x positions: add 1250 mm to every d1 arm's x for d2, 3000 mm for d3, and 4250 mm for d4. Shift each copied prop's x by the same amount, in meters. Also add two fixed white cube props to sim-world for the clock's colon: colon-top at [0, -0.1, 1.625] and colon-bottom at [0, -0.1, 0.875], with size 0.15 and color [1, 1, 1].
   ```

1. Approve each configuration change Claude Code asks to make.

{{% /tab %}}
{{< /tabs >}}

{{< checkpoint >}}
The **CONFIGURE** tab lists 24 arms, from `d1-arm-1` to `d4-arm-6`, and none of their cards shows an error.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Check the new positions {#check-the-new-positions}

Check the AI's arithmetic before the arms move.
Within each digit, arms 1, 3 and 5 are in the left column and arms 2, 4 and 6 are 750 mm to the right, in the same rows as in [Phase 3](/tutorials/arm-clock/build-a-digit-with-ai/#check-the-arms-positions).

| Digit | Left column x (mm) | Right column x (mm) | Ledge and fill bar x (m) |
| ----- | ------------------ | ------------------- | ------------------------ |
| d1    | -2500              | -1750               | -2.125                   |
| d2    | -1250              | -500                | -0.875                   |
| d3    | 500                | 1250                | 0.875                    |
| d4    | 1750               | 2500                | 2.125                    |

1. On the **CONFIGURE** tab, click **JSON** in the left-hand menu.
1. Check each new arm's `translation` against the table, and that the z values match the first digit's.
1. In `sim-world`'s `props`, check that each new ledge's position is `[<x>, -0.03, 1.2]` and each fill bar's is `[<x>, 0.6, 0.05]`, with the x from the table, and that the ledges have `"fixed": true` and the fill bars don't.
1. Check that `colon-top` and `colon-bottom` have `"fixed": true`.
1. Fix any value that doesn't match, then save.

{{< checkpoint >}}
The camera image shows 24 arms across the wall in four groups of six, with two white squares in the wider gap in the middle.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Show a time {#show-a-time}

`show` draws one character per digit in `DIGITS`, so the list needs the three new digits.
Typing out three more entries like the one from [Phase 5](/tutorials/arm-clock/draw-any-digit/#draw-any-digit) means 18 more arm names, and a typo in any of them breaks a digit.
The names follow a pattern instead: digit 2's arms are `d2-arm-1` to `d2-arm-6`, and its fill bar is `d2-fill`.
A function, `digit(n)`, can build a digit's entry from its number, with f-strings putting `n` into each name.
The fill bars' x positions don't follow a pattern, because of the wider gap for the colon, so `FILL_X` lists each one, from the table above.
`show` ignores a colon in the text, because the colon blocks never move.

1. In `clock.py`, replace the `DIGITS` list and the comment above it, from `# The digits on the wall` down to the list's closing `]`, with:

   ```python
   # Where each digit's fill bar goes for an 8: x in meters, halfway between the
   # digit's two columns of arms, from the table in Phase 6.
   FILL_X = {1: -2.125, 2: -0.875, 3: 0.875, 4: 2.125}


   def digit(n):
       """Digit n's six arms in order, its fill bar, and where the bar goes for an 8."""
       return {
           "arms": [f"d{n}-arm-{i}" for i in range(1, 7)],
           "fill": f"d{n}-fill",
           "fill_position": [FILL_X[n], -0.03, 1.253],
       }


   # The digits on the wall, from left to right.
   DIGITS = [digit(1), digit(2), digit(3), digit(4)]
   ```

1. In the `robot-arm-clock` folder you set up in [Phase 4](/tutorials/arm-clock/draw-a-four/#set-up-the-project), run:

   ```sh {class="command-line" data-prompt="$"}
   uv run clock.py 12:34
   ```

All 24 arms move together, so the whole display takes no longer to draw than one digit.

{{< checkpoint >}}
The script prints `Showing '12:34'.`, and the camera image shows `12:34`.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "An arm or a colon block is in the wrong place" %}}
Compare its position in the JSON with the table and fix it.
Props use meters and arms use millimeters, so a prop at x = 1250 instead of 1.25 is far off the side of the wall.
{{% /expand %}}

{{% expand "The script stops with ValueError: Can't show" %}}
The text needs one character for each digit in `DIGITS`, not counting the colon.
Check that `DIGITS` lists four digits, and send four characters, such as `12:34`, or a space followed by `9:41` in quotes: `uv run clock.py " 9:41"`.
{{% /expand %}}

{{% expand "The arms move more slowly than before" %}}
MuJoCo runs on the CPU of the computer that runs `viam-server`, and 24 arms take more work to simulate than six.
In the `sim-world` card, send `{"command": "status"}` from **DoCommand**: `real_time_factor` near `1.0` means the simulation keeps up with real time, and a lower number means it's running slower.
If `viam-server` runs on your computer, close other programs that use a lot of CPU.
{{% /expand %}}

In the next phase, the clock reads the time and redraws itself every minute.

{{< workshop-nav >}}
