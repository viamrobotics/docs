---
title: "fake"
linkTitle: "fake"
weight: 20
type: "docs"
description: "Configure the fake board model to test code that uses GPIO pins, analog readers, and digital interrupts without physical hardware."
capabilities: ["hw-compute"]
diataxis: reference
images: ["/icons/components/board.svg"]
tags: ["board", "components"]
aliases:
  - "/operate/reference/components/board/fake/"
  - "/components/board/fake/"
  - "/reference/components/board/fake/"
component_description: "A model used for testing, with no physical hardware."
# SMEs: Gautham, Rand
---

The `fake` board simulates a board with no physical hardware. Use it to test integrating a board into your machine.

Configure a `fake` board:

{{< tabs name="Configure a fake board" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "components": [
    {
      "name": "<your-fake-board-name>",
      "model": "fake",
      "api": "rdk:component:board",
      "attributes": {
        "fail_new": <boolean>
      },
      "depends_on": []
    }
  ]
}
```

{{% /tab %}}
{{< /tabs >}}

The following attributes are available for `fake` boards:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `fail_new` | bool | Optional | If `true`, the board's configuration fails validation, so the board doesn't start. Use this to test how your machine handles a board that fails to start. Default: `false`. |
| `analogs` | object | Optional | Simulated analog readers. See [configuration info](#analogs). |
| `digital_interrupts` | object | Optional | Simulated digital interrupts. See [configuration info](#digital_interrupts). |

## Attribute configuration

### `analogs`

Each analog reader you configure on a `fake` board returns simulated values, so you can test code that reads analog inputs without wiring an analog-to-digital converter (ADC):

- On any pin other than `"1"`, each read returns the next value in a sequence that counts up from 1 to 1000, then wraps around to 0.
- On pin `"1"`, each read returns the last value written to the analog with the board API's [`WriteAnalog()`](/reference/apis/components/board/#writeanalog), or `0` if nothing has been written.

To add analog readers, add `analogs` to the `attributes` of your board's JSON configuration:

{{< tabs name="Configure a fake analog reader" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
// "attributes": { ... ,
"analogs": [
  {
    "name": "<your-analog-reader-name>",
    "pin": "<pin-number>"
  }
]
```

{{% /tab %}}
{{% tab name="JSON Example" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "components": [
    {
      "name": "your-fake-board",
      "model": "fake",
      "api": "rdk:component:board",
      "attributes": {
        "fail_new": false,
        "analogs": [
          {
            "name": "counter",
            "pin": "0"
          },
          {
            "name": "settable",
            "pin": "1"
          }
        ]
      }
    }
  ]
}
```

{{% /tab %}}
{{< /tabs >}}

The following properties are available for `analogs`:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `name` | string | **Required** | Your name for the analog reader. |
| `pin` | string | Optional | The simulated pin. Pin `"1"` returns the last written value; any other pin returns an incrementing value. |
| `average_over_ms` | int | Optional | Accepted for compatibility with other board models. The `fake` board ignores it. |
| `samples_per_sec` | int | Optional | Accepted for compatibility with other board models. The `fake` board ignores it. |

### `digital_interrupts`

[Interrupts](https://en.wikipedia.org/wiki/Interrupt) are a method of signaling precise state changes.
On a `fake` board, digital interrupts return simulated values, so you can test code that reads interrupts without wiring GPIO pins:

- On pin `"0"`, each call to the board API's [`GetDigitalInterruptValue()`](/reference/apis/components/board/#getdigitalinterruptvalue) returns a count that increases by one.
- On any other pin, it returns `0`.

[`StreamTicks()`](/reference/apis/components/board/#streamticks) works on any configured interrupt, whatever its pin: about every 0.7 seconds, the board sends a tick that is randomly high or low.

To add digital interrupts, add `digital_interrupts` to the `attributes` of your board's JSON configuration:

{{< tabs name="Configure a fake digital interrupt" >}}
{{% tab name="JSON Template" %}}

```json {class="line-numbers linkable-line-numbers"}
// "attributes": { ... ,
"digital_interrupts": [
  {
    "name": "<your-digital-interrupt-name>",
    "pin": "<pin-number>"
  }
]
```

{{% /tab %}}
{{% tab name="JSON Example" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "components": [
    {
      "name": "your-fake-board",
      "model": "fake",
      "api": "rdk:component:board",
      "attributes": {
        "fail_new": false,
        "digital_interrupts": [
          {
            "name": "counting-interrupt",
            "pin": "0"
          },
          {
            "name": "zero-interrupt",
            "pin": "15"
          }
        ]
      }
    }
  ]
}
```

{{% /tab %}}
{{< /tabs >}}

The following properties are available for `digital_interrupts`:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `name` | string | **Required** | Your name for the digital interrupt. |
| `pin` | string | **Required** | The simulated pin. Pin `"0"` returns an incrementing count; any other pin returns `0`. |

## Test the board

Once your board is configured, find its card on the **CONFIGURE** tab, expand **Test**, and use the controls under **Control**.
The same controls are in the **Test** section of the board's card on the [**CONTROL**](/monitor/default-interface/#web-ui) tab.
They read and write one pin at a time:

1. In **Pin**, enter the pin to test.
1. Under **Pin type**, select **GPIO** or **Analog**.
1. Under **Mode**, select **Read** or **Write**.

The fields shown next depend on the pin type and mode:

<!-- prettier-ignore -->
| Pin type | Mode | Fields |
| -------- | ---- | ------ |
| GPIO | Write | **State**: select **High** or **Low**, then click **Set**. <br> **PWM duty cycle**: enter a percentage from 0 to 100, then click **Set**. <br> **PWM frequency**: enter a frequency in hertz, then click **Set**. |
| GPIO | Read | Click **Get** next to **State**, **PWM duty cycle**, or **PWM frequency** to read the pin's current value. **PWM duty cycle** is read as a fraction from 0 to 1, so a duty cycle written as `50` reads as `0.5`. |
| Analog | Write | **Value**: enter a value, then click **Set**. |
| Analog | Read | Click **Get** next to **Value** to read the analog. |

On a `fake` board:

- **GPIO pins** don't need to be configured. Enter any pin name, and the board stores the state, PWM duty cycle, and PWM frequency you write to it, so a read returns the last value written. Setting the state to **High** or **Low** resets that pin's PWM duty cycle and frequency to `0`.
- **Analog pins** must be configured in `analogs`. In **Pin**, enter the analog's `name`, not its `pin`. Reads follow the [`analogs` behavior](#analogs) above: values you write are only read back from the analog configured on pin `"1"`.
- **Digital interrupts** don't appear in these controls. To test them, call [`GetDigitalInterruptValue()`](/reference/apis/components/board/#getdigitalinterruptvalue) or [`StreamTicks()`](/reference/apis/components/board/#streamticks) from the SDK.
