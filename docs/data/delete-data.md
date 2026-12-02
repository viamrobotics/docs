---
linkTitle: "Delete data"
title: "Delete captured data"
weight: 32
layout: "docs"
type: "docs"
description: "Delete captured tabular and binary data through the Viam app, the CLI, or the SDK."
capabilities: ["data-storage"]
diataxis: how-to
---

You can delete captured data through the Viam app, the CLI, or the SDK.
The SQL and MQL query editor is read-only: you cannot run `DELETE`, `DROP TABLE`, or any write operation through it.

[Retention policies](/data/reference/#platform-managed-capture-settings) can also auto-delete data in the cloud after a configured number of days, without anyone running a delete operation. Set them per resource or for [a whole machine part](/data/reference/#part-level-retention-policy).

## How tabular deletes select data

Tabular deletes take a number of days, `N`, and delete data captured more than `N` days ago, counted in whole UTC calendar days.
A delete with `N` set to `1` removes everything captured through 23:59:59 UTC yesterday, whatever time of day you run it.
For example, a delete with `N` set to `30`, run at any time on March 31 (UTC), removes everything captured through March 1 at 23:59:59 UTC.

`N` set to `0` deletes **all** tabular data that matches the request.

You can't delete tabular data within a start and end time, only data older than `N` days.
To delete only some components or machines, use the SDK, which accepts a filter.
The CLI always deletes across the whole organization.

## Delete captured data

{{< tabs >}}
{{% tab name="Viam app" %}}

- **Images and binary data**: on the **DATA** page, select one or more items and click the **Delete** button (for example, **Delete 3 images**), or use **Delete all** with the current filters applied. Point clouds, video, and file uploads can be deleted the same way.
- **Tabular data (sensor readings)**: the Sensors tab does not have a delete button. Use the CLI or the SDK instead.

{{% /tab %}}
{{% tab name="CLI" %}}

Delete tabular data older than a number of days:

```sh {class="command-line" data-prompt="$"}
viam data delete tabular --org-id=<org-id> --delete-older-than-days=30
```

The command prints the number of datapoints it deleted.

{{< alert title="Caution" color="caution" >}}
The CLI tabular delete has no component, machine, or location filter: it deletes matching data from **every** machine in the organization.
`--delete-older-than-days=0` deletes **all** tabular data in the organization.
To delete data from only some components or machines, use the SDK with a filter.
{{< /alert >}}

Delete binary data within a time range:

```sh {class="command-line" data-prompt="$"}
viam data delete binary \
  --org-ids=<org-id> \
  --start=2026-01-01T00:00:00Z \
  --end=2026-02-01T00:00:00Z
```

The binary delete command requires `--org-ids`, `--start`, and `--end`. Narrow further with optional filters for location, machine, part, component, MIME type, and bounding-box label. For example, add `--component-name=camera-1` to delete only that camera's images. For the full list, see the [`viam data delete binary` CLI reference](/cli/manage-data/#delete-data).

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

`DeleteTabularFilter` accepts `location_ids`, `robot_id` (the machine ID), `part_id`, `component_type`, `component_name`, `method`, and `tags_filter`.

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

Delete specific binary items by ID:

```python
deleted = await data_client.delete_binary_data_by_ids(
    ["binary-data-id-1", "binary-data-id-2"],
)
```

See the [data client API](/reference/apis/data-client/) for the full set of methods and signatures.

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

`DeleteTabularFilter` accepts `LocationIds`, `RobotId` (the machine ID), `PartId`, `ComponentType`, `ComponentName`, `Method`, and `TagsFilter`.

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

Delete specific binary items by ID:

```go
deleted, err := dataClient.DeleteBinaryDataByIDs(
    ctx,
    []string{"binary-data-id-1", "binary-data-id-2"},
)
```

See the [data client API](/reference/apis/data-client/) for the full set of methods and signatures.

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

Delete specific binary items by ID:

```ts
const deleted = await dataClient.deleteBinaryDataByIds([
  "binary-data-id-1",
  "binary-data-id-2",
]);
```

See the [data client API](/reference/apis/data-client/) for the full set of methods and signatures.

{{% /tab %}}
{{< /tabs >}}

## Check that the data is gone

Binary deletes show up right away on the **DATA** page and in binary data queries.

Deleted tabular data can keep appearing in SQL and MQL query results for some time after the delete completes.
To check whether a tabular delete worked, export the data instead of querying it:

```sh {class="command-line" data-prompt="$"}
viam data export tabular --destination=. \
  --part-id=<part-id> --resource-name=<component-name> \
  --resource-subtype=<api> --method=<method>
```

If the export is empty, the data is deleted.

If the organization has a [hot data store](/data/hot-data-store/), tabular deletes also remove matching data from that store.

## Related pages

- [Manage data with the CLI](/cli/manage-data/) for the full CLI reference, including all `viam data delete` filters
- [Data client API](/reference/apis/data-client/) for SDK methods
- [Hot data store](/data/hot-data-store/) for how to configure the hot store
- [Data management reference](/data/reference/#platform-managed-capture-settings) for resource-level and [part-level](/data/reference/#part-level-retention-policy) retention policy configuration
