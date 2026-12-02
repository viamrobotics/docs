---
linkTitle: "Delete data"
title: "Delete captured data"
weight: 32
layout: "docs"
type: "docs"
description: "Delete captured tabular data, binary data, and sequences through the Viam app, the CLI, or the SDK."
capabilities: ["data-storage"]
diataxis: how-to
---

You can delete three kinds of captured data:

- **[Tabular data](#delete-tabular-data)**: sensor readings and other structured readings, such as joint positions.
- **[Binary data](#delete-binary-data)**: images, point clouds, video, and file uploads.
- **[Sequences](#delete-sequences)**: saved time windows over a machine part's images and readings. Deleting a sequence doesn't delete the data in it, and deleting data doesn't delete the sequences that cover it.

The SQL and MQL query editor is read-only: you cannot run `DELETE`, `DROP TABLE`, or any write operation through it.

[Retention policies](/data/reference/#platform-managed-capture-settings) can also auto-delete data in the cloud after a configured number of days, without anyone running a delete operation. Set them per resource or for [a whole machine part](/data/reference/#part-level-retention-policy).

## Delete tabular data

Tabular deletes take a number of days, `N`, and delete data captured more than `N` days ago, counted in whole UTC calendar days.
A delete with `N` set to `1` removes everything captured through 23:59:59 UTC yesterday, whatever time of day you run it.
For example, a delete with `N` set to `30`, run at any time on March 31 (UTC), removes everything captured through March 1 at 23:59:59 UTC.
`N` set to `0` deletes **all** tabular data that matches the request.

You can't delete tabular data within a start and end time, or delete individual readings.
Apart from `N` set to `0`, which deletes everything, the newest data a delete can reach was captured at the end of yesterday (UTC).
The [Viam MCP server](/reference/mcp/) can't delete tabular data.

{{< tabs >}}
{{% tab name="Viam app" %}}

The Viam app can't delete tabular data. The **Sensors** tab on the **DATA** page has no delete button.
Use the CLI or an SDK.

{{% /tab %}}
{{% tab name="CLI" %}}

Delete tabular data older than a number of days:

```sh {class="command-line" data-prompt="$"}
viam data delete tabular --org-id=<org-id> --delete-older-than-days=30
```

The command prints the number of datapoints it deleted.

**Supported filters:** age only (`--delete-older-than-days`).
The CLI has no component, machine, part, or location filter for tabular data.

{{< alert title="Caution" color="caution" >}}
The CLI tabular delete deletes matching data from **every** machine in the organization.
`--delete-older-than-days=0` deletes **all** tabular data in the organization.
To delete data from only some components or machines, use an SDK with a filter.
{{< /alert >}}

{{% /tab %}}
{{% tab name="Python" %}}

These examples use a `data_client` from a connected `ViamClient`. See [Query data from code](/data/query-data-from-code/) for how to create one.

Delete tabular data older than a number of days, from every machine in the organization:

```python
deleted = await data_client.delete_tabular_data(
    organization_id="<org-id>",
    delete_older_than_days=30,
)
```

Delete tabular data older than a number of days, only from one component:

```python
from viam.proto.app.data import DeleteTabularFilter

deleted = await data_client.delete_tabular_data(
    organization_id="<org-id>",
    delete_older_than_days=30,
    filter=DeleteTabularFilter(
        part_id="<part-id>",
        component_name="sensor-1",
    ),
)
```

**Supported filters:** age (`delete_older_than_days`), plus an optional `DeleteTabularFilter` with `location_ids`, `robot_id` (the machine ID), `part_id`, `component_type`, `component_name`, `method`, and `tags_filter`.

{{% /tab %}}
{{% tab name="Go" %}}

These examples use a `dataClient` from a connected `ViamClient`. See [Query data from code](/data/query-data-from-code/) for how to create one.

Delete tabular data older than a number of days, from every machine in the organization:

```go
deleted, err := dataClient.DeleteTabularData(ctx, "<org-id>", 30, nil)
```

Delete tabular data older than a number of days, only from one component:

```go
import pb "go.viam.com/api/app/data/v1"

deleted, err := dataClient.DeleteTabularData(ctx, "<org-id>", 30, &pb.DeleteTabularFilter{
    PartId:        "<part-id>",
    ComponentName: "sensor-1",
})
```

**Supported filters:** age (`deleteOlderThanDays`), plus an optional `DeleteTabularFilter` with `LocationIds`, `RobotId` (the machine ID), `PartId`, `ComponentType`, `ComponentName`, `Method`, and `TagsFilter`.

{{% /tab %}}
{{% tab name="TypeScript" %}}

These examples use a `dataClient` from a connected `ViamClient`.

Delete tabular data older than a number of days, from every machine in the organization:

```ts
const deleted = await dataClient.deleteTabularData("<org-id>", 30);
```

Delete tabular data older than a number of days, only from one component:

```ts
const deleted = await dataClient.deleteTabularData("<org-id>", 30, {
  partId: "<part-id>",
  componentName: "sensor-1",
});
```

**Supported filters:** age (`deleteOlderThanDays`), plus an optional `DeleteTabularFilter` with `locationIds`, `robotId` (the machine ID), `partId`, `componentType`, `componentName`, `method`, and `tagsFilter`.

{{% /tab %}}
{{< /tabs >}}

### Check that tabular data is gone

The Viam app doesn't show tabular deletes right away:

- The **QUERY** page, and SQL and MQL queries from the CLI or an SDK, can keep returning deleted readings for several minutes after the delete completes.
- The **Sensors** tab on the **DATA** page shows each sensor's latest reading, and can keep showing a deleted reading long after the delete.

To check whether a tabular delete worked, export the data with the CLI.
Exports reflect a delete immediately:

```sh {class="command-line" data-prompt="$"}
viam data export tabular --destination=. \
  --part-id=<part-id> --resource-name=<component-name> \
  --resource-subtype=<api> --method=<method>
```

If the export is empty, the data is deleted.
The SDKs' `export_tabular_data` (Python), `ExportTabularData` (Go), and `exportTabularData` (TypeScript) methods return the same result.

If the organization has a [hot data store](/data/hot-data-store/), tabular deletes also remove matching data from that store.

## Delete binary data

You can delete binary data one item at a time by ID, or delete everything that matches a filter, such as a component and a time range.
Binary deletes show up right away on the **DATA** page and in binary data queries.
The [Viam MCP server](/reference/mcp/) can't delete binary data.

{{< tabs >}}
{{% tab name="Viam app" %}}

On the **DATA** page:

- To delete specific items, select one or more and click the **Delete** button (for example, **Delete 3 images**).
- To delete everything that matches a filter, such as a component and a time range, set the filters and click **Delete all**.

**Supported filters:** any filter on the **DATA** page, or individual items you select.
Point clouds, video, and file uploads can be deleted the same way.

{{% /tab %}}
{{% tab name="CLI" %}}

Delete binary data within a time range:

```sh {class="command-line" data-prompt="$"}
viam data delete binary \
  --org-ids=<org-id> \
  --start=2026-01-01T00:00:00Z \
  --end=2026-02-01T00:00:00Z
```

**Supported filters:** `--org-ids`, `--start`, and `--end` are required. Optional filters are `--location-ids`, `--machine-id`, `--machine-name`, `--part-id`, `--part-name`, `--component-type`, `--component-name`, `--method`, `--mime-types`, and `--bbox-labels`.
For example, add `--component-name=camera-1` to delete only that camera's images.
See the [`viam data delete binary` CLI reference](/cli/manage-data/#delete-data).

`--start` and `--end` take exact RFC3339 timestamps, not relative times such as "the last 5 hours".
To delete the last 5 hours of data on macOS, compute the timestamps with `date`:

```sh {class="command-line" data-prompt="$"}
viam data delete binary --org-ids=<org-id> \
  --start=$(date -u -v-5H +%Y-%m-%dT%H:%M:%SZ) \
  --end=$(date -u +%Y-%m-%dT%H:%M:%SZ)
```

On Linux, use `date -u -d '5 hours ago' +%Y-%m-%dT%H:%M:%SZ` for the start time.

The CLI can't delete binary data by ID.
To delete specific items, use the Viam app or an SDK.

{{% /tab %}}
{{% tab name="Python" %}}

These examples use a `data_client` from a connected `ViamClient`. See [Query data from code](/data/query-data-from-code/) for how to create one.

Delete binary data matching a filter:

```python
from datetime import datetime, timezone
from viam.utils import create_filter

my_filter = create_filter(
    component_name="camera-1",
    organization_ids=["<org-id>"],
    start_time=datetime(2026, 1, 1, tzinfo=timezone.utc),
    end_time=datetime(2026, 2, 1, tzinfo=timezone.utc),
)

deleted = await data_client.delete_binary_data_by_filter(my_filter)
```

{{< alert title="Caution" color="caution" >}}
Without `start_time` and `end_time`, the filter matches every binary file that component has captured.
An empty filter deletes all binary data you have access to.
{{< /alert >}}

**Supported filters:** `create_filter` accepts `component_name`, `component_type`, `method`, `robot_name`, `robot_id`, `part_name`, `part_id`, `location_ids`, `organization_ids`, `mime_type`, `start_time`, `end_time`, `tags`, `bbox_labels`, and `dataset_id`.

Delete specific binary items by ID:

```python
deleted = await data_client.delete_binary_data_by_ids(
    ["binary-data-id-1", "binary-data-id-2"],
)
```

{{% /tab %}}
{{% tab name="Go" %}}

These examples use a `dataClient` from a connected `ViamClient`. See [Query data from code](/data/query-data-from-code/) for how to create one.

Delete binary data matching a filter:

```go
filter := &app.Filter{
    ComponentName:   "camera-1",
    OrganizationIDs: []string{"<org-id>"},
    Interval: app.CaptureInterval{
        Start: time.Date(2026, 1, 1, 0, 0, 0, 0, time.UTC),
        End:   time.Date(2026, 2, 1, 0, 0, 0, 0, time.UTC),
    },
}

deleted, err := dataClient.DeleteBinaryDataByFilter(ctx, filter)
```

{{< alert title="Caution" color="caution" >}}
Without an `Interval`, the filter matches every binary file that component has captured.
{{< /alert >}}

**Supported filters:** `app.Filter` accepts `ComponentName`, `ComponentType`, `Method`, `RobotName`, `RobotID`, `PartName`, `PartID`, `LocationIDs`, `OrganizationIDs`, `MimeType`, `Interval`, `TagsFilter`, `BboxLabels`, and `DatasetID`.

Delete specific binary items by ID:

```go
deleted, err := dataClient.DeleteBinaryDataByIDs(
    ctx,
    []string{"binary-data-id-1", "binary-data-id-2"},
)
```

{{% /tab %}}
{{% tab name="TypeScript" %}}

These examples use a `dataClient` from a connected `ViamClient`.

Delete binary data matching a filter:

```ts
import { Timestamp } from "@bufbuild/protobuf";
import { dataApi } from "@viamrobotics/sdk";

const deleted = await dataClient.deleteBinaryDataByFilter(
  new dataApi.Filter({
    componentName: "camera-1",
    organizationIds: ["<org-id>"],
    interval: {
      start: Timestamp.fromDate(new Date("2026-01-01T00:00:00Z")),
      end: Timestamp.fromDate(new Date("2026-02-01T00:00:00Z")),
    },
  }),
);
```

{{< alert title="Caution" color="caution" >}}
Set the time range in `interval`, as shown.
`startTime` and `endTime` are not `Filter` fields, so a filter that uses them has no time range and matches every binary file that component has captured.
{{< /alert >}}

**Supported filters:** `dataApi.Filter` accepts `componentName`, `componentType`, `method`, `robotName`, `robotId`, `partName`, `partId`, `locationIds`, `organizationIds`, `mimeType`, `interval`, `tagsFilter`, `bboxLabels`, and `datasetId`.

Delete specific binary items by ID:

```ts
const deleted = await dataClient.deleteBinaryDataByIds([
  "binary-data-id-1",
  "binary-data-id-2",
]);
```

{{% /tab %}}
{{< /tabs >}}

## Delete sequences

A [sequence](/data/sequences/) is a saved filter over captured data: a machine part, a list of resources, and a time window.
It doesn't hold copies of the images and readings, or their IDs.
Each time you view or export a sequence, Viam returns the data that currently matches.
Deleting a sequence and deleting the data in it are separate operations:

- **Deleting a sequence keeps its data.** The images and readings captured during its time window stay in Viam, and so does every other sequence that covers the same data. Removing a sequence from a dataset, or deleting the dataset, also keeps the sequence and its data.
- **Deleting data inside a sequence's window doesn't change the sequence.** The sequence keeps its time window, resources, and dataset memberships. The deleted items no longer appear when you view or export it. There's no placeholder and no error.
- **Deleting one kind of data leaves the other.** If a sequence has images and readings, deleting an image leaves the reading captured at the same moment, and deleting readings leaves the images. A dataset exported for training then has images without readings, or readings without images, for that time.
- **A sequence with no data left still exists.** Deleting all the data in a sequence's window, or letting a retention policy remove it, leaves an empty sequence in the **SEQUENCES** list and in its datasets.

To remove a sequence and its data, delete the data first, then the sequence.
To delete a sequence's images, run a [binary delete](#delete-binary-data) filtered to the sequence's part, its camera resources, and its start and end time.
You can't delete only the readings in a sequence's window: [tabular deletes](#delete-tabular-data) can only remove data older than a number of days, so they delete that resource's readings from every sequence older than that.

To delete a sequence:

{{< tabs >}}
{{% tab name="Viam app" %}}

1. Go to the [**DATA** tab](https://app.viam.com/data/all) and click **SEQUENCES**.
1. Click the **Sequence actions** menu on the sequence's row, and select **Delete**.

{{% /tab %}}
{{% tab name="CLI" %}}

Delete one or more sequences by ID:

```sh {class="command-line" data-prompt="$"}
viam data sequence delete --sequence-ids=<id1>,<id2>
```

The command tries every ID, and reports the ones that failed together at the end.
The sequence commands need CLI v1.16.0 or later; to upgrade, run [`viam update`](/cli/reference/#update).

The CLI can't list sequences. To find a sequence's ID, use the Viam app or an SDK.

{{% /tab %}}
{{% tab name="Python" %}}

```python
await data_client.delete_sequence("<sequence-id>")
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
err := dataClient.DeleteSequence(ctx, "<sequence-id>")
```

{{% /tab %}}
{{% tab name="TypeScript" %}}

```ts
await dataClient.deleteSequence("<sequence-id>");
```

{{% /tab %}}
{{% tab name="MCP server" %}}

The [Viam MCP server](/reference/mcp/)'s `delete_sequences` tool deletes one or more sequences by ID and keeps their data.

{{% /tab %}}
{{< /tabs >}}

## Related pages

- [Sequences](/data/sequences/) for how to create, view, and edit sequences
- [Manage data with the CLI](/cli/manage-data/) for the full CLI reference, including all `viam data delete` filters
- [Data client API](/reference/apis/data-client/) for SDK methods
- [MCP server](/reference/mcp/) for the dataset and sequence tools
- [Hot data store](/data/hot-data-store/) for how to configure the hot store
- [Data management reference](/data/reference/#platform-managed-capture-settings) for resource-level and [part-level](/data/reference/#part-level-retention-policy) retention policy configuration
