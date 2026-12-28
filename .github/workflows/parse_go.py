import re as regex

from parser_utils import make_soup


## Language-specific resource name overrides:
##   "proto_resource_name" : "language-specific_resource_name"
##   "as-it-appears-in-type-array": "as-it-is-used-per-sdk"
## Note: Always remap generic component and service, for all languages,
##       as this must be unique for this script, but is non-unique across sdks.
go_resource_overrides = {
    "generic_component": "generic",
    "input_controller": "input",
    "movement_sensor": "movementsensor",
    "power_sensor": "powersensor",
    "pose_tracker": "posetracker",
    "generic_service": "generic",
    "base_remote_control": "baseremotecontrol",
    "data_manager": "datamanager",
    "audio_in": "audioin",
    "audio_out": "audioout",
    "world_state_store": "worldstatestore",
    "chat_model": "chatmodel",
}

## Components whose viam-server API server serves Get3DModels through the optional resource.Modeled3D
## interface, without the component interface embedding it (rdk#6902). The arm embeds it, so it's detected
## from its interface instead. Add a component here when viam-server starts serving Get3DModels for it.
go_modeled3d_optional = ["base", "camera", "gantry", "generic_component", "gripper"]

## Ignore these specific APIs if they error, are deprecated, etc:
## {resource}.{methodname} to exclude a specific method, or
## interface.{interfacename} to exclude an entire Go interface:
go_ignore_apis = [
    'interface.NavStore', # motion service interface
    'interface.LocalRobot', # robot interface
    'interface.RemoteRobot', # robot interface
    'robot.RemoteByName', # robot method
    'robot.ResourceByName', # robot method
    'robot.RemoteNames', # robot method
    #'robot.ResourceNames', # robot method
    'robot.ResourceRPCAPIs', # robot method
    'robot.ProcessManager', # robot method
    'robot.OperationManager', # robot method
    'robot.SessionManager', # robot method
    'robot.PackageManager', # robot method
    'robot.Logger', # robot method
    'app.RemoveTagsFromBinaryDataByFilter', # to be deprecated
    'app.AddTagsToBinaryDataByFilter' # to be deprecated
]

go_ignore_app_apis = [
    'GetBillingServiceConfig',
    'EnableBillingService',
    'DisableBillingService',
    'UpdateBillingService',
    'OrganizationGetLogo',
    'OrganizationSetLogo',
    'OrganizationGetSupportEmail',
    'OrganizationSetSupportEmail',
    'TransferRegistryItem',
    'ListOAuthApps',
    'NextPage',
    'Next',
    'AppClient',
    'BillingClient',
    'DataClient',
    'MLTrainingClient',
    'ProvisioningClient',
    'CreateKeyFromExistingKeyAuthorizations',
    'GetOrganizationsWithAccessToLocation',
    'GetRoverRentalRobots',
    'SendPaymentRequiredEmail',
    'DisableDataPipeline',
    'EnableDataPipeline',
    'FileUploadFromBytes',
    'UpdateBoundingBox',
    'GetTrainingJobLogs',
    'GetNetworkList',
    'GetSmartMachineStatus',
    'SetNetworkCredentials',
    'SetSmartMachineCredentials'
]



## Use these URLs for data types (for params, returns, and errors raised) that are
## built-in to the language or provided by a non-Viam third-party package:
## TODO: Not currently using these in parse(), but could do a simple replace()
##       or could handle in markdownification instead. TBD. Same with other SDK lang link arrays:
go_datatype_links = {
    "context": "https://pkg.go.dev/context",
    "map": "https://go.dev/blog/maps",
    "bool": "https://pkg.go.dev/builtin#bool",
    "int": "https://pkg.go.dev/builtin#int",
    "float64": "https://pkg.go.dev/builtin#float64",
    "image": "https://pkg.go.dev/image#Image",
    "r3.vector": "https://pkg.go.dev/github.com/golang/geo/r3#Vector",
    "string": "https://pkg.go.dev/builtin#string",
    "*geo.Point": "https://pkg.go.dev/github.com/kellydunn/golang-geo#Point",
    "primitive.ObjectID": "https://pkg.go.dev/go.mongodb.org/mongo-driver/bson/primitive#ObjectID",
    "error": "https://pkg.go.dev/builtin#error"
}


class GoParser:
    def __init__(self, proto_map_file, go_staging_url = None):
        self.proto_map_file = proto_map_file
        self.sdk_url = "https://pkg.go.dev"

        if go_staging_url:
            self.scrape_url = go_staging_url
            self.staging = True
        else:
            self.scrape_url = "https://pkg.go.dev"
            self.staging = False
        self.go_methods = {}


    def parse(self, type, viam_resources):
        self.go_methods[type] = {}

        for resource in viam_resources:

            ## Determine URL form for Go depending on type (like 'component'):
            if type in ("component", "service") and resource in go_resource_overrides:
                url = f"{self.scrape_url}/go.viam.com/rdk/{type}s/{go_resource_overrides[resource]}"
            elif type in ("component", "service"):
                url = f"{self.scrape_url}/go.viam.com/rdk/{type}s/{resource}"
            elif type == "robot" and resource in go_resource_overrides:
                url = f"{self.scrape_url}/go.viam.com/rdk/{type}/{go_resource_overrides[resource]}"
            elif type == "robot":
                url = f"{self.scrape_url}/go.viam.com/rdk/{type}"
            elif type == "app":
                url = f"{self.scrape_url}/go.viam.com/rdk/{type}"

            # Only initialize if it doesn't exist
            if resource not in self.go_methods[type]:
                self.go_methods[type][resource] = {}

            ## Scrape each parent method tag and all contained child tags for Go by resource:
            ## Skip Go: App (Go has no App client) and the generic component and service, which
            ## require explicit in-script workaround (DoCommand neither inherited (from resource.Resource)
            ## nor explicitly defined in-interface (not in Go docs, only in un-doc'd code):
            if resource != "generic_component" and resource != "generic_service" and resource != "app":

                soup = make_soup(url)
                if not soup:
                    print(f"DEBUG: No soup for {url}, skipping resource {resource}")
                    continue

                ## Get a raw dump of all go methods by interface for each resource:
                def find_interfaces(page_soup):
                    return page_soup.find_all(
                        lambda tag: tag.name == 'div'
                        and tag.get('class') == ['Documentation-declaration']
                        and tag.pre.text.startswith('type')
                        and "interface {" in tag.pre.text)

                ## Each entry is (interface, page URL, page soup), so that method links and code samples
                ## come from the page the interface is declared on:
                go_interfaces = [(i, url, soup) for i in find_interfaces(soup)]

                ## robot.Robot embeds framesystem.RobotFrameSystem, whose methods (GetPose, TransformPose,
                ## FrameSystemConfig, TransformPointCloud) pkg.go.dev shows only on the framesystem package page,
                ## not inline in robot.Robot. Scrape that one interface from there too:
                if type == "robot" and resource == "robot":
                    framesystem_url = f"{self.scrape_url}/go.viam.com/rdk/robot/framesystem"
                    framesystem_soup = make_soup(framesystem_url)
                    if framesystem_soup:
                        for i in find_interfaces(framesystem_soup):
                            if i.find('pre').text.startswith('type RobotFrameSystem interface {'):
                                go_interfaces.append((i, framesystem_url, framesystem_soup))
                    else:
                        print(f"DEBUG: No soup for {framesystem_url}, skipping RobotFrameSystem methods for {resource}")

                # some resources have more than one interface:
                for resource_interface, interface_url, interface_soup in go_interfaces:

                    ## Determine the interface name, which we need for the method_link:
                    interface_name = resource_interface.find('pre').text.splitlines()[0].removeprefix('type ').removesuffix(' interface {')

                    ## Exclude unwanted Go interfaces:
                    check_interface_name = 'interface.' + interface_name
                    if not check_interface_name in go_ignore_apis:

                        ## Loop through each method found for this interface:
                        for tag in resource_interface.find_all('span', attrs={"data-kind" : "method"}):

                            ## Create new empty dictionary for this specific method, to be appended to ongoing go_methods dictionary,
                            ## in form: go_methods[type][resource][method_name] = this_method_dict
                            this_method_dict = {}

                            tag_id = tag.get('id')
                            method_name = tag.get('id').split('.')[1]

                            ## Exclude unwanted Go methods:
                            check_method_name = resource + '.' + method_name
                            if not check_method_name in go_ignore_apis:

                                ## Look up method_name in proto_map file, and return matching proto:
                                with open(self.proto_map_file, 'r') as f:
                                    for row in f:
                                        if not row.startswith('#') \
                                        and row.startswith(resource + ',') \
                                        and row.split(',')[4] == method_name:
                                            this_method_dict["proto"] = row.split(',')[1]

                                ## Extract the raw text from resource_interface matching method_name.
                                ## Split by method span, throwing out remainder of span tag, catching cases where
                                ## id is first attr or data-kind is first attr, and slicing to omit the first match,
                                ## which is the opening of the method span tag, not needed:
                                this_method_raw1 = regex.split(r'id="' + tag_id + '"', str(resource_interface))[1].removeprefix('>').removeprefix(' data-kind="method">').lstrip()

                                ## Then, omit all text that begins a new method span, and additionally remove trailing
                                ## element closers for earlier tags we spliced into (pre and span):
                                this_method_raw2 = regex.split(r'<span .*data-kind="method".*>', this_method_raw1)[0].removesuffix('}</pre>\n</div>').removesuffix('</span>').rstrip()

                                ## An embedded interface (for example, `resource.Modeled3D` in the arm interface) isn't a method
                                ## span, so it and its comment would be appended to the preceding method's usage and description.
                                ## Interface members are separated by a blank line, so stop at the first one:
                                this_method_raw2 = this_method_raw2.split('\n\n')[0].rstrip()

                                method_description = ""

                                ## Get method description, if any comment spans are found:
                                if tag.find('span', class_='comment'):

                                    ## Iterate through all comment spans, splitting by opening comment tag, and
                                    ## omitting the first string, which is either the opening comment tag itself,
                                    ## or the usage of this method, if the comment is appended to the end of usage line:
                                    for comment in regex.split(r'<span class="comment">', this_method_raw2)[1:]:

                                        comment_raw = regex.split(r'</span>.*', comment.removeprefix('//'))[0].lstrip()
                                        method_description = method_description + comment_raw

                                ## Write comment field as appended comments if found, or empty string if none.
                                this_method_dict["description"] = method_description

                                ## Get full method usage string, by omitting all comment spans:
                                method_usage_raw = regex.sub(r'<span class="comment">.*</span>', '', this_method_raw2)
                                method_usage_raw2 = regex.sub(r'</span>', '', method_usage_raw).replace("\t", "  ").lstrip().rstrip()
                                ## Some Go params use versioned links, some omit the version (to use latest).
                                ## Standardize on using latest for all cases. This handles parameters and returns:
                                this_method_dict["usage"] = regex.sub(r'/rdk@v[0-9\.]*/', '/rdk/', method_usage_raw2, flags=regex.DOTALL)

                                ## Not possible to link to the specific functions, so we link to the parent resource instead.
                                ## If we are scraping from a local staging instance, replace host and port with upstream link target URL:
                                if self.staging:
                                    this_method_dict["method_link"] = str(interface_url + '#' + interface_name).replace(self.scrape_url, 'https://pkg.go.dev')
                                else:
                                    this_method_dict["method_link"] = interface_url + '#' + interface_name

                                ## Check for code sample for this method.
                                go_code_samples_raw = interface_soup.find_all(
                                    lambda code_sample_tag: code_sample_tag.name == 'p'
                                    and code_sample_tag.text.startswith(method_name)
                                    and code_sample_tag.text.endswith(method_name + ' example:\n'))

                                ## Determine if a code sample is provided for this method:
                                if len(go_code_samples_raw) == 1:

                                    ## Fetch code sample raw text, preserving newlines but stripping all formatting.
                                    ## This string should be suitable for feeding into any python formatter to get proper form:
                                    this_method_dict["code_sample"] = go_code_samples_raw[0].find_next('pre').text.replace("\t", "  ")

                                elif len(go_code_samples_raw) > 1:

                                    ## In case we want to support multiple code samples per method down the line,
                                    ## this is where to process (and: update write_markdown() accordingly to enable looping
                                    ## through possible code sample data objects). For now we just continue to fetch just the
                                    ## first-discovered (i.e., at index [0]):
                                    this_method_dict["code_sample"] = go_code_samples_raw[0].find_next('pre').text.replace("\t", "  ")

                                ## We have finished collecting all data for this method. Write the this_method_dict dictionary
                                ## in its entirety to the go_methods dictionary by type (like 'component'), by resource (like 'arm'),
                                ## using the method_name as key:

                                ## HACK: RDK's own StreamTransformChanges doc comment example uses "for change := range changes",
                                ## but *TransformChangeStream is a plain struct with a Next() method, not a rangeable type, so
                                ## that example does not compile. Override with the Next()/io.EOF loop the type's own doc comment
                                ## describes (rdk services/worldstatestore/world_state_store.go, TransformChangeStream.Next):
                                if resource == "world_state_store" and method_name == "StreamTransformChanges":
                                    this_method_dict["code_sample"] = 'changes, err := myWorldStateStoreService.StreamTransformChanges(ctx, nil)\nif err != nil {\n  logger.Fatal(err)\n}\nfor {\n  change, err := changes.Next()\n  if err == io.EOF {\n    break\n  }\n  if err != nil {\n    logger.Fatal(err)\n  }\n  fmt.Printf("Change: %v\\n", change)\n}\n'

                                ## HACK: RDK's TransformPose doc comment example assigns spatialmath.NewZeroPose without calling it,
                                ## so firstPose is a func, not a Pose, and the example does not compile. Add the call:
                                if resource == "robot" and method_name == "TransformPose" and "code_sample" in this_method_dict:
                                    this_method_dict["code_sample"] = this_method_dict["code_sample"].replace("spatialmath.NewZeroPose\n", "spatialmath.NewZeroPose()\n")

                                ## HACK: RDK's GetPose doc comment example passes gripperName, which it never defines, and starts
                                ## with a stray space. Replace it with the component name as a literal, matching the Python tab:
                                if resource == "robot" and method_name == "GetPose":
                                    this_method_dict["code_sample"] = '// Get the pose of a gripper relative to the world frame\nmyGripperPose, err := machine.GetPose(context.Background(), "my_gripper", referenceframe.World, nil, nil)\n'

                                ## HACK: RDK's TransformPointCloud doc comment example calls it on fsService (a framesystem.Service),
                                ## indexes an empty slice (a runtime panic), and passes World as the source frame. Replace it with
                                ## a point cloud from a camera, transformed from the camera's frame to the world frame:
                                if resource == "robot" and method_name == "TransformPointCloud":
                                    this_method_dict["code_sample"] = 'myCamera, err := camera.FromProvider(machine, "my_camera")\n\n// Get a point cloud in the camera\'s reference frame\npointCloud, err := myCamera.NextPointCloud(context.Background(), nil)\n\n// Transform it from the camera\'s frame to the world frame\ntransformed, err := machine.TransformPointCloud(context.Background(), pointCloud, "my_camera", referenceframe.World)\n'

                                self.go_methods[type][resource][method_name] = this_method_dict

                        ## If this Go interface inherits from another interface, also fetch data for those inherited methods:
                        if '\tresource.' in resource_interface.text:

                            resource_url = f"{self.scrape_url}/go.viam.com/rdk/resource"
                            resource_soup = make_soup(resource_url)
                            if not resource_soup:
                                print(f"DEBUG: No soup for {resource_url}, skipping inherited methods for {resource}")
                                continue

                            ## If the resource being considered inherits from resource.Resource (currently all components and services do,
                            ## and no app or robot interfaces do), then add the three inherited methods manually: Reconfigure(), DoCommand(), Close()
                            if '\tresource.Resource' in resource_interface.text:
                                self.go_methods[type][resource]['Reconfigure'] = {'proto': 'Reconfigure', \
                                    'description': 'Reconfigure must reconfigure the resource atomically and in place. If this cannot be guaranteed, then usage of AlwaysRebuild or TriviallyReconfigurable is permissible.', \
                                    'usage': 'Reconfigure(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, deps <a href="#Dependencies">Dependencies</a>, conf <a href="#Config">Config</a>) <a href="/builtin#error">error</a>', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Reconfigure example:" in code_sample_tag.text)
                                if code_sample:
                                    self.go_methods[type][resource]['Reconfigure']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ")
                                self.go_methods[type][resource]['DoCommand'] = {'proto': 'DoCommand', \
                                    'description': 'DoCommand sends/receives arbitrary data.', \
                                    'usage': 'DoCommand(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, cmd map[<a href="/builtin#string">string</a>]interface{}) (map[<a href="/builtin#string">string</a>]interface{}, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "DoCommand example:" in code_sample_tag.text)
                                if code_sample:
                                    if type == "component":
                                        self.go_methods[type][resource]['DoCommand']['code_sample'] = 'my' + resource.title().replace("_", "")+ ', err := ' + resource + '.FromProvider(machine, "my_' + resource + '")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := my' + resource.title().replace("_", "") + '.DoCommand(context.Background(), command)\n'
                                        if resource == "generic_component":
                                            self.go_methods[type][resource]['DoCommand']['code_sample'] = 'myGenericComponent, err := generic.FromProvider(machine, "my_generic_component")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := myGenericComponent.DoCommand(context.Background(), command)\n'
                                    else:
                                        self.go_methods[type][resource]['DoCommand']['code_sample'] = 'my' + resource.title().replace("_", "")+ 'Svc, err := ' + resource.replace("_","") + '.FromProvider(machine, "my_' + resource + '_svc")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := my' + resource.title().replace("_", "") + 'Svc.DoCommand(context.Background(), command)\n'
                                        if resource == "slam":
                                            self.go_methods[type][resource]['DoCommand']['code_sample'] = 'mySLAMService, err := slam.FromProvider(machine, "my_slam_svc")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := mySLAMService.DoCommand(context.Background(), command)\n'

                                self.go_methods[type][resource]['Status'] = {'proto': 'GetStatus', \
                                    'description': 'Status returns the current status of the resource as a map of key-value pairs.', \
                                    'usage': 'Status(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>) (map[<a href="/builtin#string">string</a>]interface{}, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource'}
                                if type == "component":
                                    self.go_methods[type][resource]['Status']['code_sample'] = 'my' + resource.title().replace("_", "") + ', err := ' + go_resource_overrides.get(resource, resource) + '.FromProvider(machine, "my_' + resource + '")\n\nstatus, err := my' + resource.title().replace("_", "") + '.Status(context.Background())\n'
                                    if resource == "generic_component":
                                        self.go_methods[type][resource]['Status']['code_sample'] = 'myGenericComponent, err := generic.FromProvider(machine, "my_generic_component")\n\nstatus, err := myGenericComponent.Status(context.Background())\n'
                                else:
                                    self.go_methods[type][resource]['Status']['code_sample'] = 'my' + resource.title().replace("_", "") + 'Svc, err := ' + resource.replace("_", "") + '.FromProvider(machine, "my_' + resource + '_svc")\n\nstatus, err := my' + resource.title().replace("_", "") + 'Svc.Status(context.Background())\n'
                                    if resource == "slam":
                                        self.go_methods[type][resource]['Status']['code_sample'] = 'mySLAMService, err := slam.FromProvider(machine, "my_slam_svc")\n\nstatus, err := mySLAMService.Status(context.Background())\n'

                                self.go_methods[type][resource]['Close'] = {'proto': 'Close', \
                                    'description': 'Close must safely shut down the resource and prevent further use. Close must be idempotent. Later reconfiguration may allow a resource to be "open" again.', \
                                    'usage': 'Close(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>) <a href="/builtin#error">error</a>', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Close example:" in code_sample_tag.text)
                                if code_sample:
                                    if type == "component":
                                        self.go_methods[type][resource]['Close']['code_sample'] = 'my' + resource.title().replace("_", "") + ', err := ' + go_resource_overrides.get(resource, resource) + '.FromProvider(machine, "my_' + resource + '")\n\nerr = my' + resource.title().replace("_", "") + '.Close(context.Background())\n'
                                    else:
                                        if resource == "base_remote_control":
                                            self.go_methods[type][resource]['Close']['code_sample'] = 'baseRCService, err := baseremotecontrol.FromProvider(machine, "my_baseRCService_svc")\n\nerr := baseRCService.Close(context.Background())\n'
                                        elif resource == "data_manager":
                                            self.go_methods[type][resource]['Close']['code_sample'] = 'data, err := datamanager.FromProvider(machine, "my_data_manager")\n\nerr := data.Close(context.Background())\n'
                                        elif resource == "navigation":
                                            self.go_methods[type][resource]['Close']['code_sample'] = 'my_nav, err := navigation.FromProvider(machine, "my_nav_svc")\n\nerr := my_nav.Close(context.Background())\n'
                                        elif resource == "mlmodel":
                                            self.go_methods[type][resource]['Close']['code_sample'] = 'my_mlmodel, err := mlmodel.FromProvider(machine, "my_ml_model")\n\nerr := my_mlmodel.Close(context.Background())\n'
                                        else:
                                            self.go_methods[type][resource]['Close']['code_sample'] = 'my' + resource.title().replace("_", "") + 'Svc, err := ' + resource.replace("_", "") + '.FromProvider(machine, "my_' + resource + '_svc")\n\nerr = my' + resource.title().replace("_", "") + 'Svc.Close(context.Background())\n'

                                self.go_methods[type][resource]['Name'] = {'proto': 'Name', \
                                    'description': 'Get the name of the resource.', \
                                    'usage': 'Name() <a href="https://pkg.go.dev/go.viam.com/rdk@v0.89.0/resource#Name">Name</a>', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Name example:" in code_sample_tag.text)
                                if code_sample:
                                    if type == "component":
                                        self.go_methods[type][resource]['Name']['code_sample'] = 'my' + resource.title().replace("_", "") + ', err := ' + go_resource_overrides.get(resource, resource) + '.FromProvider(machine, "my_' + resource + '")\n\nerr = my' + resource.title().replace("_", "") + '.Name()\n'
                                    else:
                                        if resource == "base_remote_control":
                                            self.go_methods[type][resource]['Name']['code_sample'] = 'baseRCService, err := baseremotecontrol.FromProvider(machine, "my_baseRCService_svc")\n\nerr := baseRCService.Name()\n'
                                        elif resource == "data_manager":
                                            self.go_methods[type][resource]['Name']['code_sample'] = 'data, err := datamanager.FromProvider(machine, "my_data_manager")\n\nerr := data.Name()\n'
                                        elif resource == "navigation":
                                            self.go_methods[type][resource]['Name']['code_sample'] = 'my_nav, err := navigation.FromProvider(machine, "my_nav_svc")\n\nerr := my_nav.Name()\n'
                                        elif resource == "mlmodel":
                                            self.go_methods[type][resource]['Name']['code_sample'] = 'my_mlmodel, err := mlmodel.FromProvider(machine, "my_ml_model")\n\nerr := my_mlmodel.Name()\n'
                                        else:
                                            self.go_methods[type][resource]['Name']['code_sample'] = 'my' + resource.title().replace("_", "") + 'Svc, err := ' + resource.replace("_", "") + '.FromProvider(machine, "my_' + resource + '_svc")\n\nerr = my' + resource.title().replace("_", "") + 'Svc.Name()\n'

                            ## Similarly, if the resource being considered inherits from resource.Actuator (Servo, for example),
                            ## then add the two inherited methods manually: IsMoving() and Stop():
                            if '\tresource.Actuator' in resource_interface.text:
                                ## The upstream resource.Actuator IsMoving and Stop examples use an arm. Like DoCommand,
                                ## build a per-resource example so each page shows its own component:
                                actuator_var = 'my' + resource.title().replace("_", "")
                                actuator_from_provider = actuator_var + ', err := ' + go_resource_overrides.get(resource, resource) + '.FromProvider(machine, "my_' + resource + '")\n\n'
                                actuator_name = resource.replace("_", " ")
                                self.go_methods[type][resource]['IsMoving'] = {'proto': 'IsMoving', \
                                    'description': 'IsMoving returns whether the resource is moving or not', \
                                    'usage': 'IsMoving(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>) (<a href="/builtin#bool">bool</a>, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Actuator'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "IsMoving example:" in code_sample_tag.text)
                                if code_sample:
                                    if type == "component":
                                        self.go_methods[type][resource]['IsMoving']['code_sample'] = actuator_from_provider + '// Log if the ' + actuator_name + ' is currently moving.\nisMoving, err := ' + actuator_var + '.IsMoving(context.Background())\nlogger.Info(isMoving)\n'
                                    else:
                                        self.go_methods[type][resource]['IsMoving']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ")
                                self.go_methods[type][resource]['Stop'] = {'proto': 'Stop', \
                                    'description': 'Stop stops all movement for the resource', \
                                    'usage': 'Stop(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, extra map[<a href="/builtin#string">string</a>]interface{}) <a href="/builtin#error">error</a>', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Actuator'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Stop example:" in code_sample_tag.text)
                                if code_sample:
                                    if type == "component":
                                        self.go_methods[type][resource]['Stop']['code_sample'] = actuator_from_provider + '// Stop all motion of the ' + actuator_name + '.\nerr = ' + actuator_var + '.Stop(context.Background(), nil)\n'
                                    else:
                                        self.go_methods[type][resource]['Stop']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ")

                            ## Similarly, if the resource being considered inherits from resource.Shaped (Base, for example),
                            ## then add the one inherited method manually: Geometries():
                            if '\tresource.Shaped' in resource_interface.text:
                                self.go_methods[type][resource]['Geometries'] = {'proto': 'GetGeometries', \
                                    'description': 'Geometries returns the list of geometries associated with the resource, in any order. The poses of the geometries reflect their current location relative to the frame of the resource.', \
                                    'usage': 'Geometries(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, extra map[<a href="/builtin#string">string</a>]interface{}) (<a href="/go.viam.com/rdk/spatialmath#Geometry">[]spatialmath.Geometry</a>, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Shaped'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Geometries example:" in code_sample_tag.text)
                                if code_sample:
                                    self.go_methods[type][resource]['Geometries']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ").replace('myArm', 'my{}'.format(resource.title().replace('_', ''))).replace('my_arm', 'my_{}'.format(resource)).replace('arm', resource)

                            ## Get3DModels lives on resource.Modeled3D. The arm interface embeds it, so every arm has the
                            ## method. Base, camera, gantry, generic, and gripper don't embed it: an implementation opts in by
                            ## implementing resource.Modeled3D, and callers check for it with a type assertion (rdk#6902).
                            ## Neither case is declared inline on the resource's own interface, so add it manually.
                            ## The other components with a Get3DModels proto don't serve it in viam-server, so they are left out.
                            modeled3d_embedded = '\tresource.Modeled3D' in resource_interface.text
                            if type == "component" and (modeled3d_embedded or resource in go_modeled3d_optional):
                                modeled_var = 'my' + resource.title().replace("_", "")
                                modeled_pkg = go_resource_overrides.get(resource, resource)
                                modeled_from_provider = modeled_var + ', err := ' + modeled_pkg + '.FromProvider(machine, "my_' + resource + '")\n\n'
                                self.go_methods[type][resource]['Get3DModels'] = {'proto': 'Get3DModels', \
                                    'description': 'Get3DModels returns the 3D models of the resource keyed by link or part name.', \
                                    'usage': 'Get3DModels(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, extra map[<a href="/builtin#string">string</a>]interface{}) (map[<a href="/builtin#string">string</a>]*<a href="/go.viam.com/api/common/v1#Mesh">commonpb.Mesh</a>, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Modeled3D'}
                                if modeled3d_embedded:
                                    self.go_methods[type][resource]['Get3DModels']['code_sample'] = modeled_from_provider + '// Get the ' + resource.replace("_", " ") + '\'s 3D models.\nmodels, err := ' + modeled_var + '.Get3DModels(context.Background(), nil)\n'
                                else:
                                    self.go_methods[type][resource]['Get3DModels']['code_sample'] = modeled_from_provider + '// Get3DModels is optional: check that the ' + resource.replace("_", " ") + ' implements resource.Modeled3D.\nif modeled, ok := ' + modeled_var + '.(resource.Modeled3D); ok {\n  models, err := modeled.Get3DModels(context.Background(), nil)\n}\n'

                            ## Similarly, if the resource being considered inherits from resource.Sensor (Movement Sensor, for example),
                            ## then add the one inherited method manually: Readings():
                            if '\tresource.Sensor' in resource_interface.text:
                                self.go_methods[type][resource]['Readings'] = {'proto': 'GetReadings', \
                                    'description': 'Readings return data specific to the type of sensor and can be of any type.', \
                                    'usage': 'Readings(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, extra map[<a href="/builtin#string">string</a>]interface{}) (map[<a href="/builtin#string">string</a>]interface{}, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Sensor'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Readings example:" in code_sample_tag.text)
                                if code_sample:
                                    self.go_methods[type][resource]['Readings']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ")

                            ## Similarly, if the resource being considered inherits from framesystem.InputEnabled (Arm, for example),
                            ## then add its three inherited methods manually: Kinematics(), CurrentInputs(), and GoToInputs().
                            ## These are documented on the framesystem.InputEnabled interface page, not the resource's own
                            ## pkg.go.dev page, so the inline method scraper above does not find them.
                            if '\tframesystem.InputEnabled' in resource_interface.text:
                                self.go_methods[type][resource]['Kinematics'] = {'proto': 'GetKinematics', \
                                    'description': 'Kinematics returns the kinematics model of the resource.', \
                                    'usage': 'Kinematics(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, extra map[<a href="/builtin#string">string</a>]interface{}) (<a href="/go.viam.com/rdk/referenceframe#Model">referenceframe.Model</a>, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/robot/framesystem#InputEnabled'}
                                code_sample = resource_soup.find_all(lambda code_sample_tag: code_sample_tag.name == 'p' and "Kinematics example:" in code_sample_tag.text)
                                if code_sample:
                                    self.go_methods[type][resource]['Kinematics']['code_sample'] = code_sample[0].find_next('pre').text.replace("\t", "  ")
                                self.go_methods[type][resource]['CurrentInputs'] = {'proto': 'GetCurrentInputs', \
                                    'description': 'CurrentInputs returns the current inputs of the resource.', \
                                    'usage': 'CurrentInputs(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>) (<a href="/go.viam.com/rdk/referenceframe#Input">[]referenceframe.Input</a>, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/robot/framesystem#InputEnabled'}
                                self.go_methods[type][resource]['GoToInputs'] = {'proto': 'GoToInputs', \
                                    'description': 'GoToInputs moves the resource to the specified inputs, in order.', \
                                    'usage': 'GoToInputs(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, inputSteps ...<a href="/go.viam.com/rdk/referenceframe#Input">[]referenceframe.Input</a>) <a href="/builtin#error">error</a>', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/robot/framesystem#InputEnabled'}

                ## For SLAM service only, additionally fetch data for two helper methods defined outside of the resource's interface:
                if resource == 'slam':

                    ## Fetch PointCloudMapFull:
                    pointcloudmapfull_method_raw = soup.find_all(
                        lambda tag: tag.name == 'div'
                        and tag.get('class') == ['Documentation-declaration']
                        and "PointCloudMapFull" in tag.pre.text)

                    self.go_methods[type][resource]['PointCloudMapFull'] = {}
                    self.go_methods[type][resource]['PointCloudMapFull']['proto'] = 'PointCloudMapFull'
                    self.go_methods[type][resource]['PointCloudMapFull']['description'] = pointcloudmapfull_method_raw[0].pre.find_next('p').text
                    self.go_methods[type][resource]['PointCloudMapFull']['usage'] = str(pointcloudmapfull_method_raw[0].pre).removeprefix('<pre>func ').removesuffix('</pre>')
                    self.go_methods[type][resource]['PointCloudMapFull']['method_link'] = 'https://pkg.go.dev/go.viam.com/rdk/services/slam#PointCloudMapFull'

                    ## Fetch InternalStateFull:
                    internalstatefull_method_raw = soup.find_all(
                        lambda tag: tag.name == 'div'
                        and tag.get('class') == ['Documentation-declaration']
                        and "InternalStateFull" in tag.pre.text)

                    self.go_methods[type][resource]['InternalStateFull'] = {}
                    self.go_methods[type][resource]['InternalStateFull']['proto'] = 'InternalStateFull'
                    self.go_methods[type][resource]['InternalStateFull']['description'] = internalstatefull_method_raw[0].pre.find_next('p').text
                    self.go_methods[type][resource]['InternalStateFull']['usage'] = str(internalstatefull_method_raw[0].pre).removeprefix('<pre>func ').removesuffix('</pre>')
                    self.go_methods[type][resource]['InternalStateFull']['method_link'] = 'https://pkg.go.dev/go.viam.com/rdk/services/slam#InternalStateFull'


            ## Assemble workaround data object for DoCommand for Go generic component and service.
            ## Using code sample and method_link from resource.Resource, because these cannot be found
            ## in Go docs for these resources:
            elif resource == "generic_component" or resource == "generic_service":

                self.go_methods[type][resource]['DoCommand'] = {}
                self.go_methods[type][resource]['DoCommand'] = {'proto': 'DoCommand', \
                                    'description': 'DoCommand sends/receives arbitrary data.', \
                                    'usage': 'DoCommand(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>, cmd map[<a href="/builtin#string">string</a>]interface{}) (map[<a href="/builtin#string">string</a>]interface{}, <a href="/builtin#error">error</a>)', \
                                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource', \
                                    'code_sample': 'my' + resource.title().replace("_", "") + ', err := generic.FromProvider(machine, "my_' + resource.lower() + '")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := my' + resource.title().replace("_", "") + '.DoCommand(context.Background(), command)\n'}

                self.go_methods[type][resource]['Name'] = {'proto': 'Name', \
                    'description': 'Get the name of the resource.', \
                    'usage': 'Name() <a href="https://pkg.go.dev/go.viam.com/rdk@v0.89.0/resource#Name">Name</a>', \
                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource', \
                    'code_sample': 'my' + resource.title().replace("_", "") + ', err := generic.FromProvider(machine, "my_' + resource.lower() + '")\n\nerr = my' + resource.title().replace("_", "") + '.Name()\n'}

                self.go_methods[type][resource]['Status'] = {'proto': 'GetStatus', \
                    'description': 'Status returns the current status of the resource as a map of key-value pairs.', \
                    'usage': 'Status(ctx <a href="/context">context</a>.<a href="/context#Context">Context</a>) (map[<a href="/builtin#string">string</a>]interface{}, <a href="/builtin#error">error</a>)', \
                    'method_link': 'https://pkg.go.dev/go.viam.com/rdk/resource#Resource', \
                    'code_sample': 'my' + resource.title().replace("_", "") + ', err := generic.FromProvider(machine, "my_' + resource.lower() + '")\n\nstatus, err := my' + resource.title().replace("_", "") + '.Status(context.Background())\n'}

                if resource == "generic_service":
                    self.go_methods[type][resource]['DoCommand']['code_sample'] = 'myGenericService, err := generic.FromProvider(machine, "my_generic_service")\n\ncommand := map[string]interface{}{"cmd": "test", "data1": 500}\nresult, err := myGenericService.DoCommand(context.Background(), command)\n'
                    self.go_methods[type][resource]['Status']['code_sample'] = 'myGenericService, err := generic.FromProvider(machine, "my_generic_service")\n\nstatus, err := myGenericService.Status(context.Background())\n'

            elif type == "app":
                soup = make_soup(url)
                if not soup:
                    print(f"DEBUG: No soup for {url}, skipping app methods")
                    continue

                ## Get a raw dump of all go app methods:
                go_methods_raw = soup.find_all(
                    lambda tag: tag.name == 'div'
                    and tag.get('class') == ['Documentation-typeMethod']
                    and tag.pre.text.startswith('func ('))

                for method in go_methods_raw:
                    this_method_dict = {}
                    method_name = method.find('a', class_='Documentation-source').text
                    id_link_tag = method.find('a', class_='Documentation-idLink')
                    if id_link_tag:
                        method_link = id_link_tag['href']
                    else:
                        # pkg.go.dev wraps deprecated methods in <details>/<summary> and
                        # omits the Documentation-idLink permalink anchor for them, but the
                        # heading id (e.g. "DataClient.TabularDataByFilter") is still present
                        # and matches the anchor idLink would otherwise have pointed to.
                        header_tag = method.find(attrs={"data-kind": "method"})
                        method_link = url + '#' + header_tag['id']

                    # Get all text after the Documentation-declaration div
                    declaration_div = method.find('div', class_='Documentation-declaration')
                    if declaration_div:
                        # Find all p elements that come after the declaration div
                        description_elements = declaration_div.find_next_siblings('p')
                        method_description = " ".join([elem.get_text().strip() for elem in description_elements])

                        # Extract the method usage/signature from the pre tag
                        pre_tag = declaration_div.find('pre')
                        if pre_tag:
                            # Convert the pre tag to string to preserve HTML links
                            usage_html = str(pre_tag)
                            # Remove the <pre> and </pre> tags
                            usage_html = usage_html.replace('<pre>', '').replace('</pre>', '')
                            # Remove "func " prefix if it exists
                            if usage_html.startswith('func '):
                                usage_html = usage_html[5:]  # Remove "func " (5 characters)

                            # Remove the receiver part (everything between first ( and first ))
                            if usage_html.startswith('('):
                                # Find the closing parenthesis of the receiver
                                paren_count = 0
                                end_pos = 0
                                for i, char in enumerate(usage_html):
                                    if char == '(':
                                        paren_count += 1
                                    elif char == ')':
                                        paren_count -= 1
                                        if paren_count == 0:
                                            end_pos = i
                                            break

                                if end_pos > 0:
                                    # Remove the receiver and any leading whitespace
                                    usage_html = usage_html[end_pos + 1:].lstrip()

                            method_usage = usage_html
                        else:
                            method_usage = ""
                    else:
                        method_description = ""
                        method_usage = ""

                    resource_override = resource

                    method_code_sample = method.find('pre', recursive=False)

                    ## Look up method_name in proto_map file, and return matching resource:
                    with open(self.proto_map_file, 'r') as f:
                        for row in f:
                            if not row.startswith('#') and not row == "\n":
                                row_items = row.split(',')
                                if row_items[1] == method_name:
                                    resource_override = row_items[0]

                    this_method_dict = {
                        "proto": method_name,
                        "usage": method_usage,
                        "description": method_description,
                        "method_link": method_link,
                        # "usage": ""
                    }

                    if method_code_sample:
                        this_method_dict["code_sample"] = method_code_sample.text

                    if resource_override not in self.go_methods[type]:
                        self.go_methods[type][resource_override] = {}
                    if method_name in go_ignore_app_apis:
                        continue
                    self.go_methods[type][resource_override][method_name] = this_method_dict

        return self.go_methods

