---
linkTitle: "Overview"
title: "Data dashboards"
weight: 10
layout: "docs"
type: "docs"
description: "Understand dashboard widget types, the windowing and aggregation query model, what makes queries slow, and how dashboards differ from teleop workspaces."
capabilities: ["dashboards"]
diataxis: explanation
---

Dashboards and teleop workspaces both use widgets to display data from your machines. This page explains what each widget type does, how the query model behind them works, and where dashboards and teleop workspaces differ.

For step-by-step instructions, see [Create dashboards](/monitor/dashboards/create-dashboards/). For custom MQL queries, see [Custom queries](/monitor/dashboards/custom-queries/). If your widgets load slowly, see [Query performance and cost](#query-performance-and-cost).

## Widget types

Widgets are the building blocks of dashboards and teleop workspaces. Each widget type displays data in a different way.

### GPS

Displays machine locations on a map using position data from a movement sensor.

In **dashboards**, GPS widgets show the positions captured during the dashboard's timeframe, and update at the refresh rate you set.

Use GPS widgets to track machine locations across a fleet, or to monitor a single machine's position over time.

### Stat

Displays a single value from a sensor, such as the current temperature or battery level.

In **dashboards**, stat widgets support the full query model: you can apply windowing and aggregation to show computed values like the average temperature across all machines over the last hour. In **teleop workspaces**, stat widgets show only the most recent reading from the selected sensor.

### Time series

Displays a graph of sensor data over time. You can add multiple lines to the same graph to compare readings from different sensors or fields.

Time series widgets support the full query model (windowing and aggregation) in both dashboards and teleop workspaces. You can graph raw data points or aggregate them into time windows to smooth out noise and reveal trends.

### Table

Displays sensor data in rows and columns. Each row represents a reading and each column represents a field.

You define the columns with a custom query: an MQL aggregation pipeline that transforms the captured data into the fields you want to show.

### Actuation

Displays controls for actuating components: motors, servos, bases, arms, grippers, and other components that accept commands.

Available in **teleop workspaces only**. Dashboards are read-only and do not include actuation widgets.

### Camera

Displays a live camera feed.

Available in **teleop workspaces only**. Dashboards do not include camera streams.

## The query model

Time series and stat widgets do not just display raw sensor readings. They can transform data through two layers of processing: **windowing** and **aggregation**. Understanding these two layers is the key to building useful dashboards. Table widgets skip both layers and use a [custom query](#when-you-need-custom-queries) instead.

### Windowing: group readings into time buckets

Windowing divides your data into time buckets of a specified duration and computes a summary value for each bucket. For example, with a 1-hour window and the Average method, you get one averaged data point per hour instead of hundreds of raw readings.

Available window methods:

| Method       | What it computes                                      | Example use                                                        |
| ------------ | ----------------------------------------------------- | ------------------------------------------------------------------ |
| None         | No windowing. Returns raw data points sorted by time. | Viewing individual sensor readings.                                |
| Count        | Number of readings in each time bucket.               | Checking whether a sensor is reporting at the expected frequency.  |
| Average      | Mean value in each bucket.                            | Smoothing noisy temperature data into hourly averages.             |
| Min          | Lowest value in each bucket.                          | Finding the coldest temperature each hour.                         |
| Max          | Highest value in each bucket.                         | Tracking peak CPU usage per hour.                                  |
| Sum          | Total of all values in each bucket.                   | Counting total events per time window.                             |
| Custom query | An MQL aggregation pipeline you define.               | See [When you need custom queries](#when-you-need-custom-queries). |

### Aggregation: combine across machines

After windowing groups data into time buckets, aggregation combines data from multiple machines into a single result. This is how you answer questions like "what is the average temperature across all machines in the warehouse?"

Available aggregation methods: Average, Count, Min, Max, and Sum. These work the same way as the corresponding window methods but operate across machines instead of across time.

Aggregation combines values that have the same timestamp. Windowing gives every machine the same bucket timestamps, so use a window method other than None when you aggregate across machines.

For time series widgets, aggregation is optional: choose **None** to draw a separate line for each machine.

### How the two layers work together

Consider a fleet of 10 machines, each reporting temperature every 10 seconds:

1. **Raw data**: 6 readings per minute per machine, so 60 readings per minute across the fleet.
2. **After windowing** (Average, 1-hour window): 1 data point per hour per machine, so 10 data points per hour.
3. **After aggregation** (Average): 1 data point per hour for the entire fleet.

The same two-layer model applies to stat widgets, which show only the most recent value from the result.

### When you need custom queries

The built-in window and aggregation methods cover common cases. Table widgets always use a custom query. In time series and stat widgets, choose **Custom query** as the window method when you need to:

- Compute derived values like rate of change, standard deviation, or percentiles
- Filter or reshape data beyond what the built-in methods support
- Join data from multiple fields into a single visualization
- Apply conditional logic to your aggregation

Custom queries use MongoDB's MQL aggregation pipeline syntax. For details on writing custom queries, see [Custom queries](/monitor/dashboards/custom-queries/).

## Query performance and cost

Each dashboard widget runs its own query against your captured data in the cloud, and runs it again every time the widget refreshes. A time series widget runs one query for each line.

How long a query takes depends mostly on how much stored data it has to read. By default, queries read from standard storage, which holds your full data history but is slower than the [hot data store](/data/hot-data-store/).

### Make a dashboard faster

Start with the changes at the top of this list, which reduce how much data a query reads or how often it runs:

- **Switch to the hot data store for recent data.** In the filter bar, open the **Source** dropdown and select **Hot data store**. Widgets then show only data from capture methods that [sync to the hot data store](/data/hot-data-store/#configure), and only for the number of hours you configured.
- **Shorten the timeframe to fewer days.** Standard storage groups data by UTC day, and a query reads every day that its timeframe touches. Going from a week to a day reads much less data. Going from an hour to 10 minutes usually reads the same amount, because both read the whole day.
- **Raise the refresh rate value.** The value is the number of seconds between queries. New GPS widgets query every second, and new stat, time series, and table widgets query every 60 seconds. Unless you need live positions, set GPS widgets to 30 seconds or more.
- **Remove widgets and time series lines you don't need.** Each one adds a query to every refresh.

A window method such as Average, or a longer window duration, doesn't reduce how much data a query reads. It does reduce how many points the query returns and the graph draws, which helps when a graph with the window method **None** is slow or fails with a `result set is too large` error.

Widgets refresh only while the dashboard is visible in a browser tab, and each open copy of the dashboard runs its own queries. To stop a time series widget from refreshing, click its pause icon.

If a dashboard is still slow because it summarizes a long history, use a [data pipeline](/data/pipelines/overview/) to compute the summaries on a schedule. Dashboard widgets can't read pipeline results, so display them in [your own app](/data/pipelines/query-results/) instead.

### Query limits

| Limit                          | Applies to                                                                                                        | What happens when you reach it                                                                  |
| ------------------------------ | ----------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| 1 minute per query             | All widgets                                                                                                       | The query fails.                                                                                |
| 16&nbsp;MB of results          | All widgets                                                                                                       | The query fails with a `result set is too large` error.                                         |
| 10,000 rows of results         | Stat and table widgets                                                                                            | The widget uses the first 10,000 rows.                                                          |
| 100&nbsp;TB of data each month | Standard storage, shared with all of your organization's [tabular data queries](/data/reference/#query-reference) | Queries to standard storage fail. [Contact us](mailto:support@viam.com) to request an increase. |

Too many queries at once can also fail with a `service temporarily busy` error. Refresh less often or show fewer widgets.

### Billing

Dashboard queries count toward your organization's data usage, including the queries from automatic refreshes:

- **Standard storage**: queries show on your bill as **Tabular data query compute**, billed by the gigabytes of data they process.
- **Hot data store**: queries show as **Recent data compute**. Storing the recent data is billed separately, as storage.

To see your usage, check the [monthly usage breakdown](/organization/billing/). For prices, see [Viam pricing](https://www.viam.com/pricing).

## Dashboards and teleop workspaces

Dashboards and teleop workspaces serve different purposes and have different capabilities.

|                      | Dashboard                                                                       | Teleop workspace                                         |
| -------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------------- |
| Purpose              | Monitor data trends across machines                                             | Control and monitor a specific machine                   |
| Scope                | Organization-level, with filters for location, machine, fragment, and timeframe | Requires selecting a specific machine                    |
| Widget types         | GPS, stat, time series, table                                                   | GPS, stat, time series, table, plus actuation and camera |
| Control              | Read-only                                                                       | Can send commands to components                          |
| Stat widget          | Supports windowing and aggregation                                              | Most recent reading only                                 |
| Time range           | One timeframe for all widgets                                                   | Set in each GPS, time series, and table widget           |
| Captured data source | Standard storage or hot data store                                              | Standard storage only                                    |
| Time series Sum      | Supported                                                                       | Not available                                            |

Use **dashboards** when you want to watch data from multiple machines or analyze trends over time. Use **teleop workspaces** when you need to interact with a specific machine or view its live camera feeds.

To create a dashboard, see [Create dashboards](/monitor/dashboards/create-dashboards/). To create a teleop workspace, see [Teleop workspaces](/monitor/teleop-workspaces/).
