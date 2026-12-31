---
title: "Trigger configuration"
linkTitle: "Trigger configuration"
weight: 60
type: "docs"
tags: ["data management", "trigger", "webhook", "push notification"]
description: "Detailed information about how to configure triggers, webhooks, and push notifications."
capabilities: ["triggers-alerts"]
diataxis: how-to
date: "2025-05-05"
updated: "2025-09-18"
aliases:
  - /data-ai/reference/triggers-configuration/
  - /reference/configuration/triggers/
---

Triggers can alert you by email, webhook, or push notification when any of the following events occur:

- [Machine telemetry data syncs from your local device to the Viam cloud](/monitor/alert/)
- [Data syncs from a machine](/data/trigger-on-data/)
- [A vision service detects a specified object or classifies a specified label](/vision/object-detection/alert-on-detections/)
- [Machine logs contain errors, warnings, or info logs](/monitor/alert/)

This page provides a reference for the Trigger attributes.
For step-by-step configuration information, see the preceding links instead.

## JSON configuration templates

### Part status trigger template

The following template demonstrates the structure of a JSON configuration for a trigger that alerts when a part is online or offline:

```json {class="line-numbers linkable-line-numbers"}
"triggers": [
  {
    "name": "<trigger name>",
    "event": {
      "type": "part_online|part_offline"
    },
     "notifications": [
      {
        "type": "<webhook|email|push>",
        "value": "<webhook URL, email address, or all_machine_owners>"
      }
     ]
  }
]
```

Part status triggers fire on every state transition.
Viam sends a notification each time the part comes online or goes offline.

### Data sync trigger template

The following template demonstrates the structure of a JSON configuration for a trigger that alerts when data syncs to the Viam cloud:

```json {class="line-numbers linkable-line-numbers"}
"triggers": [
  {
    "name": "<trigger name>",
    "event": {
      "type": "part_data_ingested",
      "data_ingested": {
        "data_types": ["binary", "tabular", "file", "unspecified"]
      }
    },
    "notifications": [
      {
        "type": "<webhook|email|push>",
        "value": "<webhook URL, email address, or all_machine_owners>",
        "seconds_between_notifications": <number of seconds>
      }
    ]
  }
]
```

### Conditional trigger template

The following template demonstrates the structure of a JSON configuration for a conditional trigger:

```json {class="line-numbers linkable-line-numbers"}
"triggers": [
    {
      "name": "<trigger name>",
      "event": {
        "type": "conditional_data_ingested",
        "conditional": {
          "data_capture_method": "<component>:<name-of-component>:<method>",
          "conditions": {
            "evals": [
              {
                "operator": "<lt|gt|lte|gte|eq|neq|regex>",
                "value": <object, string, bool, regex, or int>
              }
            ]
          }
        }
      },
      "notifications": [
        {
          "type": "<webhook|email>",
          "value": "<webhook URL or email address or all_machine_owners>",
          "seconds_between_notifications": <number of seconds>
        }
      ]
    }
]
```

### Machine logs trigger template

```json {class="line-numbers linkable-line-numbers"}
"triggers": [
  {
    "name": "<trigger name>",
    "event": {
      "type": "conditional_logs_ingested",
      "log_levels": [
          "error",
          "warn",
          "info"
        ],
      "log_message_regex": "<optional regular expression>"
    },
    "notifications": [
      {
        "type": "<webhook|email>",
        "value": "<webhook URL or email address or all_machine_owners>"
      }
    ]
  }
]
```

## Trigger attributes

Triggers support the following attributes:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `name` | string | **Required** | The name of the trigger |
| `event` | object | **Required** | The trigger event object, which contains the following fields: <ul><li>`type`: The type of the event to trigger on. Options: <ul><li>`part_data_ingested`: fire when data syncs</li> <li>`conditional_data_ingested`: fire when data that meets a certain condition syncs</li> <li>`part_online`: fire when the part is online</li> <li>`part_offline`: fire when the part is offline</li> <li>`conditional_logs_ingested`: check every hour and fire if logs of the specified log level are present</li></ul></li><li>`data_types`: Required with `type` `part_data_ingested`. An array of data types that trigger the event. Options: `binary`, `tabular`, `file`, `unspecified`. </li><li> `conditional`: Required when `type` is `conditional_data_ingested`. For more information about this field, see [Conditional attributes](/reference/triggers/#conditional-attributes). </li><li> `log_levels`: Required when `type` is `conditional_logs_ingested`. An array of log levels. Options: `error`, `warn`, `info`. </li><li> `log_message_regex`: Optional with `type` `conditional_logs_ingested`. A regular expression in [Go syntax](https://pkg.go.dev/regexp/syntax). When set, the trigger only fires for logs at the specified levels whose message matches the expression anywhere in the text. If the expression does not compile, the trigger ignores it and filters by log level only. </li></ul> |
| `notifications` | object | **Required** | The notifications object, which contains the following fields: <ul><li>`type`: The type of the notification. Options: `webhook`, `email`, `push`</li><li>`value`: The URL to send the request to, the email address to notify, or `all_machine_owners` to notify all machine owners.</li><li>`seconds_between_notifications`: The interval between notifications in seconds. This field is ignored for `part_online` and `part_offline` triggers, which fire on every state transition. It is also ignored for `conditional_logs_ingested` triggers, where the check interval is always one hour.</li><li>`auth`: Optional. Authentication credentials for webhook notifications. Currently supports HTTP basic authentication. See [Basic authentication](#basic-authentication).</li><li>`application`: Required when `type` is `push`. The application ID for push notifications. Use `com.viam.viammobile` for the Viam mobile app, or provide your own custom application ID. To use a custom application ID, you must first upload your Firebase credentials to Viam with the [`organizations firebase-config set`](/cli/reference/#organizations-firebase-config-set) CLI command. For the full setup flow, see [Set up custom push notifications](/monitor/custom-push-notifications/).</li></ul> For more information on webhooks, see [Webhook attributes](#webhook-attributes). For push notifications, the recipient specified in `value` must be a machine owner or operator, and the recipient must have accepted push notification permissions for the application. |
| `notes` | string | Optional | Descriptive text to document the purpose, configuration details, or other important information about this trigger. |

## Conditional attributes

The `conditional` object for the `conditional_data_ingested` trigger type includes the following attributes:

<!-- prettier-ignore -->
| Name | Type | Required? | Description |
| ---- | ---- | --------- | ----------- |
| `data_capture_method` | string | **Required** | The method of data capture to trigger on. <br> Example: `sensor:<name-of-component>:Readings`. |
| `conditions` | object | Optional | Conditions that, when true, fire the trigger. Evaluated each time data syncs from the linked component. When this object is empty or not present, the trigger fires each time data syncs from the linked component. <br> Options: <ul><li>`evals`:<ul><li>`operator`: Logical operator for the condition. </li><li>`value`: An object containing a single field and value. The field specifies the path, in the synced data, to the left operand of the conditional. For nested fields, use periods as separators or define the nested structure in JSON. The value specifies an object, string, boolean, regular expression, or integer used as a right operand in the conditional. </li></ul></li></ul> |

The `operator` attribute supports the following values:

| Name    | Description                |
| ------- | -------------------------- |
| `lt`    | less than                  |
| `gt`    | greater than               |
| `lte`   | less than or equal to      |
| `gte`   | greater than or equal to   |
| `eq`    | equal to                   |
| `neq`   | not equal to               |
| `regex` | matches regular expression |

`regex` works only on a sensor's `Readings`.
The other capture methods that take conditions, such as a servo's `Position` or a component's `GetWorldPose`, take the other six operators.
If a condition uses an operator its method doesn't take, none of the conditional data triggers on that component and method fire.

### Example

The following condition defines a trigger that fires based on the value of the `cpu` field of synced data:

```json {class="line-numbers linkable-line-numbers"}
"conditions": {
  "evals": [
    {
      "operator": "gt",
      "value": {
        "cpu": 50
      }
    }
  ]
}
```

The following sensor reading fires the trigger, since `80 > 50` is `true`:

```json {class="line-numbers linkable-line-numbers"}
{
  "readings": {
    "cpu": 80
  }
}
```

### Nested key example

The following condition defines a trigger that fires based on a value nested in the `coordinate.latitude` field of synced data:

```json {class="line-numbers linkable-line-numbers"}
"conditions": {
  "evals": [
    {
      "operator": "lt",
      "value": {
        "coordinate": {
          "latitude": 50
        }
      }
    }
  ]
}
```

The following sensor reading fires the trigger, since `40 < 50` is `true`:

```json {class="line-numbers linkable-line-numbers"}
{
  "readings": {
    "coordinate": {
      "latitude": 40
    }
  }
}
```

## Webhook attributes

### Basic authentication

You can optionally enable HTTP basic authentication for webhook notifications.
When enabled, Viam includes an `Authorization` header with each webhook request using the username and password you provide.

To configure basic authentication, add the `auth` field to a webhook notification in your trigger's JSON configuration:

```json {class="line-numbers linkable-line-numbers"}
{
  "type": "webhook",
  "value": "https://example.com/my-webhook",
  "seconds_between_notifications": 60,
  "auth": {
    "basic": {
      "username": "<your username>",
      "password": "<your password>"
    }
  }
}
```

Both `username` and `password` are required when basic authentication is enabled.

You can also enable basic authentication in the Viam app by checking **Use basic authentication** on the webhook configuration and entering the username and password.

{{< alert title="Note" color="note" >}}
Public fragments cannot contain webhook basic authentication credentials.
If you need to use basic authentication on a webhook in a fragment, make the fragment private.
{{< /alert >}}

### Request types

When an event occurs, Viam sends an HTTP request to the URL you specified for the trigger:

<!-- prettier-ignore -->
| Trigger type | HTTP Method |
| ------------ | ----------- |
| `part_data_ingested` | POST |
| `conditional_data_ingested` | POST |
| `part_online` | GET |
| `part_offline` | GET |

A [test notification](/monitor/alert/#test-a-trigger), sent with **Send test** on the trigger card, adds the query parameter `test=true` to the URL, so your function can tell it apart from a real event.

### Headers

The request includes the following headers:

<!-- prettier-ignore -->
| Header Key | Description | Trigger types |
| ---------- | ----------- | ------------- |
| `Org-Id` | The ID of the organization that triggered the request. | all |
| `Organization-Name` | The name of the organization that triggered the request. | `part_online`, `part_offline` |
| `Location-Id` | The location of the machine that triggered the request. | all |
| `Location-Name` | The location of the machine that triggered the request. | `part_online`, `part_offline` |
| `Part-Id` | The part of the machine that triggered the request. | all |
| `Machine-Name` | The name of the machine that triggered the request. | `part_online`, `part_offline` |
| `Robot-Id` | The ID of the machine that triggered the request. | all |

### Body

The request body includes the following data:

<!-- prettier-ignore -->
| Data Key | Description | Trigger types |
| -------- | ----------- | ------------- |
| `component_name` | The name of the component for which data was ingested. | `part_data_ingested`, `conditional_data_ingested` |
| `component_type` | The type of component for which data was ingested. | `part_data_ingested`, `conditional_data_ingested` |
| `method_name` | The name of the method from which data was ingested. | `part_data_ingested`, `conditional_data_ingested` |
| `min_time_received` | Indicates the earliest time a piece of data was received. | `part_data_ingested` |
| `max_time_received` | Indicates the latest time a piece of data was received. | `part_data_ingested` |
| `machine_name` | The name of the machine that triggered the request. | `part_data_ingested`, `conditional_data_ingested` |
| `location_name` | The location of the machine that triggered the request. | `part_data_ingested`, `conditional_data_ingested` |
| `org_name` | The name of the organization that triggered the request. | `part_data_ingested`, `conditional_data_ingested` |
| `file_id` | The ID of the file that was ingested. | `part_data_ingested` |
| `trigger_condition` | The condition that triggered the request. | `conditional_data_ingested` |
| `data` | The ingested sensor data. Includes `metadata` with `received_at` and `requested_at` timestamps and `data` in the form `map[string]any`. | `part_data_ingested`, `conditional_data_ingested` (sensor data) |

### Example cloud function

If you are using a cloud function or lambda to process the request from `viam-server`, you can use this template.

The following example function prints the received headers:

{{< tabs >}}
{{% tab name="Flask" %}}

```python {class="line-numbers linkable-line-numbers"}
from flask import Flask, request

app = Flask(__name__)


@app.route("/", methods=['GET', 'POST'])
def trigger():
    headers = request.headers
    data = {}
    if request.data:
        data = request.json
        # For logs the return type is an array
        if isinstance(data, list):
            data = {"logs": data}
    payload = {
        "Org-Id": headers.get('org-id', 'no value'),
        "Organization-Name": headers.get('organization-name', '') or
        data.get('org_name', 'no value'),
        "Location-Id": headers.get('location-id', 'no value'),
        "Location-Name": headers.get('location-name', '') or
        data.get('location_name', 'no value'),
        "Part-Id": headers.get('part-id', 'no value'),
        "Part-Name": headers.get('part-name', 'no value'),
        "Robot-Id": headers.get('robot-id', 'no value'),
        "Machine-Name": headers.get('machine-name', '') or
        data.get('machine_name', 'no value'),
        "Component-Type": data.get('component_type', 'no value'),
        "Component-Name": data.get('component_name', 'no value'),
        "Method-Name": data.get('method_name', 'no value'),
        "Min-Time-Received": data.get('min_time_received', 'no value'),
        "Max-Time-Received": data.get('max_time_received', 'no value'),
        "Data-Type": data.get('data_type', 'no value'),
        "File-Id": data.get('file_id', 'no value'),
        "Trigger-Condition": data.get("trigger_condition", 'no value'),
        "Data": data.get('data', 'no value'),
        "Logs": data.get('logs', 'no value')
    }
    print(payload)

    return payload


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
```

{{% /tab %}}
{{% tab name="functions_framework" %}}

```python {class="line-numbers linkable-line-numbers"}
import functions_framework
import requests
import time


@functions_framework.http
def hello_http(request):
    headers = request.headers
    data = {}
    if request.data:
        data = request.json
        # For logs the return type is an array
        if isinstance(data, list):
            data = {"logs": data}
    payload = {
        "Org-Id": headers.get("org-id", "no value"),
        "Organization-Name": headers.get("organization-name", "")
        or data.get("org_name", "no value"),
        "Location-Id": headers.get("location-id", "no value"),
        "Location-Name": headers.get("location-name", "")
        or data.get("location_name", "no value"),
        "Part-Id": headers.get("part-id", "no value"),
        "Part-Name": headers.get("part-name", "no value"),
        "Robot-Id": headers.get("robot-id", "no value"),
        "Machine-Name": headers.get("machine-name", "")
        or data.get("machine_name", "no value"),
        "Component-Type": data.get("component_type", "no value"),
        "Component-Name": data.get("component_name", "no value"),
        "Method-Name": data.get("method_name", "no value"),
        "Min-Time-Received": data.get("min_time_received", "no value"),
        "Max-Time-Received": data.get("max_time_received", "no value"),
        "Data-Type": data.get("data_type", "no value"),
        "File-Id": data.get('file_id', "no value"),
        "Trigger-Condition": data.get("trigger_condition", "no value"),
        "Data": data.get('data', 'no value'),
        "Logs": data.get('logs', 'no value')
    }
    print(payload)

    return 'Received headers: {}'.format(payload)
```

{{% /tab %}}
{{< /tabs >}}

### Troubleshooting

If the HTTP request Viam sends results in an error, you can see this error logged in the machine logs.

To check a webhook without waiting for the event, [send a test](/monitor/alert/#test-a-trigger) from the trigger card: the card shows each recipient's error instead of logging it.

For example:

```txt
9/18/2025, 12:52:59 PM error app.trigger.trigger-1     Trigger failed to notify https://testurl.com for robotPartId abc1234d-1a23-1a23-123a-1abc23d45e67. Component: N/A, Method: N/A, TriggerType: part_online, NotificationType: webhook, Error: received unretryable status code: 404 in webhook response, ResponseCode: 404
```
