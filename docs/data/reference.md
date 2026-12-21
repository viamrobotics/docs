---
linkTitle: "Data reference"
title: "Data management reference"
weight: 999
layout: "docs"
type: "docs"
description: "Data schema, query operators, configuration fields, supported resources, and storage behavior."
capabilities: ["data-storage", "data-capture"]
diataxis: reference
aliases:
  - /data/query-reference/
  - /manage/data/query/
  - /use-cases/sensor-data-query/
  - /use-cases/sensor-data-query-with-third-party-tools/
  - /how-tos/sensor-data-query-with-third-party-tools/
  - /data-ai/data/query/
  - /data/advanced-data-capture-sync/
  - /data-ai/capture-data/advanced/advanced-data-capture-sync/
  - /data-ai/capture-data/advanced/
  - /data/query/query-reference/
  - /data/capture-sync/advanced-data-capture-sync/
date: "2025-02-10"
---

## Data schema

For the full schema of the `readings` table (document format, column reference, the `data` column, and per-component data structures), see [Captured data schema](/data/schema/).

## Query reference

{{% alert title="Note" color="note" %}}
Tabular data queries (`TabularDataByMQL` and `TabularDataBySQL`) share a 100&nbsp;TB monthly processing limit across your organization. Queries that exceed the limit return an error. [Contact us](mailto:support@viam.com) to request an increase.
{{% /alert %}}

### Indexed fields and query optimization

You can improve query performance by filtering on indexed fields early in your query. Viam stores data in blob storage using the path pattern:

`/organization_id/location_id/robot_id/part_id/component_type/component_name/method_name/capture_day/*`

The more specific you can be, starting with the beginning of the path, the faster your query. These fields are indexed:

- `organization_id`
- `location_id`
- `robot_id`
- `part_id`
- `component_type`
- `component_name`
- `method_name`
- `capture_day`

Additional optimization techniques:

- Filter and reduce data early. Use `$match` (MQL) or `WHERE` (SQL) before expensive operations like grouping or sorting.
- Use `$project` early to drop unneeded fields from the processing pipeline.
- Use `$limit` or `LIMIT` while developing queries to avoid scanning your entire dataset.
- For frequent queries on recent data, use the [hot data store](/data/hot-data-store/).
- For recurring queries (dashboards), use [data pipelines](/data/pipelines/create-a-pipeline/) to pre-compute materialized views.

### Supported MQL operators

Viam supports a subset of MongoDB aggregation pipeline stages. Operators not on this list will return an error.

- `$addFields`
- `$bucket`
- `$bucketAuto`
- `$count`
- `$densify`
- `$fill`
- `$geoNear`
- `$group`
- `$limit`
- `$match`
- `$project`
- `$redact`
- `$replaceRoot`
- `$replaceWith`
- `$sample`
- `$set`
- `$setWindowFields`
- `$skip`
- `$sort`
- `$sortByCount`
- `$unset`
- `$unwind`

See the [MQL documentation](https://www.mongodb.com/docs/manual/tutorial/query-documents/) for syntax details.

### SQL limitations

Viam supports the [MongoDB Atlas SQL dialect](https://www.mongodb.com/docs/atlas/data-federation/query/sql/language-reference/#compatibility-and-limitations), with these limitations:

- A query can read from one table only. Queries that use `JOIN`, `UNION`, `EXISTS` or a subquery, and queries that read no table (such as `SELECT 1`), return the error `unsupported SQL query: only queries on a single table are supported; JOIN, UNION and subqueries are not`.
- If a database, table, or column identifier begins with a digit, a reserved character, or conflicts with a reserved SQL keyword, surround it with backticks (`` ` ``) or double quotes (`"`).
- To include a single quote in a string literal, use two single quotes (use `o''clock` to represent `o'clock`).
- The `date` data type is not supported. Use `timestamp` instead.

For the dialect's own limitations, see the [MongoDB Atlas SQL Interface Language Reference](https://www.mongodb.com/docs/atlas/data-federation/query/sql/language-reference/#compatibility-and-limitations).

### Date queries

MQL time-range queries perform better with the BSON `date` type than with `$toDate`. Use JavaScript `Date()` constructors in `mongosh`:

```mongodb
use sensorData

const startTime = new Date('2024-02-10T19:45:07.000Z')
const endTime = new Date()

db.readings.aggregate([
    { $match: {
        time_received: {
            $gte: startTime,
            $lte: endTime
        }
    }}
])
```

### Permissions

Users with owner or operator roles at the organization, location, or machine level can query data. See [Role-Based Access Control](/organization/rbac/) for details.

## Supported resources

The following components and services support data capture and cloud sync. The table shows which capture methods are available for each resource type. Not all models support all methods listed for their type.

{{< readfile "/static/include/data/capture-supported.md" >}}

`GetWorldPose` captures the component's position in world coordinates using the [frame system](/motion-planning/frame-system/). It requires a configured frame system on the machine and a frame configured for the component.

If the resource type you need is not listed, you can still capture data from it using the `DoCommand` method with a custom `docommand_input` parameter.

## Capture and sync configuration

This section describes the configuration fields for data capture and cloud sync.

### Data management service attributes

The data management service controls sync behavior, storage paths, and deletion policies. Most of these settings are configured through the Viam app UI. Edit JSON directly for settings not exposed in the UI, such as deletion thresholds, sync thread limits, and MongoDB capture.

{{< tabs >}}
{{% tab name="viam-server" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "services": [
    {
      "name": "my-data-manager",
      "api": "rdk:service:data_manager",
      "model": "rdk:builtin:builtin",
      "attributes": {
        "sync_interval_mins": 1,
        "capture_dir": "",
        "tags": [],
        "capture_disabled": false,
        "sync_disabled": true,
        "delete_every_nth_when_disk_full": 5,
        "maximum_num_sync_threads": 250
      }
    }
  ]
}
```

{{% /tab %}}
{{% tab name="viam-micro-server" %}}

```json {class="line-numbers linkable-line-numbers"}
{
  "services": [
    {
      "name": "my-data-manager",
      "api": "rdk:service:data_manager",
      "model": "rdk:builtin:builtin",
      "attributes": {
        "capture_dir": "",
        "tags": [],
        "additional_sync_paths": [],
        "sync_interval_mins": 3
      }
    }
  ]
}
```

{{% /tab %}}
{{< /tabs >}}

<!-- prettier-ignore -->
<!-- markdownlint-disable MD060 -->

| Name                              | Type             | Required? | Description                                                                                                                                                                                                                                                                                                   | `viam-micro-server` Support                                         |
| --------------------------------- | ---------------- | --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `capture_disabled`                | bool             | Optional  | Toggle data capture on or off for the entire machine {{< glossary_tooltip term_id="part" text="part" >}}. Even if capture is enabled for the whole part, data is only captured from components that have capture individually configured, unless a `capture_control_sensor` enables it. <br> Default: `false` | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| `capture_dir`                     | string           | Optional  | Path to the directory where captured data is stored. If you change this, only new data goes to the new directory; existing data stays where it was. <br> Default: `~/.viam/capture`                                                                                                                           | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| `tags`                            | array of strings | Optional  | Tags applied to all data captured by this machine part. May include alphanumeric characters, underscores, and dashes.                                                                                                                                                                                         |                                                                     |
| `sync_disabled`                   | bool             | Optional  | Toggle cloud sync on or off for the entire machine {{< glossary_tooltip term_id="part" text="part" >}}. <br> Default: `false`                                                                                                                                                                                 |                                                                     |
| `additional_sync_paths`           | string array     | Optional  | Additional directories to sync to the cloud. Data is deleted from the directory after syncing. Use absolute paths.                                                                                                                                                                                            |                                                                     |
| `sync_interval_mins`              | float            | Optional  | Minutes between sync attempts. Your hardware or network speed may impose practical limits. <br> Default: `0.1` (every 6 seconds).                                                                                                                                                                             | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| `selective_syncer_name`           | string           | Optional  | Name of the sensor that controls selective sync. Also add this sensor to the `depends_on` field. See [Conditional sync](/data/capture-sync/conditional-sync/).                                                                                                                                                |                                                                     |
| `capture_control_sensor`          | object           | Optional  | Sensor that changes capture settings and records sequences while the machine runs. Contains `name` (the sensor's resource name) and `key` (the key in its readings that holds the overrides list; required). See [Capture on demand](/data/capture-sync/capture-on-demand/).                                  |                                                                     |
| `delete_every_nth_when_disk_full` | int              | Optional  | When local storage meets the fullness criteria, the service deletes every Nth captured file. <br> Default: `5`                                                                                                                                                                                                |                                                                     |
| `maximum_num_sync_threads`        | int              | Optional  | Max CPU threads for syncing to the cloud. Higher values may improve throughput but can cause instability on constrained devices. <br> Default: [runtime.NumCPU](https://pkg.go.dev/runtime#NumCPU)/2                                                                                                          |                                                                     |
| `mongo_capture_config.uri`        | string           | Optional  | [MongoDB URI](https://www.mongodb.com/docs/v6.2/reference/connection-string/) for writing tabular data alongside disk capture.                                                                                                                                                                                |                                                                     |
| `mongo_capture_config.database`   | string           | Optional  | Database name for MongoDB capture. <br> Default: `"sensorData"`                                                                                                                                                                                                                                               |                                                                     |
| `mongo_capture_config.collection` | string           | Optional  | Collection name for MongoDB capture. <br> Default: `"readings"`                                                                                                                                                                                                                                               |                                                                     |
| `maximum_capture_file_size_bytes` | int              | Optional  | Maximum size in bytes of each capture file on disk. When a capture file reaches this size, a new file is created. <br> Default: `262144` (256 KB)                                                                                                                                                             |                                                                     |
| `file_last_modified_millis`       | int              | Optional  | How long (in ms) an arbitrary file must be unmodified before it is eligible for sync. Normal `.capture` files sync immediately. <br> Default: `10000`                                                                                                                                                         |                                                                     |
| `disk_usage_deletion_threshold`   | float            | Optional  | Disk usage ratio (0-1) at or above which captured files are deleted, provided the capture directory also meets `capture_dir_deletion_threshold`. <br> Default: `0.9`                                                                                                                                          |                                                                     |
| `capture_dir_deletion_threshold`  | float            | Optional  | Ratio (0-1) of disk usage attributable to the capture directory, at or above which deletion occurs (if `disk_usage_deletion_threshold` is also met). <br> Default: `0.5`                                                                                                                                      |                                                                     |

#### Capture control sensor readings {#capture-control-sensor-readings}

The sensor named in `capture_control_sensor` returns a map from its `Readings` method. The data management service reads the key you set in `capture_control_sensor.key` as a list of capture overrides. It reads the fixed key `sequences` as a list of sequences to record.

**Overrides list** (the key you choose):

| Name                   | Type             | Required? | Description                                                                                                                                                                                                                                                          |
| ---------------------- | ---------------- | --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `resource_name`        | string           | Required  | Name of the resource. For a resource on a remote, use its name without the remote prefix, for example `cam`, not `my-remote:cam`.                                                                                                                                    |
| `method`               | string           | Required  | Capture method, for example `GetImages`.                                                                                                                                                                                                                             |
| `capture_frequency_hz` | float            | Optional  | Overrides the configured frequency. `0` disables capture. Required to capture a resource that has no data capture configured, and to capture a method configured with `disabled: true`. If omitted, the frequency is unchanged and a disabled method stays disabled. |
| `tags`                 | array of strings | Optional  | Replaces the data management service's `tags` for this resource and method. The two lists aren't merged. If omitted, the service's `tags` apply.                                                                                                                     |

**`sequences` list:**

| Name            | Type             | Required? | Description                                                                                                                        |
| --------------- | ---------------- | --------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `sequence_tags` | array of strings | Optional  | Tags applied to the whole sequence.                                                                                                |
| `resources`     | array of objects | Required  | The `resource_name` and `method` pairs the sequence covers, in the same form as the overrides list. Entries with none are ignored. |

The service polls the sensor 10 times per second. A sequence opens the first time its entry appears in the list, and closes when the entry disappears. An entry is identified by its resources and tags, so changing either closes the open sequence and opens a new one. If `Readings` returns an error, or the `sequences` value can't be parsed, every open sequence closes. The service ignores the sensor when `capture_disabled` is `true`. See [Sequences](/data/sequences/).

#### Platform-managed service settings

The following settings appear in your machine's configuration but are not processed by `viam-server` on your machine. They are read and enforced by the Viam cloud platform:

| Name                           | Type | Description                                                                                               |
| ------------------------------ | ---- | --------------------------------------------------------------------------------------------------------- |
| `delete_data_on_part_deletion` | bool | Whether deleting this machine or machine part also deletes all its captured cloud data. Default: `false`. |

### Data capture method attributes

Data capture is configured per-resource in the `service_configs` array of a component or service. When you configure capture through the Viam app UI, these fields are set automatically. The table below is the JSON-level reference for manual configuration.

Here is where capture attributes live in a component's JSON config:

```json
{
  "name": "my-sensor",
  "api": "rdk:component:sensor",
  "model": "rdk:builtin:fake",
  "service_configs": [
    {
      "type": "data_manager",
      "attributes": {
        "capture_methods": [
          {
            "method": "Readings",
            "capture_frequency_hz": 0.2,
            "additional_params": {},
            "disabled": false
          }
        ]
      }
    }
  ]
}
```

{{< alert title="Caution" color="caution" >}}
Avoid configuring capture rates higher than your hardware can handle. This leads to performance degradation.
{{< /alert >}}

<!-- prettier-ignore -->
| Name               | Type   | Required? | Description |
| ------------------ | ------ | --------- | ----------- |
| `name` | string | **Required** | Resource name, either alone (for example, `my-sensor`) or fully qualified (for example, `rdk:component:sensor/my-sensor`). For a [composite](/build-modules/composite-models/), a fully qualified name sets which of its APIs a method that several of them capture, such as `DoCommand`, is captured under. See [Capture from a composite](/data/capture-sync/capture-and-sync-data/#capture-from-a-composite). |
| `method` | string | **Required** | Depends on the component or service type. See [Supported resources](#supported-resources). Individual tabular readings larger than 4&nbsp;MB are rejected at upload time and will not sync to the cloud. |
| `capture_frequency_hz` | float   | **Required** | Frequency in hertz. For example, `0.5` = one reading every 2 seconds. |
| `additional_params` | object | Optional | Method-specific parameters. For example, `DoCommand` requires a `docommand_input` object; `GetImages` accepts a `filter_source_names` list (the **Filter by source names** field in the data capture UI). |
| `disabled` | boolean | Optional | Whether capture is disabled for this method. |
| `tags` | array of strings | Optional | Tags applied to data captured by this specific method. Added alongside any tags set at the service level. |
| `capture_directory` | string | Optional | Override the capture directory for this specific resource. If not set, uses the service-level `capture_dir`. |
| `capture_queue_size` | int | Optional | Size of the buffer between the capture goroutine and the file writer. <br> Default: `250` |
| `capture_buffer_size` | int | Optional | Size in bytes of the buffer used when writing captured data to disk. <br> Default: `4096` |
| `cache_size_kb` | float | Optional | `viam-micro-server` only. Max storage (KB) per data collector. <br> Default: `1` |

#### Platform-managed capture settings

The following settings are processed by the Viam cloud platform, not by `viam-server`. `retention_policy` is set at the `attributes` level (sibling to `capture_methods`), while `recent_data_store` is set inside an individual `capture_methods[]` entry:

```json
{
  "type": "data_manager",
  "attributes": {
    "capture_methods": [
      {
        "method": "Readings",
        "capture_frequency_hz": 0.2,
        "recent_data_store": {
          "stored_hours": 24
        }
      }
    ],
    "retention_policy": {
      "days": 30
    }
  }
}
```

<!-- prettier-ignore -->
| Name | Type | Level | Description |
| --- | --- | --- | --- |
| `retention_policy` | object | `attributes` (sibling to `capture_methods`) | How long captured data is retained in the default data store. Options: `"days": <int>`, `"binary_limit_gb": <int>`, `"tabular_limit_gb": <int>`. Days are in UTC. |
| `recent_data_store` | object | Inside a `capture_methods[]` entry | Store a rolling window of recent data in a [hot data store](/data/hot-data-store/) for faster queries. Example: `{ "stored_hours": 24 }` |

A resource-level `retention_policy` covers one component or service. To apply one retention period to everything the part captures, set a [part-level retention policy](#part-level-retention-policy) instead.

For remote parts capture, see [Capture from multi-part machines](/data/capture-sync/remote-parts-capture/).

### Part-level retention policy

A part-level retention policy applies one retention period to all data a machine {{< glossary_tooltip term_id="part" text="part" >}} captures, across every component and service. The Viam cloud platform deletes the part's captured data (binary and tabular) from the default data store when the retention period passes. The policy covers the default data store only: a [hot data store](/data/hot-data-store/) keeps its own rolling window of recent data, set by `stored_hours`.

Set the policy in **JSON** mode on the **CONFIGURE** tab. `data_retention_policy` is a top-level field in the part's configuration, alongside `components` and `services`:

```json
{
  "components": [
    {
      "name": "my-sensor",
      "api": "rdk:component:sensor",
      "model": "rdk:builtin:fake"
    }
  ],
  "data_retention_policy": {
    "days": 30
  }
}
```

<!-- prettier-ignore -->
| Name | Type | Description |
| --- | --- | --- |
| `days` | int | Number of days to keep the part's captured data in the default data store. Days are UTC calendar days: the platform deletes data once its capture day is `days` or more days in the past. Must be a positive whole number. The platform ignores other values. |

The part-level policy supports one option: `days`. Set size-based limits (`binary_limit_gb` and `tabular_limit_gb`) per resource in a [resource-level `retention_policy`](#platform-managed-capture-settings).

When a resource also has its own `retention_policy`, the shorter of the two retention periods applies to that resource's data. For example, set a long period for the whole part and a shorter period for a high-volume resource, such as a camera.

A {{< glossary_tooltip term_id="fragment" text="fragment" >}} can include `data_retention_policy` to set the policy for every part that uses the fragment. A `data_retention_policy` set directly on a part takes precedence over one from a fragment.

## Local storage

This section describes how captured data is stored on the machine before syncing.

### Capture directories

By default, captured data is stored in `~/.viam/capture`.
The actual path depends on your platform:

<!-- prettier-ignore -->
| Platform | Default directory |
| -------- | ----------------- |
| Windows | With `viam-agent`: <FILE>C:\Windows\system32\config\systemprofile\.viam\capture</FILE>. Manual installation: <FILE>C:\Users\admin\.viam\capture</FILE>. |
| Linux | With root or sudo: <FILE>/root/.viam/capture</FILE>. |
| macOS | <FILE>/Users/\<username\>/.viam/capture</FILE>. |

{{% expand "Can't find the capture directory?" %}}

The path depends on where `viam-server` runs and the operating system.
Check your machine's startup logs for the `$HOME` value:

```sh
2025-01-15T14:27:26.073Z    INFO    rdk    server/entrypoint.go:77    Starting viam-server with following environment variables    {"HOME":"/home/johnsmith"}
```

{{% /expand%}}

You can change the capture directory with the `capture_dir` attribute in the [data management service attributes](#data-management-service-attributes).

Each capture is written as a `.capture` file of length-delimited binary protobuf messages.
The first message is metadata describing the capture, and the remaining messages hold the captured data.
Images and tabular readings use the same container format.
When a file reaches `maximum_capture_file_size_bytes`, the service starts a new one.

For ways to keep local storage under control on constrained machines, see [Manage local storage](/data/capture-sync/capture-and-sync-data/#manage-local-storage).

### Automatic deletion

After data syncs successfully, it is automatically deleted from local storage.
While a machine is offline, captured data accumulates locally.

{{< alert title="Warning" color="warning" >}}
If your machine is offline and its disk fills up, the data management service will delete captured data to free space and keep the machine running.
{{< /alert >}}

Automatic deletion triggers when _all_ of these conditions are met:

- Data capture is enabled
- Local disk usage is at or above the `disk_usage_deletion_threshold` (default: 90%)
- The capture directory accounts for at least the `capture_dir_deletion_threshold` proportion of disk usage (default: 50%)

Control deletion behavior with the `delete_every_nth_when_disk_full` attribute.

### Micro-RDK

The [micro-RDK](/reference/device-setup/setup-micro/) (for ESP32 and similar microcontrollers) supports data capture with a smaller set of resources than `viam-server`. See the **Micro-RDK** tab in the [supported resources table](#supported-resources) for the specific methods available.

On micro-RDK devices, captured data is stored in the ESP32's flash memory until it is uploaded to the cloud. If the machine restarts before all data is synced, unsynced data since the last sync point is lost.
