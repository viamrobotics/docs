<!-- prettier-ignore -->
| Method Name | Description |
| ----------- | ----------- |
| [`AddLocation`](/reference/apis/services/navigation/#addlocation) | Save a named position on the active map, or save the machine's current position if you omit the position. |
| [`GetLocation`](/reference/apis/services/navigation/#getlocation) | Get a saved location by name; to get the machine's current position, use `GetPosition` instead. |
| [`ListLocations`](/reference/apis/services/navigation/#listlocations) | List all saved locations on the active map. |
| [`UpdateLocation`](/reference/apis/services/navigation/#updatelocation) | Change a saved location's position or name, updating every route waypoint that references the location when you rename it. |
| [`DeleteLocation`](/reference/apis/services/navigation/#deletelocation) | Delete a saved location and remove it from every route that references it. |
| [`AddRoute`](/reference/apis/services/navigation/#addroute) | Create a named route from an ordered list of waypoints, each of which must reference an existing location. |
| [`GetRoute`](/reference/apis/services/navigation/#getroute) | Get a route by name. |
| [`ListRoutes`](/reference/apis/services/navigation/#listroutes) | List all routes on the active map. |
| [`UpdateRoute`](/reference/apis/services/navigation/#updateroute) | Rename a route, replace its waypoints, or both. |
| [`DeleteRoute`](/reference/apis/services/navigation/#deleteroute) | Delete a route without affecting the locations it references. |
| [`AddZone`](/reference/apis/services/navigation/#addzone) | Create a keep-out zone, which the planner avoids, or a speed-limit zone, inside which the planner caps speed, on the active map. |
| [`GetZone`](/reference/apis/services/navigation/#getzone) | Get a zone by name. |
| [`ListZones`](/reference/apis/services/navigation/#listzones) | List the zones on the active map, optionally filtered by zone type. |
| [`UpdateZone`](/reference/apis/services/navigation/#updatezone) | Change a zone's type, geometry, speed limit, or name. |
| [`DeleteZone`](/reference/apis/services/navigation/#deletezone) | Delete a zone. |
| [`NavigateToLocation`](/reference/apis/services/navigation/#navigatetolocation) | Plan an obstacle-aware path to a saved location and start driving it, returning once the goal is accepted. |
| [`NavigateToPoint`](/reference/apis/services/navigation/#navigatetopoint) | Plan an obstacle-aware path to a position and start driving it, returning once the goal is accepted. |
| [`NavigateRoute`](/reference/apis/services/navigation/#navigateroute) | Drive a saved route or an inline list of waypoints one waypoint at a time using the obstacle-aware planner. |
| [`PlanToPoint`](/reference/apis/services/navigation/#plantopoint) | Compute a path from the machine's current position, or from a given start, to a position without moving, returning an error if no path exists. |
| [`PlanToLocation`](/reference/apis/services/navigation/#plantolocation) | Compute a path to a saved location without moving, returning an error if no path exists. |
| [`ExecutePlan`](/reference/apis/services/navigation/#executeplan) | Drive a plan, typically one returned by `PlanToPoint` or `PlanToLocation`. |
| [`GoToLocation`](/reference/apis/services/navigation/#gotolocation) | Drive directly to a saved location with a closed-loop controller, without full path planning, for short moves such as docking. |
| [`GoToPoint`](/reference/apis/services/navigation/#gotopoint) | Drive directly to a position with a closed-loop controller, without full path planning, for short moves such as docking. |
| [`Suspend`](/reference/apis/services/navigation/#suspend) | Stop motion but keep the current goal, including the current waypoint and loop setting for routes, so that you can resume it later. |
| [`Resume`](/reference/apis/services/navigation/#resume) | Resume the suspended goal the same way it was started. |
| [`Cancel`](/reference/apis/services/navigation/#cancel) | Stop all motion and discard both the active goal and any suspended goal. |
| [`GetPosition`](/reference/apis/services/navigation/#getposition) | Get the machine's current position on the active map. |
| [`GetNavigationStatus`](/reference/apis/services/navigation/#getnavigationstatus) | Get the full navigation state, including the machine's current position and the latest goal. |
| [`GetProperties`](/reference/apis/services/navigation/#getproperties) | Get the map type the service operates on and the machine's properties, which do not change while the service is running. |
| [`GetCostmap`](/reference/apis/services/navigation/#getcostmap) | Get the local or global costmap as a downsampled grid, for display in user interfaces. |
| [`Reconfigure`](/reference/apis/services/navigation/#reconfigure) | Reconfigure this resource. |
| [`FromRobot`](/reference/apis/services/navigation/#fromrobot) | Get the resource from the provided machine. |
| [`DoCommand`](/reference/apis/services/navigation/#docommand) | Execute model-specific commands that are not otherwise defined by the service API. |
| [`GetStatus`](/reference/apis/services/navigation/#getstatus) | Get the current status of the navigation service as a map of key-value pairs describing its state. |
| [`GetResourceName`](/reference/apis/services/navigation/#getresourcename) | Get the `ResourceName` for this instance of the navigation service. |
| [`Close`](/reference/apis/services/navigation/#close) | Safely shut down the resource and prevent further use. |
