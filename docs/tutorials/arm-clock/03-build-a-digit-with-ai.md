---
title: "Phase 3: Build a digit with AI"
linkTitle: "3. Build a digit with AI"
weight: 30
type: "docs"
layout: "docs"
slug: "build-a-digit-with-ai"
description: "Describe a grid of five more arms to the Viam AI assistant or Claude Code, and check the configuration it writes."
capabilities: ["machine-config", "mcp", "hw-arm"]
diataxis: workshop
date: "2026-12-01"
workshop: "arm-clock"
phase: 3
phase_total: 7
time_estimate: "20 minutes"
prev: "/tutorials/arm-clock/pose-an-arm-as-a-segment/"
next: "/tutorials/arm-clock/draw-a-four/"
toc_hide: true
---

At the end of this phase, the first digit has all six of its arms on the wall.
The five new arms have the same configuration as `d1-arm-1` except for their names and positions, which is exactly the kind of repetitive work AI does well.
You describe the grid in a sentence, AI writes the configuration in the [Viam app](https://app.viam.com), and you check it against the positions the clock needs.
[Phase 6](/tutorials/arm-clock/build-the-four-digit-display/) does the same thing for 18 more arms.

## Ask AI to add five arms {#ask-ai-to-add-five-arms}

You can use either of two AI tools here.
The Viam AI assistant is built into the Viam app: it reads your machine's configuration, stages the changes it proposes, and changes nothing until you click **Save**.
Claude Code is an AI coding tool that runs in your terminal and reaches your machine through the [Viam MCP server](/reference/mcp/).
It writes changes to your machine's configuration as soon as you approve each one.
If you haven't used either, use the Viam AI assistant, because it needs no setup.

Both get the same request.
It names the pattern rather than every position: the AI works out each arm's translation from the first arm's position and the spacing.
The 750 mm spacing leaves a gap of about 250 mm between a laid-flat arm and its neighbor's mount.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. On your machine's page in the Viam app, click the **AI assistant** button (sparkle icon) at the bottom right.
1. In the input field, paste this request and click **Send**:

   ```text
   Add five more arms, d1-arm-2 to d1-arm-6, that are copies of d1-arm-1 with the same model, attributes, and frame orientation. Together with d1-arm-1 they form a grid of two columns and three rows on the wall, 750 mm apart, numbered left to right and top to bottom, with d1-arm-1 at the top left. Columns run along x and rows step down in z. Keep y at 0 for every arm.
   ```

1. When the assistant has staged the changes, review the five new arm cards, which the builder marks as modified.
1. Click **Save**.

{{% /tab %}}
{{% tab name="Claude Code" %}}

1. In a terminal, add the Viam MCP server to Claude Code:

   ```sh {class="command-line" data-prompt="$"}
   claude mcp add --transport http viam https://app.viam.com/mcp
   ```

1. Start Claude Code with `claude`, type `/mcp`, select `viam`, and sign in to Viam in the browser window that opens.
1. Paste this request, with your machine's name in place of `<machine-name>`:

   ```text
   On my Viam machine <machine-name>, add five more arms, d1-arm-2 to d1-arm-6, that are copies of d1-arm-1 with the same model, attributes, and frame orientation. Together with d1-arm-1 they form a grid of two columns and three rows on the wall, 750 mm apart, numbered left to right and top to bottom, with d1-arm-1 at the top left. Columns run along x and rows step down in z. Keep y at 0 for every arm.
   ```

1. Approve each configuration change Claude Code asks to make.

{{% /tab %}}
{{< /tabs >}}

{{< checkpoint >}}
The **CONFIGURE** tab lists `d1-arm-1` to `d1-arm-6`, and none of the new arm cards shows an error.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Check the arms' positions {#check-the-arms-positions}

AI can get a sign or a row wrong, and an arm in the wrong place breaks a digit in a way that's hard to spot later.

You can visually check using the **3D SCENE** tab by clicking on the arms and making sure the follow the pattern:

```text
1  2
3  4
5  6
```

{{< imgproc src="/tutorials/arm-clock/order-arms.png" resize="1200x" declaredimensions=true alt="A simulated wall with 6 arms on it and arm number 2 being highlighted." >}}

Check the frames now against the positions the code in [Phase 4](/tutorials/arm-clock/draw-a-four/) expects.

| Arm        | x (mm) | z (mm) |
| ---------- | ------ | ------ |
| `d1-arm-1` | -2500  | 2000   |
| `d1-arm-2` | -1750  | 2000   |
| `d1-arm-3` | -2500  | 1250   |
| `d1-arm-4` | -1750  | 1250   |
| `d1-arm-5` | -2500  | 500    |
| `d1-arm-6` | -1750  | 500    |

1. On the **CONFIGURE** tab, for each arm, check that its frame's `translation` matches the table, with `y` at 0.
1. Check that each arm's orientation is `"x": 0, "y": -1, "z": 0, "th": -90`, and that its attributes match `d1-arm-1`'s.
1. Fix any value that doesn't match, either by editing it or by telling the AI what's wrong, then save.
1. Open the `front-camera` card's **TEST** section.

The new arms start in their home position, bent out from the wall.
Leave them there for now.
An arm in its home position sticks out into its neighbors' segments, so laying another arm toward it from its card's **TEST** section can jam the two together.
The code in [Phase 4](/tutorials/arm-clock/draw-a-four/) raises every arm before it lays any of them down.

{{< checkpoint >}}
The camera image shows six arms on the left part of the wall in two columns and three rows, with even gaps between them.
If something's off, see [Troubleshooting](#troubleshooting).
{{< /checkpoint >}}

## Troubleshooting {#troubleshooting}

{{% expand "An arm is in the wrong place, or two arms overlap" %}}
Compare the arm's translation in the JSON with the table, and fix it.
A common mistake is a row that steps up in z instead of down, which puts arms above the wall.
{{% /expand %}}

{{% expand "An arm stops partway with an error that it didn't reach the target" %}}
Another arm is in the way, usually one still in its home position.
Move both arms to upright from their cards' **TEST** sections, `[0, 0, 170, 0, 0, 0]`, then try the move again.
{{% /expand %}}

{{% expand "Claude Code doesn't list the viam server, or a tool call fails with an authorization error" %}}
Run `/mcp` in Claude Code and check that `viam` is connected.
If it asks you to sign in, sign in again.
If a tool call returns an error with a link to Viam's terms of service, open the link and accept them.
{{% /expand %}}

In the next phase, you write the Python code that moves the six arms to draw any digit.

{{< workshop-nav >}}
