### AddLocation

Save a named position on the active map, or save the machine's current position if you omit the position.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to save.
- `position` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (optional): The position to save. Omit to use the robot’s current position.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Location](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Location)): The saved location.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.add_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(AddLocationReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#AddLocationReq)

**Returns:**

- [(Location)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Location)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

To connect from Node.js, which has no built-in WebRTC, see [Node.js setup](/build-apps/setup/node/).

**Parameters:**

- `locationName` (string) (required): The name to save the location under.
- `position` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Position](https://ts.viam.dev/classes/navigationApi.Position.html)>) (optional): The position to save. Defaults to the robot's current position.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Location](https://ts.viam.dev/classes/navigationApi.Location.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#addlocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `position` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Location](https://flutter.viam.dev/viam_protos.service.navigation/Location-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final location = await myNavigationService.addLocation('kitchen');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/addLocation.html).

{{% /tab %}}
{{< /tabs >}}

### GetLocation

Get a saved location by name; to get the machine's current position, use `GetPosition` instead.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to retrieve.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Location](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Location)): The requested location.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Location)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Location)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the location to get.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Location](https://ts.viam.dev/classes/navigationApi.Location.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getlocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Location](https://flutter.viam.dev/viam_protos.service.navigation/Location-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final location = await myNavigationService.getLocation('kitchen');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getLocation.html).

{{% /tab %}}
{{< /tabs >}}

### ListLocations

List all saved locations on the active map.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- (List[[viam.proto.service.navigation.Location](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Location)]): All saved locations.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.list_locations).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [([]Location)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Location)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Location](https://ts.viam.dev/classes/navigationApi.Location.html)[]>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#listlocations).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Location](https://flutter.viam.dev/viam_protos.service.navigation/Location-class.html)>\>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final locations = await myNavigationService.listLocations();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/listLocations.html).

{{% /tab %}}
{{< /tabs >}}

### UpdateLocation

Change a saved location's position or name, updating every route waypoint that references the location when you rename it.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to update.
- `position` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (optional): The new position. Omit to leave the position unchanged.
- `new_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The new name for the location. Omit to leave the name unchanged.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Location](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Location)): The updated location.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.update_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(UpdateLocationReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#UpdateLocationReq)

**Returns:**

- [(Location)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Location)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the location to update.
- `position` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Position](https://ts.viam.dev/classes/navigationApi.Position.html)>) (optional): The new position. Omit to leave the position unchanged.
- `newName` (string) (optional): The new name. Omit to leave the name unchanged.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Location](https://ts.viam.dev/classes/navigationApi.Location.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#updatelocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `position` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html)? (optional)
- `newName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Location](https://flutter.viam.dev/viam_protos.service.navigation/Location-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final location = await myNavigationService.updateLocation('kitchen', newName: 'galley');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/updateLocation.html).

{{% /tab %}}
{{< /tabs >}}

### DeleteLocation

Delete a saved location and remove it from every route that references it.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to delete.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- None.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.delete_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the location to delete.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<void>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#deletelocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<void>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
await myNavigationService.deleteLocation('kitchen');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/deleteLocation.html).

{{% /tab %}}
{{< /tabs >}}

### AddRoute

Create a named route from an ordered list of waypoints, each of which must reference an existing location.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `route_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the route to save.
- `waypoints` (List[[viam.proto.service.navigation.Waypoint](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Waypoint)]) (optional): The ordered waypoints that make up the route.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Route](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Route)): The saved route.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.add_route).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(AddRouteReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#AddRouteReq)

**Returns:**

- [(Route)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Route)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `routeName` (string) (required): The name to save the route under.
- `waypoints` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Waypoint](https://ts.viam.dev/classes/navigationApi.Waypoint.html)>[]) (required): The ordered list of waypoints for the route.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Route](https://ts.viam.dev/classes/navigationApi.Route.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#addroute).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `routeName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `waypoints` [List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Waypoint](https://flutter.viam.dev/viam_protos.service.navigation/Waypoint-class.html)> (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Route](https://flutter.viam.dev/viam_protos.service.navigation/Route-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final route = await myNavigationService.addRoute('patrol', [Waypoint(location: 'kitchen'), Waypoint(location: 'den')]);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/addRoute.html).

{{% /tab %}}
{{< /tabs >}}

### GetRoute

Get a route by name.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `route_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the route to retrieve.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Route](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Route)): The requested route.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_route).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Route)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Route)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `routeName` (string) (required): The name of the route to get.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Route](https://ts.viam.dev/classes/navigationApi.Route.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getroute).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `routeName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Route](https://flutter.viam.dev/viam_protos.service.navigation/Route-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final route = await myNavigationService.getRoute('patrol');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getRoute.html).

{{% /tab %}}
{{< /tabs >}}

### ListRoutes

List all routes on the active map.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- (List[[viam.proto.service.navigation.Route](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Route)]): All saved routes.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.list_routes).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [([]Route)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Route)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Route](https://ts.viam.dev/classes/navigationApi.Route.html)[]>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#listroutes).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Route](https://flutter.viam.dev/viam_protos.service.navigation/Route-class.html)>\>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final routes = await myNavigationService.listRoutes();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/listRoutes.html).

{{% /tab %}}
{{< /tabs >}}

### UpdateRoute

Rename a route, replace its waypoints, or both.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `route_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the route to update.
- `new_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The new name for the route. Omit to leave the name unchanged.
- `waypoints` (List[[viam.proto.service.navigation.Waypoint](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Waypoint)]) (optional): The new ordered waypoints. Omit to leave the waypoints unchanged; pass an empty list to clear them.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Route](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Route)): The updated route.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.update_route).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(UpdateRouteReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#UpdateRouteReq)

**Returns:**

- [(Route)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Route)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `routeName` (string) (required): The name of the route to update.
- `newName` (string) (optional): The new name. Omit to leave the name unchanged.
- `waypoints` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Waypoint](https://ts.viam.dev/classes/navigationApi.Waypoint.html)>[]) (optional): The replacement waypoints. Omit to leave them unchanged.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Route](https://ts.viam.dev/classes/navigationApi.Route.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#updateroute).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `routeName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `newName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `waypoints` [List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Waypoint](https://flutter.viam.dev/viam_protos.service.navigation/Waypoint-class.html)>? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Route](https://flutter.viam.dev/viam_protos.service.navigation/Route-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final route = await myNavigationService.updateRoute('patrol', waypoints: [Waypoint(location: 'kitchen')]);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/updateRoute.html).

{{% /tab %}}
{{< /tabs >}}

### DeleteRoute

Delete a route without affecting the locations it references.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `route_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the route to delete.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- None.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.delete_route).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `routeName` (string) (required): The name of the route to delete.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<void>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#deleteroute).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `routeName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<void>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
await myNavigationService.deleteRoute('patrol');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/deleteRoute.html).

{{% /tab %}}
{{< /tabs >}}

### AddZone

Create a keep-out zone, which the planner avoids, or a speed-limit zone, inside which the planner caps speed, on the active map.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `zone_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the zone to save.
- `type` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The type of zone, either “keepout” or “speed_limit”.
- `geometry` (Dict[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (required): The shape of the zone (circle, box, or polygon).
- `max_speed` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): Max speed in meters/sec; required when type is “speed_limit”.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Zone](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Zone)): The saved zone.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.add_zone).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(AddZoneReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#AddZoneReq)

**Returns:**

- [(Zone)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Zone)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `zoneName` (string) (required): The name to save the zone under.
- `type` (string) (required): Either "keepout" or "speed_limit".
- `geometry` ([Struct](https://ts.viam.dev/classes/Struct.html)) (required): The zone's geometry (circle, box, or polygon).
- `maxSpeed` (number) (optional): The max speed in meters/sec. Required when type is "speed_limit".
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Zone](https://ts.viam.dev/classes/navigationApi.Zone.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#addzone).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `zoneName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `type` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `geometry` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic> (required)
- `maxSpeed` [double](https://api.flutter.dev/flutter/dart-core/double-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Zone](https://flutter.viam.dev/viam_protos.service.navigation/Zone-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final zone = await myNavigationService.addZone('stairs', 'keepout', {'type': 'circle', 'x': 0, 'y': 0, 'r': 1});
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/addZone.html).

{{% /tab %}}
{{< /tabs >}}

### GetZone

Get a zone by name.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `zone_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the zone to retrieve.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Zone](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Zone)): The requested zone.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_zone).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Zone)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Zone)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `zoneName` (string) (required): The name of the zone to get.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Zone](https://ts.viam.dev/classes/navigationApi.Zone.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getzone).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `zoneName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Zone](https://flutter.viam.dev/viam_protos.service.navigation/Zone-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final zone = await myNavigationService.getZone('stairs');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getZone.html).

{{% /tab %}}
{{< /tabs >}}

### ListZones

List the zones on the active map, optionally filtered by zone type.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `type` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): Filter by zone type, either “keepout” or “speed_limit”.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- (List[[viam.proto.service.navigation.Zone](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Zone)]): All saved zones matching the filter, if provided.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.list_zones).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `zoneType` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [([]Zone)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Zone)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `type` (string) (optional): Optional; "keepout" or "speed_limit".
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Zone](https://ts.viam.dev/classes/navigationApi.Zone.html)[]>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#listzones).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `type` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Zone](https://flutter.viam.dev/viam_protos.service.navigation/Zone-class.html)>\>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final zones = await myNavigationService.listZones(type: 'keepout');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/listZones.html).

{{% /tab %}}
{{< /tabs >}}

### UpdateZone

Change a zone's type, geometry, speed limit, or name.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `zone_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the zone to update.
- `type` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The new zone type. Omit to leave unchanged.
- `geometry` (Dict[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): The new shape of the zone. Omit to leave unchanged.
- `max_speed` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): The new max speed in meters/sec. Omit to leave unchanged.
- `new_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The new name for the zone. Omit to leave the name unchanged.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Zone](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Zone)): The updated zone.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.update_zone).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(UpdateZoneReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#UpdateZoneReq)

**Returns:**

- [(Zone)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Zone)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `zoneName` (string) (required): The name of the zone to update.
- `type` (string) (optional): Optional; "keepout" or "speed_limit".
- `geometry` ([Struct](https://ts.viam.dev/classes/Struct.html)) (optional): Optional; the zone's new geometry.
- `maxSpeed` (number) (optional): Optional; the new max speed in meters/sec.
- `newName` (string) (optional): Optional; the new name for the zone.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Zone](https://ts.viam.dev/classes/navigationApi.Zone.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#updatezone).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `zoneName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `type` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `geometry` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)
- `maxSpeed` [double](https://api.flutter.dev/flutter/dart-core/double-class.html)? (optional)
- `newName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Zone](https://flutter.viam.dev/viam_protos.service.navigation/Zone-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final zone = await myNavigationService.updateZone('stairs', maxSpeed: 0.5);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/updateZone.html).

{{% /tab %}}
{{< /tabs >}}

### DeleteZone

Delete a zone.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `zone_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the zone to delete.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- None.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.delete_zone).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `zoneName` (string) (required): The name of the zone to delete.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<void>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#deletezone).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `zoneName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<void>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
await myNavigationService.deleteZone('stairs');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/deleteZone.html).

{{% /tab %}}
{{< /tabs >}}

### NavigateToLocation

Plan an obstacle-aware path to a saved location and start driving it, returning once the goal is accepted.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to navigate to.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.navigate_to_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the saved location to navigate to.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#navigatetolocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.navigateToLocation('kitchen');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/navigateToLocation.html).

{{% /tab %}}
{{< /tabs >}}

### NavigateToPoint

Plan an obstacle-aware path to a position and start driving it, returning once the goal is accepted.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `destination` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (required): The destination to navigate to.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.navigate_to_point).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `destination` [(Position)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Position)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `destination` ([Position](https://ts.viam.dev/types/Position.html)) (required): The destination to navigate to.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#navigatetopoint).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `destination` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.navigateToPoint(NavigationPosition(pose: Pose(x: 1000, y: 0, z: 0)));
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/navigateToPoint.html).

{{% /tab %}}
{{< /tabs >}}

### NavigateRoute

Drive a saved route or an inline list of waypoints one waypoint at a time using the obstacle-aware planner.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `route_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The name of a previously saved route.
- `waypoints` (List[[viam.proto.service.navigation.Waypoint](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Waypoint)]) (optional): An inline list of waypoints.
- `start_index` ([int](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): The index of the waypoint to start at.
- `start_nearest` ([bool](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)) (optional): Start at the waypoint nearest to the robot’s current position, overriding start_index.
- `loop` ([bool](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)) (optional): Loop the route indefinitely.
- `wait` ([bool](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)) (optional): With loop, only return once the robot has stopped.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.navigate_route).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(NavigateRouteReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#NavigateRouteReq)

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `options` ([NavigateRouteOptions](https://ts.viam.dev/interfaces/NavigateRouteOptions.html)) (required): The route, and how to drive it. See [`NavigateRouteOptions`](https://ts.viam.dev/interfaces/NavigateRouteOptions.html).
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

**Example:**

```ts {class="line-numbers linkable-line-numbers"}
const status = await navigation.navigateRoute({ routeName: 'patrol', loop: true });
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#navigateroute).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `routeName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `waypoints` [List](https://api.flutter.dev/flutter/dart-core/List-class.html)<[Waypoint](https://flutter.viam.dev/viam_protos.service.navigation/Waypoint-class.html)>? (optional)
- `startIndex` [int](https://api.flutter.dev/flutter/dart-core/int-class.html)? (optional)
- `startNearest` [bool](https://api.flutter.dev/flutter/dart-core/bool-class.html)? (optional)
- `loop` [bool](https://api.flutter.dev/flutter/dart-core/bool-class.html)? (optional)
- `wait` [bool](https://api.flutter.dev/flutter/dart-core/bool-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.navigateRoute(routeName: 'patrol', loop: true);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/navigateRoute.html).

{{% /tab %}}
{{< /tabs >}}

### PlanToPoint

Compute a path from the machine's current position, or from a given start, to a position without moving, returning an error if no path exists.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `destination` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (required): The destination to plan to.
- `start` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (optional): The position to plan from. Defaults to the robot’s current position.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Plan](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Plan)): The planned path.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.plan_to_point).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(PlanToPointReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#PlanToPointReq)

**Returns:**

- [(Plan)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Plan)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `destination` ([Position](https://ts.viam.dev/types/Position.html)) (required): The destination to plan to.
- `start` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Position](https://ts.viam.dev/classes/navigationApi.Position.html)>) (optional): Optional; the starting position. Defaults to getPosition.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Plan](https://ts.viam.dev/classes/navigationApi.Plan.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#plantopoint).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `destination` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html) (required)
- `start` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Plan](https://flutter.viam.dev/viam_protos.service.navigation/Plan-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final plan = await myNavigationService.planToPoint(NavigationPosition(pose: Pose(x: 1000, y: 0, z: 0)));
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/planToPoint.html).

{{% /tab %}}
{{< /tabs >}}

### PlanToLocation

Compute a path to a saved location without moving, returning an error if no path exists.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to plan to.
- `start` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (optional): The position to plan from. Defaults to the robot’s current position.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Plan](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Plan)): The planned path.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.plan_to_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(PlanToLocationReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#PlanToLocationReq)

**Returns:**

- [(Plan)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Plan)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the saved location to plan to.
- `start` ([PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Position](https://ts.viam.dev/classes/navigationApi.Position.html)>) (optional): Optional; the starting position. Defaults to getPosition.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Plan](https://ts.viam.dev/classes/navigationApi.Plan.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#plantolocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `start` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Plan](https://flutter.viam.dev/viam_protos.service.navigation/Plan-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final plan = await myNavigationService.planToLocation('kitchen');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/planToLocation.html).

{{% /tab %}}
{{< /tabs >}}

### ExecutePlan

Drive a plan, typically one returned by `PlanToPoint` or `PlanToLocation`.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `plan` ([viam.proto.service.navigation.Plan](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Plan)) (required): The plan to execute, as returned by plan_to_point or plan_to_location.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.execute_plan).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `plan` [(Plan)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Plan)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `plan` ([Plan](https://ts.viam.dev/types/Plan.html)) (required): The plan to execute.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#executeplan).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `plan` [Plan](https://flutter.viam.dev/viam_protos.service.navigation/Plan-class.html) (required)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.executePlan(plan);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/executePlan.html).

{{% /tab %}}
{{< /tabs >}}

### GoToLocation

Drive directly to a saved location with a closed-loop controller, without full path planning, for short moves such as docking.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `location_name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the location to drive to.
- `wait` ([bool](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)) (optional): Whether to wait until the robot has arrived. Defaults to true.
- `linear_m_per_sec` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): The linear speed to drive at.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.go_to_location).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(GoToLocationReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#GoToLocationReq)

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `locationName` (string) (required): The name of the saved location to go to.
- `wait` (boolean) (optional): Optional; defaults to true. With false, returns immediately while navigating.
- `linearMPerSec` (number) (optional): Optional; the linear speed to drive at.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#gotolocation).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `locationName` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)
- `wait` [bool](https://api.flutter.dev/flutter/dart-core/bool-class.html)? (optional)
- `linearMPerSec` [double](https://api.flutter.dev/flutter/dart-core/double-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.goToLocation('dock', wait: false);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/goToLocation.html).

{{% /tab %}}
{{< /tabs >}}

### GoToPoint

Drive directly to a position with a closed-loop controller, without full path planning, for short moves such as docking.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `destination` ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)) (required): The destination to drive to.
- `wait` ([bool](https://docs.python.org/3/library/stdtypes.html#boolean-type-bool)) (optional): Whether to wait until the robot has arrived. Defaults to true.
- `linear_m_per_sec` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): The linear speed to drive at.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.go_to_point).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(GoToPointReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#GoToPointReq)

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `destination` ([Position](https://ts.viam.dev/types/Position.html)) (required): The destination to go to.
- `wait` (boolean) (optional): Optional; defaults to true. With false, returns immediately while navigating.
- `linearMPerSec` (number) (optional): Optional; the linear speed to drive at.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#gotopoint).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `destination` [NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html) (required)
- `wait` [bool](https://api.flutter.dev/flutter/dart-core/bool-class.html)? (optional)
- `linearMPerSec` [double](https://api.flutter.dev/flutter/dart-core/double-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.goToPoint(NavigationPosition(pose: Pose(x: 500, y: 0, z: 0)));
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/goToPoint.html).

{{% /tab %}}
{{< /tabs >}}

### Suspend

Stop motion but keep the current goal, including the current waypoint and loop setting for routes, so that you can resume it later.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `reason` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): The reason for suspending, reported on the suspended goal.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.suspend).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `reason` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `reason` (string) (optional): Optional; reported on the suspended goal.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#suspend).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `reason` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.suspend(reason: 'door closed');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/suspend.html).

{{% /tab %}}
{{< /tabs >}}

### Resume

Resume the suspended goal the same way it was started.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.resume).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#resume).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.resume();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/resume.html).

{{% /tab %}}
{{< /tabs >}}

### Cancel

Stop all motion and discard both the active goal and any suspended goal.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The resulting navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.cancel).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#cancel).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.cancel();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/cancel.html).

{{% /tab %}}
{{< /tabs >}}

### GetPosition

Get the machine's current position on the active map.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Position](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Position)): The current position of the robot.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_position).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Position)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Position)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Position](https://ts.viam.dev/classes/navigationApi.Position.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getposition).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationPosition](https://flutter.viam.dev/viam_sdk/NavigationPosition.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final position = await myNavigationService.getPosition();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getPosition.html).

{{% /tab %}}
{{< /tabs >}}

### GetNavigationStatus

Get the full navigation state, including the machine's current position and the latest goal.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Status](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Status)): The current navigation status.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_navigation_status).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(Status)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Status)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Status](https://ts.viam.dev/classes/navigationApi.Status.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getnavigationstatus).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationStatus](https://flutter.viam.dev/viam_sdk/NavigationStatus.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final status = await myNavigationService.getNavigationStatus();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getNavigationStatus.html).

{{% /tab %}}
{{< /tabs >}}

### GetProperties

Get the map type the service operates on and the machine's properties, which do not change while the service is running.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.Properties](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.Properties)): Information about the navigation service.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_properties).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(Properties)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Properties)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[navigationApi](https://ts.viam.dev/modules/navigationApi.html).[Properties](https://ts.viam.dev/classes/navigationApi.Properties.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getproperties).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- None.

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[NavigationProperties](https://flutter.viam.dev/viam_sdk/NavigationProperties.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final properties = await myNavigationService.getProperties();
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getProperties.html).

{{% /tab %}}
{{< /tabs >}}

### GetCostmap

Get the local or global costmap as a downsampled grid, for display in user interfaces.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `layer` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (optional): Which costmap layer to retrieve, one of “auto”, “local”, or “global”. Defaults to “auto”.
- `stride` ([int](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): Downsample factor. Defaults to 2.
- `extra` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), Any]) (optional): Extra options to pass to the underlying RPC call.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- ([viam.proto.service.navigation.GetCostmapResponse](https://python.viam.dev/autoapi/viam/proto/service/navigation/index.html#viam.proto.service.navigation.GetCostmapResponse)): The requested costmap.

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_costmap).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(CostmapReq)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#CostmapReq)

**Returns:**

- [(Costmap)](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Costmap)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/navigation#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `layer` (string) (optional): Optional; "auto", "local", or "global". Defaults to "auto".
- `stride` (number) (optional): Optional; the downsample factor. Defaults to 2.
- `extra` ({}) (optional)
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[GetCostmapResponse](https://ts.viam.dev/classes/navigationApi.GetCostmapResponse.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getcostmap).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `layer` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `stride` [int](https://api.flutter.dev/flutter/dart-core/int-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[GetCostmapResponse](https://flutter.viam.dev/viam_protos.service.navigation/GetCostmapResponse-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
final costmap = await myNavigationService.getCostmap(layer: 'local');
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getCostmap.html).

{{% /tab %}}
{{< /tabs >}}

### Reconfigure

Reconfigure this resource.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `deps` [(Dependencies)](https://pkg.go.dev/go.viam.com/rdk/resource#Dependencies): The resource dependencies.
- `conf` [(Config)](https://pkg.go.dev/go.viam.com/rdk/resource#Config): The resource configuration.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{< /tabs >}}

### FromRobot

Get the resource from the provided machine.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `robot` ([viam.robot.client.RobotClient](https://python.viam.dev/autoapi/viam/robot/client/index.html#viam.robot.client.RobotClient)) (required): The robot.
- `name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the service.

**Returns:**

- (Self): The service, if it exists on the robot.

**Example:**

```python {class="line-numbers linkable-line-numbers"}
async def connect() -> RobotClient:
    # Replace "<API-KEY>" (including brackets) with your API key and "<API-KEY-ID>" with your API key ID
    options = RobotClient.Options.with_api_key("<API-KEY>", "<API-KEY-ID>")
    # Replace "<MACHINE-URL>" (included brackets) with your machine's connection URL or FQDN
    return await RobotClient.at_address("<MACHINE-URL>", options)

async def main():
    robot = await connect()

    # Can be used with any resource, using the motion service as an example
    motion = MotionClient.from_robot(robot=machine, name="builtin")

    robot.close()
```

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.from_robot).

{{% /tab %}}
{{< /tabs >}}

### DoCommand

Execute model-specific commands that are not otherwise defined by the service API.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `command` (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), [ValueTypes](https://python.viam.dev/autoapi/viam/utils/index.html#viam.utils.ValueTypes)]) (required): The command to execute.
- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), [viam.utils.ValueTypes](https://python.viam.dev/autoapi/viam/utils/index.html#viam.utils.ValueTypes)]): Result of the executed command.

**Example:**

```python {class="line-numbers linkable-line-numbers"}
my_navigation_svc = NavigationClient.from_robot(robot=machine, name="my_navigation_svc")

my_command = {
  "cmnd": "dosomething",
  "someparameter": 52
}

await my_navigation_svc.do_command(command=my_command)
```

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.do_command).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `cmd` [(map[string]interface{})](https://go.dev/blog/maps): The command to execute.

**Returns:**

- [(map[string]interface{})](https://pkg.go.dev/builtin#string): The command response.
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myNavigationSvc, err := navigation.FromProvider(machine, "my_navigation_svc")

command := map[string]interface{}{"cmd": "test", "data1": 500}
result, err := myNavigationSvc.DoCommand(context.Background(), command)
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `command` ([Struct](https://ts.viam.dev/classes/Struct.html) | Record\<string, [JsonValue](https://ts.viam.dev/types/JsonValue.html)>) (required): The command to execute. Accepts either a [`Struct`](https://ts.viam.dev/classes/Struct.html) or a plain object,
  which will be converted automatically.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[JsonValue](https://ts.viam.dev/types/JsonValue.html)>)

**Example:**

```ts {class="line-numbers linkable-line-numbers"}
// Plain object (recommended)
const result = await resource.doCommand({
  myCommand: { key: 'value' },
});

// Struct (still supported)
import { Struct } from '@viamrobotics/sdk';

const result = await resource.doCommand(Struct.fromJson({ myCommand: { key: 'value' } }));
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#docommand).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `command` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic> (required)

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>\>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example using doCommand with an arm component
const command = {'cmd': 'test', 'data1': 500};
var result = myArm.doCommand(command);
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/doCommand.html).

{{% /tab %}}
{{< /tabs >}}

### GetStatus

Get the current status of the navigation service as a map of key-value pairs describing its state.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `timeout` ([float](https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex)) (optional): An option to set how long to wait (in seconds) before calling a time-out and closing the underlying RPC call.

**Returns:**

- (Mapping[[str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str), [viam.utils.ValueTypes](https://python.viam.dev/autoapi/viam/utils/index.html#viam.utils.ValueTypes)]): The status of the service.

**Example:**

```python {class="line-numbers linkable-line-numbers"}
status = await service.get_status()
```

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_status).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(map[string]interface{})](https://pkg.go.dev/builtin#string)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myNavigationSvc, err := navigation.FromProvider(machine, "my_navigation_svc")

status, err := myNavigationSvc.Status(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[JsonValue](https://ts.viam.dev/types/JsonValue.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#getstatus).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- None.

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>\>

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/Resource/getStatus.html).

{{% /tab %}}
{{< /tabs >}}

### GetResourceName

Get the `ResourceName` for this instance of the navigation service.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- `name` ([str](https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str)) (required): The name of the Resource.

**Returns:**

- ([viam.proto.common.ResourceName](https://python.viam.dev/autoapi/viam/proto/common/index.html#viam.proto.common.ResourceName)): The ResourceName of this Resource.

**Example:**

```python {class="line-numbers linkable-line-numbers"}
my_navigation_svc_name = NavigationClient.get_resource_name("my_navigation_svc")
```

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.get_resource_name).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- None.

**Returns:**

- [(Name)](https://pkg.go.dev/go.viam.com/rdk@v0.89.0/resource#Name)

**Example:**

```go {class="line-numbers linkable-line-numbers"}
my_nav, err := navigation.FromProvider(machine, "my_nav_svc")

err := my_nav.Name()
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- None.

**Returns:**

- (string): The name of the resource.

**Example:**

```ts {class="line-numbers linkable-line-numbers"}
navigation.name
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/NavigationClient.html#name).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `name` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)

**Returns:**

- [ResourceName](https://flutter.viam.dev/viam_sdk/ResourceName-class.html)

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/NavigationClient/getResourceName.html).

{{% /tab %}}
{{< /tabs >}}

### Close

Safely shut down the resource and prevent further use.

{{< tabs >}}
{{% tab name="Python" %}}

**Parameters:**

- None.

**Returns:**

- None.

**Example:**

```python {class="line-numbers linkable-line-numbers"}
my_navigation_svc = NavigationClient.from_robot(robot=machine, name="my_navigation_svc")
await my_navigation_svc.close()
```

For more information, see the [Python SDK Docs](https://python.viam.dev/autoapi/viam/services/navigation/client/index.html#viam.services.navigation.client.NavigationClient.close).

{{% /tab %}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
my_nav, err := navigation.FromProvider(machine, "my_nav_svc")

err := my_nav.Close(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{< /tabs >}}
