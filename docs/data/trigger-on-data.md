---
linkTitle: "Trigger on events"
title: "Trigger on data events"
weight: 56
layout: "docs"
type: "docs"
description: "Use triggers to send email, webhook, or push notifications when data from the machine is synced."
capabilities: ["triggers-alerts"]
diataxis: how-to
date: "2025-09-12"
aliases:
---

Get alerted when your robot's data meets a condition. Triggers send webhooks, email notifications, or push notifications to a mobile app when events occur on a machine, so you can respond to temperature spikes, low battery, detection results, or connectivity changes without polling.

Triggers are configured in the machine's config and are scoped to that machine. Each trigger fires when its event occurs on the specific machine it is configured on.

## Trigger types

Viam supports five trigger types:

| Type                       | Event JSON value            | Fires when                                                                |
| -------------------------- | --------------------------- | ------------------------------------------------------------------------- |
| Data synced                | `part_data_ingested`        | Any data syncs from the machine to the cloud.                             |
| Conditional data ingestion | `conditional_data_ingested` | Synced data meets a specified condition (key, operator, value).           |
| Part online                | `part_online`               | The machine part comes online.                                            |
| Part offline               | `part_offline`              | The machine part goes offline.                                            |
| Conditional logs ingestion | `conditional_logs_ingested` | Machine logs contain errors, warnings, or info messages (checked hourly). |

For the full attribute reference for all trigger types, see [Trigger configuration](/reference/triggers/).

## Configure a trigger

{{< tabs >}}
{{% tab name="Builder mode" %}}

1. Go to the **CONFIGURE** tab of your machine.
   Click the **+** (Create) button in the left side menu and select **Trigger**.

1. Enter a name and click **Create**.

1. In the **Type** dropdown, choose one of the following event types:

   - **Data has been synced to the cloud**:
     Whenever your machine syncs data of any of the specified data types, the trigger fires.
     Then select the data types for which the trigger should send requests.
   - **Conditional data ingestion**:
     Whenever your machine syncs data that meets certain criteria, the trigger fires.

     1. Choose the target component and method for your condition.
     1. Add a **condition**: specify a **key** in the synced data, an **operator**, and a **value**.
        When data from the target component and method syncs from your machine, the trigger uses the key as a path to look up a value in the synced data object.
        The trigger applies the operator to the extracted value and the value you specified in your condition.

        For example, the following trigger sends an alert when the `cpu-monitor` component's `Readings` method syncs `cpu` usage greater than `50`:

        {{<imgproc src="/build/configure/conditional-data-ingested.png" resize="x800" declaredimensions=true alt="Example conditional data ingestion trigger with a condition." style="width: 600px" class="shadow imgzoom" >}}

        To see the data your components are returning, use each component's **TEST** panel.

        For a full reference of trigger configuration attributes, see [Trigger configuration](/reference/triggers/).

1. Next, configure what should happen when an event occurs.
   You can add **Webhook**, **Email**, and **Push** notifications:

   To add a webhook:

   1. Click **Add webhook**.
   1. Add the URL of your cloud function.
   1. Configure the time between notifications.
   1. Optionally, check **Use basic authentication** and enter a username and password to include HTTP basic authentication credentials with each webhook request.
   1. Write your cloud function to process the webhook payload.
      Use your cloud function to process data or interact with external APIs, such as Twilio, PagerDuty, or Zapier.

   To add an email notification for specific email addresses:

   1. Toggle **Email specific addresses** on and add the email addresses you wish to be notified whenever this trigger fires.
   1. Set the alert frequency (minimum time between notifications).

   To add an email notification for all machine owners:

   1. Toggle **Email all machine owners** on.
   1. Set the alert frequency (minimum time between notifications).

   To add a push notification:

   1. Click **Add push notifications**.
   1. Choose the target mobile app (Viam mobile or a custom app ID).
   1. Add specific email addresses of recipients who should receive push notifications, or toggle on notifications for all machine owners.
      Recipients must be machine owners or operators.
   1. Set the alert frequency (minimum time between notifications).

   For the Viam mobile app, [test delivery and open the affected machine](/monitor/alert/#receive-alerts-on-your-phone).

   For end-to-end setup of a custom application ID (Firebase upload, device registration, machine authorization), see [Set up custom push notifications](/monitor/custom-push-notifications/).

{{% /tab %}}
{{% tab name="JSON Example" %}}

The following JSON configuration shows how to set up a trigger that fires when any data is synced to the cloud:

```json {class="line-numbers linkable-line-numbers" data-line="32-54"}
{
  "components": [
    {
      "name": "local",
      "model": "pi",
      "api": "rdk:component:board",
      "attributes": {},
      "depends_on": []
    },
    {
      "name": "my_temp_sensor",
      "model": "bme280",
      "api": "rdk:component:sensor",
      "attributes": {},
      "depends_on": [],
      "service_configs": [
        {
          "type": "data_manager",
          "attributes": {
            "capture_methods": [
              {
                "method": "Readings",
                "additional_params": {},
                "capture_frequency_hz": 0.017
              }
            ]
          }
        }
      ]
    }
  ],
  "triggers": [
    {
      "name": "trigger-1",
      "event": {
        "type": "part_data_ingested",
        "data_ingested": {
          "data_types": ["binary", "tabular", "file", "unspecified"]
        }
      },
      "notifications": [
        {
          "type": "webhook",
          "value": "https://1abcde2ab3cd4efg5abcdefgh10zyxwv.lambda-url.us-east-1.on.aws",
          "seconds_between_notifications": 60
        },
        {
          "type": "email",
          "value": "test@viam.com",
          "seconds_between_notifications": 60
        }
      ]
    }
  ]
}
```

For more information about triggers, see [Trigger Configuration](/reference/triggers/).

{{% /tab %}}
{{< /tabs >}}

## Webhook payload

When a trigger fires and sends a webhook, the HTTP request includes identifying headers (`Org-Id`, `Location-Id`, `Part-Id`, `Robot-Id`) and a JSON body with details about the event. For data triggers (`part_data_ingested`, `conditional_data_ingested`), the body includes the component name, method, timestamps, and the ingested data. For status triggers (`part_online`, `part_offline`), the request is a GET with metadata in headers only.

For the full header and body reference, see [Webhook attributes](/reference/triggers/#webhook-attributes). For example cloud functions that process the payload, see [Example cloud function](/reference/triggers/#example-cloud-function).

## Notification interval

The `seconds_between_notifications` field sets the minimum time between notifications for data triggers (`part_data_ingested` and `conditional_data_ingested`). If a trigger fires more frequently than this interval, additional notifications are suppressed until the interval has elapsed. To avoid floods of notifications, set the interval to a value appropriate for your use case (for example, 3600 to allow at most one alert per hour).

The interval is tracked per recipient, not per trigger. If two triggers send the same event type from the same machine part (or, for conditional triggers, the same component and method) to the same email address or webhook URL, they share one notification history: each trigger waits its own interval from the last notification either trigger sent, and the recipient receives one notification at a time, not one per trigger. When both triggers fire on the same events, the shorter non-zero interval sets the rate. To send a notification for every event, set `seconds_between_notifications` to `0` for all of these triggers.

This field is ignored for `part_online` and `part_offline` triggers, which fire on every state transition. It is also ignored for `conditional_logs_ingested` triggers, where the check interval is always one hour.

## Machine telemetry triggers

The **Part online**, **Part offline**, and **Conditional logs ingestion** triggers are primarily used for machine health monitoring rather than data analysis. For step-by-step setup of these trigger types, see [Alert on machine telemetry](/monitor/alert/).

For the full attribute reference for all trigger types, see [Trigger configuration](/reference/triggers/).
