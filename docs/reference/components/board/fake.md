---
title: "fake"
linkTitle: "fake"
weight: 20
type: "docs"
description: "Reference for the fake board model. Fake board."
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

Add `analogs` to the `attributes` of your board by following the **Config Builder** instructions or by adding the following to your board's JSON configuration:

{{< tabs name="Configure a fake analog reader" >}}
{{% tab name="Config Builder" %}}

On your board's panel, click **Show more**, then select **Add analogs**.
Assign a name to your analog, then fill in the properties outlined below.

{{% /tab %}}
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

#### Test `analogs`

{{< readfile "/static/include/components/board/test-board-analogs.md" >}}

### `digital_interrupts`

[Interrupts](https://en.wikipedia.org/wiki/Interrupt) are a method of signaling precise state changes.
On a `fake` board, digital interrupts return simulated values, so you can test code that reads interrupts without wiring GPIO pins:

- On pin `"0"`, each call to the board API's [`GetDigitalInterruptValue()`](/reference/apis/components/board/#getdigitalinterruptvalue) returns a count that increases by one.
- On any other pin, it returns `0`.

Add `digital_interrupts` to the `attributes` of your board by following the **Config Builder** instructions, or by adding the following to your board's JSON configuration:

{{< tabs name="Configure a fake digital interrupt" >}}
{{% tab name="Config Builder" %}}

On your board's panel, click **Show more**, then select **Add digital_interrupts**.
Assign a name to your digital interrupt, then enter a pin number.

{{% /tab %}}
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

#### Test `digital_interrupts`

{{< readfile "/static/include/components/board/test-board-digital-interrupts.md" >}}
