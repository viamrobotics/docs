---
title: "Access platform APIs from within a module"
linkTitle: "Use platform APIs"
weight: 35
layout: "docs"
type: "docs"
description: "Write your validate function and constructor to handle dependencies in your custom modular resource."
capabilities: ["module-development"]
diataxis: how-to
aliases:
  - /operate/modules/advanced/platform-apis/
date: "2025-11-05"
---

To use the platform or machine APIs, you must authenticate using API keys.

- [Use platform APIs from a module](#use-platform-apis-from-a-module)
- [Use the machine management API from a module](#use-the-machine-management-api-from-a-module)

## Use platform APIs from a module

The following steps show you how to use the following APIs from a module:

- [Fleet management (`app_client`)](/reference/apis/fleet/)
- [Data client (`data_client`)](/reference/apis/data-client/)
- [ML training (`ml_training_client`)](/reference/apis/ml-training-client/)
- [Billing (`billing_client`)](/reference/apis/billing-client/)

{{< tabs >}}
{{% tab name="Python" %}}

1. Add the following imports:

   ```python {class="line-numbers linkable-line-numbers"}
   import os
   from viam.app.viam_client import ViamClient
   from viam.app.app_client import AppClient
   from viam.app.data_client import DataClient
   from viam.app.ml_training_client import MLTrainingClient
   from viam.app.billing_client import BillingClient
   ```

1. Add the `viam_client` and other clients to the resource class:

   ```python {class="line-numbers linkable-line-numbers"}
   class TestSensor(Sensor, EasyResource):
       viam_client: Optional[ViamClient] = None
       app_client: Optional[AppClient] = None
       data_client: Optional[DataClient] = None
       ml_training_client: Optional[MLTrainingClient] = None
       billing_client: Optional[BillingClient] = None

       # ...
   ```

1. Initialize the clients and use them:

   ```python {class="line-numbers linkable-line-numbers"}
   async def some_module_function(self):
      # Ensure there is only one viam_client connection
      if not self.viam_client:
          self.viam_client = await ViamClient.create_from_env_vars()

      self.app_client = self.viam_client.app_client
      self.data_client = self.viam_client.data_client
      self.ml_training_client = self.viam_client.ml_training_client
      self.billing_client = self.viam_client.billing_client
      # Use the clients in your module
      locations = await self.app_client.list_locations(os.environ.get("VIAM_PRIMARY_ORG_ID"))
   ```

{{% /tab %}}
{{% tab name="Go" %}}

1. Add the following imports:

   ```go {class="line-numbers linkable-line-numbers"}
   "os"
   "go.viam.com/rdk/app"
   ```

1. Add the `viam_client` and other clients to the resource class:

   ```go {class="line-numbers linkable-line-numbers"}
   type testPlatformApisGoModuleTestDataClient struct {
     resource.AlwaysRebuild

     name resource.Name

     logger logging.Logger
     cfg    Config

     cancelCtx  context.Context
     cancelFunc func()

     viamClient *app.ViamClient
     appClient *app.AppClient
     dataClient *app.DataClient
     mlTrainingClient *app.MLTrainingClient
     billingClient *app.BillingClient
   }
   ```

1. Initialize the clients and use them:

   ```go {class="line-numbers linkable-line-numbers"}
   func (s *exampleModuleResource) SomeModuleFunction(ctx context.Context, extra map[string]interface{}) (map[string]interface{}, error) {
      if s.viamClient == nil {
        var err error
        s.viamClient, err = app.CreateViamClientFromEnvVars(ctx, &app.Options{}, s.logger)
        if err != nil {
          return nil, err
        }
        s.appClient = s.viamClient.AppClient()
        s.dataClient = s.viamClient.DataClient()
        s.mlTrainingClient = s.viamClient.MLTrainingClient()
        s.billingClient = s.viamClient.BillingClient()
      }
      locations, err := s.appClient.ListLocations(ctx, os.Getenv("VIAM_PRIMARY_ORG_ID"))
      if err != nil {
        return nil, err
      }

      // Use locations...
      return map[string]interface{}{"location_count": len(locations)}, nil

   }
   ```

{{% /tab %}}
{{< /tabs >}}

### Query a resource's captured data from a module

If your module needs recent readings that Viam captured for a resource on the same machine, use the data consumer helper in the Python, Go, or C++ SDK.
Each one runs a `TabularDataByMQL` query in the organization in `VIAM_PRIMARY_ORG_ID`.
The query returns the tabular data rows whose `part_id` is the module's machine part (`VIAM_MACHINE_PART_ID`), whose `component_name` is the resource name you pass, and whose `time_received` falls within the time range you set.
You can append MQL stages after that opening `$match` stage, for example `$sort` or `$limit`.

The TypeScript and Flutter SDKs have no data consumer helper.
Use the data client as shown in [Use platform APIs from a module](#use-platform-apis-from-a-module) instead.

{{< tabs >}}
{{% tab name="Python" %}}

Inherit from `ResourceDataConsumer` and call `query_tabular_data`:

```python {class="line-numbers linkable-line-numbers"}
import datetime
from typing import Any, Dict, Mapping, Optional

from viam.components.sensor import Sensor
from viam.module.resource_data_consumer import ResourceDataConsumer
from viam.resource.easy_resource import EasyResource


class MySensor(Sensor, EasyResource, ResourceDataConsumer):
    # ...

    async def get_readings(
        self, *, extra: Optional[Mapping[str, Any]] = None, timeout: Optional[float] = None, **kwargs
    ) -> Mapping[str, Any]:
        rows = await self.query_tabular_data(
            "my-temp-sensor",
            datetime.timedelta(hours=1),
            additional_stages=[{"$limit": 100}],
        )
        return {"readings_last_hour": len(rows)}
```

- `resource_name`: the resource whose data to read.
- `time_back`: how far back to read, as a `datetime.timedelta`. It is required.
- `additional_stages`: optional MQL stages to append to the query.

`query_tabular_data` creates a `ViamClient` from the module's environment variables each time you call it, and returns a list of dictionaries, one per row.

{{% /tab %}}
{{% tab name="Go" %}}

Embed `module.ResourceDataConsumer` in your resource struct and call `QueryTabularDataForResource`.
You don't create a data client yourself: `QueryTabularDataForResource` creates one from the module's environment variables.

```go {class="line-numbers linkable-line-numbers"}
import (
  "context"
  "time"

  "go.viam.com/rdk/logging"
  "go.viam.com/rdk/module"
  "go.viam.com/rdk/resource"
)

type mySensor struct {
  resource.AlwaysRebuild
  module.ResourceDataConsumer

  name   resource.Name
  logger logging.Logger
}

func (s *mySensor) Readings(ctx context.Context, extra map[string]interface{}) (map[string]interface{}, error) {
  rows, err := s.QueryTabularDataForResource(ctx, "my-temp-sensor", &module.QueryTabularDataOptions{
    TimeBack: time.Hour,
  })
  if err != nil {
    return nil, err
  }
  return map[string]interface{}{"readings_last_hour": len(rows)}, nil
}
```

Each row is a `map[string]any`.
To change the query, pass a `*module.QueryTabularDataOptions`:

- `TimeBack`: how far back to read, as a `time.Duration`. The default is 24 hours.
- `AdditionalStages`: MQL stages to append to the query.
- The fields of [`app.TabularDataByMQLOptions`](https://pkg.go.dev/go.viam.com/rdk/app#TabularDataByMQLOptions), for example `TabularDataSourceType: app.TabularDataSourceTypeHotStorage` to read from the [hot data store](/data/hot-data-store/).

{{% /tab %}}
{{% tab name="C++" %}}

Create a `DataClient` from a `ViamClient`, construct a `DataConsumer` from it, and call `query_tabular_data`:

```cpp {class="line-numbers linkable-line-numbers"}
#include <chrono>
#include <vector>

#include <viam/sdk/app/data_client.hpp>
#include <viam/sdk/app/viam_client.hpp>
#include <viam/sdk/module/data_consumer.hpp>

using namespace viam::sdk;

// Uses VIAM_API_KEY and VIAM_API_KEY_ID from the module's environment.
ViamClient viam_client = ViamClient::from_env();
DataClient data_client = DataClient::from_viam_client(viam_client);
DataConsumer consumer(data_client);

std::vector<DataClient::BSONBytes> rows =
    consumer.query_tabular_data("my-temp-sensor", {std::chrono::hours{1}, {}});
```

- `resource`: the resource whose data to read.
- `query_options.time_back`: how far back to read, as a `std::chrono` duration. Set it: there is no default.
- `query_options.additional_stages`: MQL stages to append to the query, as BSON bytes.

`query_tabular_data` returns one BSON document per row, as bytes.
Decode them with a BSON library of your choice.
A `DataConsumer` doesn't own its `DataClient`, so keep the `DataClient` and its `ViamClient` alive for as long as you use the consumer, for example as members of your resource.

{{% /tab %}}
{{< /tabs >}}

The resource only gets data that was captured and synced, so [configure data capture](/data/capture-sync/capture-and-sync-data/) for the resource you query.

### Elevate access

The [module environment variables](/reference/) `VIAM_API_KEY` and `VIAM_API_KEY_ID` provide [machine owner access](/organization/rbac/) for the machine the module is running on.

If you need a higher level of access, you can pass API keys as part of the module configuration:

1. Create an API key with the appropriate [permissions](/organization/rbac/) from your organization settings page.
1. Add the API key and API key ID values to the module configuration:

   ```json
   {
     "modules": [
       {
         "type": "registry",
         "name": "example-module",
         "module_id": "naomi:example-module",
         "version": "latest",
         "env": {
           "VIAM_API_KEY": "abcdefg987654321abcdefghi",
           "VIAM_API_KEY_ID": "1234abcd-123a-987b-1234567890abc"
         }
       }
     ]
   }
   ```

   This changes the environment variables `VIAM_API_KEY` and `VIAM_API_KEY_ID` from the default to the provided ones.

## Use the machine management API from a module

To use the [machine management (`robot_client`) API](/reference/apis/robot/), you must get the machine's FQDN and API keys from the module environment variables.

{{< tabs >}}
{{% tab name="Python" %}}

1. Add the following imports and the `create_robot_client_from_module` method:

   ```python {class="line-numbers linkable-line-numbers"}
   # Add imports
   import os
   from viam.robot.client import RobotClient

   # For robot client, you can also use the machine's FQDN:
   async def create_robot_client_from_module():
       # Get API credentials from module environment variables
       api_key = os.environ.get("VIAM_API_KEY")
       api_key_id = os.environ.get("VIAM_API_KEY_ID")
       machine_fqdn = os.environ.get("VIAM_MACHINE_FQDN")

       if not api_key or not api_key_id or not machine_fqdn:
           raise Exception("VIAM_API_KEY, VIAM_API_KEY_ID, and " +
                           "VIAM_MACHINE_FQDN " +
                           "environment variables are required")

       # Create robot client options with API key authentication
       opts = RobotClient.Options.with_api_key(
           api_key=api_key,
           api_key_id=api_key_id
       )

       # Create RobotClient using the machine's FQDN
       robot_client = await RobotClient.at_address(machine_fqdn, opts)

       return robot_client
   ```

1. Add the `robot_client` or other clients to the resource class:

   ```python {class="line-numbers linkable-line-numbers"}
   class TestSensor(Sensor, EasyResource):
       robot_client: Optional[RobotClient] = None
       # ...
   ```

1. Initialize the client and use it:

   ```python {class="line-numbers linkable-line-numbers"}
   async def some_module_function(self):
       # Ensure there is only one robot client
       if not self.robot_client:
           self.robot_client = await create_robot_client_from_module()
       # Use the robot client
       resources = [str(name) for name in self.robot_client.resource_names]
   ```

{{% /tab %}}
{{% tab name="Go" %}}

1. Add the following imports and the `createRobotClientFromModule` function:

   ```go {class="line-numbers linkable-line-numbers"}
   "os"
   "go.viam.com/rdk/robot/client"

   func createRobotClientFromModule(ctx context.Context, logger logging.Logger) (*client.RobotClient, error) {
     robotClient, err := client.New(
           ctx,
           os.Getenv("VIAM_MACHINE_FQDN"),
           logger,
           client.WithDialOptions(client.WithEntityCredentials(
               os.Getenv("VIAM_API_KEY_ID"),
               client.Credentials{
                   Type:    client.CredentialsTypeAPIKey,
                   Payload: os.Getenv("VIAM_API_KEY"),
               })),
       )
       if err != nil {
           return nil, err
       }
     return robotClient, nil
   }
   ```

1. Add the `viam_client` and other clients to the resource class:

   ```go {class="line-numbers linkable-line-numbers"}
   type testPlatformApisGoModuleTestDataClient struct {
     resource.AlwaysRebuild

     name resource.Name

     logger logging.Logger
     cfg    Config

     cancelCtx  context.Context
     cancelFunc func()

     machine *client.RobotClient
   }
   ```

1. Initialize the clients and use them:

```go {class="line-numbers linkable-line-numbers"}
func (s *exampleModuleResource) SomeModuleFunction(ctx context.Context, extra map[string]interface{}) (map[string]interface{}, error) {
  if s.machine == nil {
    var err error
    s.machine, err = createRobotClientFromModule(ctx, s.logger)
    if err != nil {
      return nil, err
    }
  }
  resources := s.machine.ResourceNames()

  // Use resources...
  return map[string]interface{}{"resource_count": len(resources)}, nil

}
```

{{% /tab %}}
{{% /tabs %}}

To elevate access for the machine management API, follow the same steps described in [Elevate access](#elevate-access) above.
