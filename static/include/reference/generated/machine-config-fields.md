## Fields many blocks accept

These fields mean the same thing in every block that accepts them.

### `disabled`

Shape: `boolean`. Accepted by: `components`, `services`, `modules`, `remotes`, `packages`, `fragments`, `jobs`, `triggers`, `maintenance`, `processes`.

When `true`, the entry stays in the saved config but Viam leaves it out of what the machine receives, or for a trigger, stops it firing. [Details](/cli/reference/#resource).

### `log_configuration`

Shape: `{level} or null`. Accepted by: `components`, `services`, `jobs`.

Log level for this entry's own logger, as `{"level": "debug"}`, using `debug`, `info`, `warn`, or `error`. [Details](/reference/viam-server/#logging).

### `name`

Shape: `string`. Accepted by: `components`, `services`, `modules`, `remotes`, `packages`, `jobs`, `triggers`, `processes`.

The entry's name, which your code and other config entries use to refer to it; component and service names must be unique across the machine. [Details](/hardware/configure-hardware/#resource-names).

### `notes`

Shape: `string`. Accepted by: `components`, `services`, `modules`, `remotes`, `packages`, `jobs`, `triggers`, `access_policy`, `processes`.

Free-text notes shown on this entry in the Viam app's **CONFIGURE** tab; `viam-server` ignores them.

### `ui_folder`

Shape: `{name}`. Accepted by: `components`, `services`, `modules`, `remotes`, `packages`, `fragments`, `jobs`, `triggers`, `processes`.

Groups this entry under a named folder in the Viam app's resource sidebar, as `{"name": "<folder>"}`; display only, `viam-server` ignores it. [Details](/motion-planning/obstacles/configure-workspace-obstacles/#4-group-obstacles-in-the-sidebar).

## Top-level keys

A machine part's config is a JSON object with these keys. Blocks with fields are described in their own sections.

- `cloud` (`object`): See [Cloud connection](#cloud).
- `modules` (`array of object`): See [Modules](#modules).
- `remotes` (`array of object`): See [Remotes](#remotes).
- `components` (`array of object`): See [Components](#components).
- `processes` (`array of object`; deprecated): See [Processes](#processes).
- `services` (`array of object`): See [Services](#services).
- `packages` (`array of object`): See [Packages](#packages).
- `network` (`object`): See [Network](#network).
- `auth` (`object`): See [Authentication](#auth).
- `debug` (`boolean`): When `true`, turns on debug-level logs for the whole machine, overriding `log` patterns and resource `log_configuration` levels. [Details](/reference/viam-server/#debugging).
- `enable_web_profile` (`boolean`): When `true`, `viam-server` serves pprof profiling endpoints for CPU, memory, goroutine, and execution-trace analysis. [Details](/monitor/troubleshoot/#debug-endpoints).
- `log` (`array of {pattern, level}`): See [Log levels](#log).
- `revision` (`string`; set by Viam, don't edit): Identifier of the config version the Viam app sent, which `viam-server` reports in machine status to show which config it applied. [Details](/fleet/manage-versions/#check-that-machines-picked-up-a-config-change).
- `maintenance` (`object`): See [Maintenance window](#maintenance).
- `disable_log_deduplication` (`boolean`): When `true`, `viam-server` stops collapsing repeated noisy log messages. [Details](/reference/viam-server/#disable-log-deduplication).
- `jobs` (`array of object`): See [Jobs](#jobs).
- `tracing` (`object`): See [Tracing](#tracing).
- `access_policy` (`object`; not read by `viam-server`): See [Access policy](#access_policy).
- `agent` (`object`; not read by `viam-server`): See [viam-agent settings](#agent).
- `billing` (`object`; not read by `viam-server`): See [Billing](#billing).
- `fragments` (`array of string or object`; not read by `viam-server`): See [Fragment imports](#fragments).
- `triggers` (`array of object`; not read by `viam-server`): See [Triggers](#triggers).
- `fragment_mods` (`array of object`; not read by `viam-server`): See [Fragment overrides](#fragment_mods).

## Components (`components`) {#components}

Each entry configures one hardware component, such as an arm, camera, or motor, with the model that drives it. [Details](/hardware/machine-configuration/#configuration-blocks).

Each entry in `components` accepts:

- `api` (`string`): The component API, as `rdk:component:<type>`, for example `rdk:component:arm`; for a composite model, any one of the APIs it serves. [Details](/hardware/machine-configuration/#configuration-blocks).
- `model` (`string`): The implementation, as `namespace:family:name`, for example `viam:ufactory:xArm6`; a bare name such as `gpio` means `rdk:builtin:gpio`. [Details](/hardware/machine-configuration/#configuration-blocks).
- `attributes` (`object`): Model-specific settings; the keys depend entirely on `model`, so check that model's reference page or registry page. [Details](/reference/components/).
- `frame` (`{parent, translation, orientation, geometry}`): Places the component in the frame system, with a `parent` frame, `translation` in mm, `orientation`, and optional `geometry`. [Details](/motion-planning/frame-system/overview/).
- `depends_on` (`array of string`): Names of other resources this one needs, which `viam-server` builds first; not needed when `attributes` already reference them. [Details](/hardware/configure-hardware/#4-set-up-dependencies-if-needed).
- `service_configs` (`array of object`): Per-resource settings for a service, as `{type, attributes}` objects, most often `data_manager` capture methods for this component. [Details](/data/reference/#data-capture-method-attributes).

Also accepts the shared fields [`name`](#name) (required), [`notes`](#notes), [`disabled`](#disabled), [`log_configuration`](#log_configuration), [`ui_folder`](#ui_folder).

### Legacy form of `api` (components)

- `namespace` (`string`; legacy form): Older form of the namespace part of `api`, for example `rdk`; use `api` instead. [Details](/hardware/machine-configuration/#configuration-blocks).
- `type` (`string`; legacy form): Older form of the type part of `api`, for example `arm`; use `api` instead. [Details](/hardware/machine-configuration/#configuration-blocks).

## Services (`services`) {#services}

Each entry configures one service, such as motion, vision, or data management, with the model that implements it. [Details](/reference/services/).

Each entry in `services` accepts:

- `api` (`string`): The service API, as `rdk:service:<type>`, for example `rdk:service:motion`; for a composite model, any one of the APIs it serves. [Details](/hardware/machine-configuration/#configuration-blocks).
- `model` (`string`): The implementation, as `namespace:family:name`; built-in services use `rdk:builtin:builtin`, and a bare name such as `builtin` expands to that. [Details](/hardware/machine-configuration/#configuration-blocks).
- `attributes` (`object`): Model-specific settings; the keys depend entirely on `model`, so check that service's reference page or registry page. [Details](/reference/services/).
- `frame` (`{parent, translation, orientation, geometry}`): Places the service in the frame system, in the same form as a component `frame`. [Details](/motion-planning/frame-system/overview/).
- `depends_on` (`array of string`): Names of other resources this service needs, which `viam-server` builds first; not needed when `attributes` already reference them. [Details](/hardware/configure-hardware/#4-set-up-dependencies-if-needed).
- `service_configs` (`array of object`): Per-resource settings for another service, as `{type, attributes}` objects, most often `data_manager` capture methods for this service. [Details](/data/reference/#data-capture-method-attributes).

Also accepts the shared fields [`name`](#name) (required), [`notes`](#notes), [`disabled`](#disabled), [`log_configuration`](#log_configuration), [`ui_folder`](#ui_folder).

### Legacy form of `api` (services)

- `namespace` (`string`; legacy form): Older form of the namespace part of `api`, for example `rdk`; use `api` instead. [Details](/hardware/machine-configuration/#configuration-blocks).
- `type` (`string`; legacy form): Older form of the type part of `api`, for example `motion`; use `api` instead. [Details](/hardware/machine-configuration/#configuration-blocks).

## Modules (`modules`) {#modules}

Modules that `viam-server` runs as child processes to provide models not built into `viam-server`, from the Viam registry or from a local executable. [Details](/hardware/machine-configuration/#modules-section).

Each entry in `modules` accepts:

- `type` (`"registry" or "local"`; required): Where the module comes from, `registry` for a module from the Viam registry or `local` for an executable already on the machine. [Details](/hardware/machine-configuration/#modules-section).
- `module_id` (`string`): Registry ID of a `registry` module, in the form `namespace:module-name`; required for `registry` modules. [Details](/hardware/machine-configuration/#modules-section).
- `version` (`string`; not read by `viam-server`): Registry version to run, `latest`, `latest-with-prerelease`, an exact version like `1.2.3`, a major pin like `^1`, or a minor pin like `~1.2`; required for `registry` modules. [Details](/build-modules/manage-modules/#pin-a-module-to-a-specific-version).
- `log_level` (`string`): Log level passed to the module process as `--log-level`, for example `debug`; how the module applies it depends on its SDK (Go modules treat anything other than `debug` as `info`). [Details](/reference/viam-server/#logging).
- `executable_path` (`string`): Path on the machine to the executable of a `local` module.
- `env` (`object`): Extra environment variables for the module process, as an object of string names to string values; they overwrite existing variables of the same name. [Details](/build-modules/module-reference/#environment-variables).
- `tcp_mode` (`boolean`): When `true`, the module talks to `viam-server` over TCP instead of a Unix domain socket. [Details](/build-modules/module-reference/#communication).
- `first_run_timeout` (`string (duration)`): Time limit for the module's `first_run` setup script, as a Go duration string such as `30m`. [Details](/build-modules/module-reference/#first-run-scripts).
- `status` (`{error}`; set by Viam, don't edit): Error the Viam app writes when it can't resolve the module configuration; `viam-server` reports it as the module's configuration error.

Also accepts the shared fields [`name`](#name) (required), [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

### Hot reload fields

The CLI writes these while you develop a module with `viam module reload` or `viam module reload-local`, and the MCP server writes `reload_enabled` and `reload_time` when it deploys an inline module.

- `reload_path` (`string`; not read by `viam-server`): Path on the machine to a hot-reload build of the module's entrypoint, set by `viam module reload-local`; runs in place of the registry version while `reload_enabled` is `true`. [Details](/build-modules/deploy-a-module/#hot-reload-onto-one-machine).
- `reload_enabled` (`boolean`; not read by `viam-server`): When `true`, the machine runs the hot-reload build from `reload_path`, or the cloud build from `viam module reload`, instead of the configured registry version. [Details](/build-modules/deploy-a-module/#hot-reload-onto-one-machine).
- `reload_user` (`string`; not read by `viam-server`): Email of the user who last hot-reloaded the module, or `key-<key-id>` when the CLI is logged in with an API key; set by `viam module reload` or `reload-local`. [Details](/build-modules/deploy-a-module/#hot-reload-onto-one-machine).
- `reload_time` (`string`; not read by `viam-server`): RFC 3339 timestamp of the last hot reload, set by the CLI; with no `reload_path`, it identifies which cloud reload build to download. [Details](/build-modules/deploy-a-module/#hot-reload-onto-one-machine).
- `reload_annotation` (`string`; not read by `viam-server`): Note describing the purpose of the hot-reload build, from the `--annotation` flag of `viam module reload`. [Details](/build-modules/module-reference/#development-loop).

## Remotes (`remotes`) {#remotes}

Other machines this machine connects to so it can use their resources as its own. [Details](/hardware/multi-machine/add-a-remote-part/).

Each entry in `remotes` accepts:

- `address` (`string`): Network address of the remote machine part, as shown in its connection info, for example `<part>.<id>.viam.cloud:8080`. [Details](/hardware/multi-machine/add-a-remote-part/#1-get-the-remotes-connection-info).
- `prefix` (`string`): String prepended, with no separator, to the name of every resource from this remote, to avoid name collisions. [Details](/hardware/multi-machine/add-a-remote-part/#3-optional-set-a-prefix).
- `insecure` (`boolean`): When `true`, `viam-server` connects to the remote without TLS.
- `auth` (`{credentials, entity}`): Credentials for the remote, `credentials` with `type` such as `api-key` and secret `payload`, plus `entity`, the API key ID. [Details](/hardware/multi-machine/add-a-remote-part/#1-get-the-remotes-connection-info).
- `frame` (`{parent, translation, orientation, geometry}`): Where the remote's frame tree attaches in this machine's frame system, with `parent` and an optional offset; if omitted, the remote's resources aren't added to this machine's frame system. [Details](/hardware/multi-machine/cross-machine-frames/#what-the-remotes-frame-field-does).
- `service_configs` (`array of object`): Service settings, such as data capture, for resources on the remote; each entry has a `type` such as `data_manager` and `attributes`. [Details](/data/reference/#data-capture-method-attributes).

Also accepts the shared fields [`name`](#name) (required), [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

### Connection checks

- `connection_check_interval` (`string`): How often `viam-server` checks its connection to the remote, as a Go duration string such as `10s`.
- `reconnect_interval` (`string`): How often `viam-server` tries to reconnect to the remote after losing the connection, as a Go duration string such as `5s`.

### Viam-managed and legacy remote fields

- `managed_by` (`string`; set by Viam, don't edit): Set by the Viam cloud on the remotes it generates to connect sub-parts; `viam-server` doesn't act on it.
- `forward_caller` (`boolean`; set by Viam, don't edit): Set by the Viam app on each config fetch when this machine's API key has only the **Member** role on the remote; the machine then passes along the original caller with calls it forwards there. [Details](/organization/fine-grained-permissions/#machines-with-remotes).
- `secret` (`string`; legacy form): Older form of remote authentication, a location secret that `viam-server` uses as the remote's credentials in place of `auth`.

## Packages (`packages`) {#packages}

Registry packages, such as ML models, that `viam-server` downloads to the machine so resources can reference their files. [Details](/train/deploy-a-model/#deploy-the-model).

Each entry in `packages` accepts:

- `name` (`string`; required): Local name for the package, unique on the machine; resources reference the downloaded files as `${packages.<type>.<name>}`. [Details](/vision/configure/#2-configure-the-ml-model-service).
- `package` (`string`; required): Registry ID of the package, in the form `<org-id>/<package-name>`. [Details](/vision/configure/#2-configure-the-ml-model-service).
- `version` (`string`): Package version to download, `latest` or a specific version name such as `2026-04-10T12-00-00`. [Details](/train/deploy-a-model/#choose-a-model-version).
- `type` (`string`; required): Package type, one of `ml_model`, `module`, `slam_map`, or `archive`; also the `<type>` segment of the `${packages.<type>.<name>}` placeholder.
- `status` (`{error}`; set by Viam, don't edit): Error the Viam app writes when it can't resolve the package configuration; `viam-server` reports it as the package's configuration error.

Also accepts the shared fields [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

## Fragment imports (`fragments`) {#fragments}

Each entry imports a fragment, a reusable block of configuration that the Viam cloud merges into this machine's configuration. [Details](/fleet/reuse-configuration/).

Each entry in `fragments` accepts:

- `id` (`string`; required; not read by `viam-server`): ID of the fragment to import. [Details](/fleet/reuse-configuration/#json-reference-fragment-imports).
- `version` (`string`; not read by `viam-server`): Fragment revision number or tag name to pin this machine to; omit it to track the fragment's latest revision. [Details](/fleet/reuse-configuration/#pin-a-machine-to-a-tag-or-revision).
- `variables` (`object`; not read by `viam-server`): Map of variable names to values for the fragment's `$variable` placeholders on this machine. [Details](/fleet/reuse-configuration/#customize-fragments-with-variables).
- `prefix` (`string`; not read by `viam-server`): String prepended, with a hyphen, to the name of every resource from this fragment (`<prefix>-<name>`), used to avoid name collisions or import a fragment twice. [Details](/fleet/reuse-configuration/#avoid-resource-name-conflicts-with-a-prefix).
- `disabled` (`boolean`; not read by `viam-server`): When `true`, keeps the fragment import in the configuration but skips loading all of its resources. [Details](/fleet/reuse-configuration/#temporarily-disable-a-fragment).

Also accepts the shared fields [`ui_folder`](#ui_folder).

## Fragment overrides (`fragment_mods`) {#fragment_mods}

Each entry changes or removes specific fields of an imported fragment's configuration on this machine only, without editing the fragment. [Details](/fleet/reuse-configuration/#override-specific-settings).

Each entry in `fragment_mods` accepts:

- `fragment_id` (`string`; required; not read by `viam-server`): ID of the imported fragment these overrides apply to. [Details](/fleet/reuse-configuration/#override-specific-settings).
- `mods` (`array of object`; required; not read by `viam-server`): Array of MongoDB-style update operations, each `{"$set": {...}}` or `{"$unset": {...}}` keyed by paths like `components.motor1.attributes.max_rpm`. [Details](/fleet/reuse-configuration/#override-specific-settings).
- `prefix` (`string`; not read by `viam-server`): The `prefix` of the fragment import these overrides belong to, distinguishing imports when the same fragment is imported more than once. [Details](/fleet/reuse-configuration/#avoid-resource-name-conflicts-with-a-prefix).

## Jobs (`jobs`) {#jobs}

Each entry schedules `viam-server` to call one method on one of the machine's resources at an interval, on a cron schedule, or continuously. [Details](/fleet/schedule-jobs/).

Each entry in `jobs` accepts:

- `schedule` (`string`): When the job runs, as a 5-field or 6-field cron expression, a Go duration string such as `"5m"`, or `"continuous"`. [Details](/fleet/schedule-jobs/#configure-the-schedule).
- `resource` (`string`): Name of the component or service whose method the job calls. [Details](/fleet/schedule-jobs/#configure-the-action).
- `method` (`string`): Name of the API method to call on the resource, such as `GetReadings` or `DoCommand`. [Details](/fleet/schedule-jobs/#configure-the-action).
- `command` (`object`): JSON object passed as the argument to `DoCommand`; ignored for other methods. [Details](/fleet/schedule-jobs/#configure-the-action).
- `log_configuration` (`{level} or null`): Minimum log level for this job's output, set as `level` to `debug`, `info`, `warn`, or `error`. [Details](/fleet/schedule-jobs/#configure-logging).

Also accepts the shared fields [`name`](#name) (required), [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

## Triggers (`triggers`) {#triggers}

Each entry tells the Viam cloud to send a webhook, email, or push notification when a machine event occurs, such as data syncing or the part going offline. [Details](/reference/triggers/).

Each entry in `triggers` accepts:

- `event` (`{type, data_ingested, conditional, log_levels}`; not read by `viam-server`): The event to fire on, with `type` such as `part_online`, `part_offline`, `part_data_ingested`, `conditional_data_ingested`, or `conditional_logs_ingested`, plus type-specific settings. [Details](/reference/triggers/#trigger-attributes).
- `notifications` (`array of object`; not read by `viam-server`): Array of notification targets, each with a `type` of `webhook`, `email`, or `push` and a `value` such as a URL or email address. [Details](/reference/triggers/#trigger-attributes).

Also accepts the shared fields [`name`](#name), [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

## Access policy (`access_policy`) {#access_policy}

Grants that limit which API methods users and API keys with the **Member** role can call on which resources of the machine. [Details](/organization/fine-grained-permissions/#define-an-access-policy).

The `access_policy` object accepts:

- `grants` (`array of {name, subjects, basic_connection, permissions, notes}`; not read by `viam-server`): List of grants, each giving `subjects` permission to call `allowed_methods` on `resources`. [Details](/organization/fine-grained-permissions/#define-an-access-policy).
- `notes` (`string`; not read by `viam-server`): Free text about the policy as a whole; ignored when the policy is compiled. [Details](/organization/fine-grained-permissions/#define-an-access-policy).
- `allow_legacy_location_secret` (`boolean`; not read by `viam-server`): When `true`, clients that connect with the location secret get the same access as the machine owners, whatever the grants say. [Details](/organization/fine-grained-permissions/#define-an-access-policy).

## Network (`network`) {#network}

Settings for the web server that `viam-server` hosts, including its listen address, TLS, client sessions, and ports allowed for tunneling. [Details](/fleet/system-settings/).

The `network` object accepts:

- `bind_address` (`string`): Host and port the web server listens on, in `host:port` form, such as `0.0.0.0:8081`. [Details](/fleet/system-settings/#configure-bind-address-and-port).
- `sessions` (`{heartbeat_window}`): Session settings; `heartbeat_window` is a Go duration string for how long `viam-server` waits for a client heartbeat before ending its session. [Details](/reference/apis/sessions/#manage-sessions-with-the-session-management-api).
- `fqdn` (`string`): Name the web server uses to identify itself for authentication and signaling; on cloud-managed machines, `cloud.fqdn` replaces it.
- `tls_cert_file` (`string`): Path to a TLS certificate file the web server uses for secure connections; set together with `tls_key_file`.
- `tls_key_file` (`string`): Path to the private key file for `tls_cert_file`; set together with `tls_cert_file`.
- `no_tls` (`boolean`): When `true`, the web server runs without TLS; use only for development or isolated networks. [Details](/fleet/system-settings/#disable-tls).
- `traffic_tunnel_endpoints` (`array of object`): Ports that clients may tunnel to through `viam machines part tunnel`, each with a `port` and an optional `connection_timeout` Go duration string. [Details](/fleet/system-settings/#configure-networking-settings-for-tunneling).

## Authentication (`auth`) {#auth}

Controls how clients authenticate to `viam-server` and which methods each caller can invoke. [Details](/organization/fine-grained-permissions/#define-permissions-in-a-local-configuration-file).

The `auth` object accepts:

- `handlers` (`array of {type, config}`): Credential handlers, set by the Viam app on cloud-managed machines; an `api-key` handler's `config` maps API key IDs to keys and lists accepted IDs in `keys`. [Details](/organization/fine-grained-permissions/#define-permissions-in-a-local-configuration-file).
- `tls_auth_entities` (`array of string`): Entity names that clients can authenticate as by presenting a TLS client certificate; applies only when the server uses TLS.
- `external_auth_config` (`{jwks}`): JSON Web Key Set, under `jwks`, used to verify externally issued access tokens; the Viam app sets this on cloud-managed machines.
- `user_permissions` (`array of {users, user, permissions}`): Per-caller lists of resources and gRPC methods each user or API key may call; for app-managed machines, set an `access_policy` instead. [Details](/organization/fine-grained-permissions/#define-permissions-in-a-local-configuration-file).

## Log levels (`log`) {#log}

Sets log levels for loggers whose names match a pattern, for `viam-server` and its resources. [Details](/reference/viam-server/#logging).

Each entry in `log` accepts:

- `pattern` (`string`): Logger name to match, such as `rdk.components.arm`; `*` matches any characters, and later matching entries override earlier ones. [Details](/reference/viam-server/#logging).
- `level` (`string`): Log level for matching loggers: `debug`, `info`, `warn`, or `error`. [Details](/reference/viam-server/#logging).

## Tracing (`tracing`) {#tracing}

Turns on OpenTelemetry tracing in `viam-server` and chooses where trace data goes. [Details](/monitor/tracing/#enable-tracing-on-a-machine).

The `tracing` object accepts:

- `enabled` (`boolean`): Turns tracing on; it has no effect unless `disk`, `console`, or `otlpendpoint` is also set. [Details](/monitor/tracing/#enable-tracing-on-a-machine).
- `disk` (`boolean`): When `true`, saves traces to disk on the machine for later download with the Viam CLI. [Details](/monitor/tracing/#enable-tracing-on-a-machine).
- `console` (`boolean`): When `true`, prints traces to the console as they occur. [Details](/monitor/tracing/#enable-tracing-on-a-machine).
- `otlpendpoint` (`string`): Address, in `host:port` form, of an OTLP collector that receives trace spans over gRPC. [Details](/monitor/tracing/#enable-tracing-on-a-machine).

## Maintenance window (`maintenance`) {#maintenance}

Decides when `viam-server` may apply configuration updates, based on a sensor reading or another part's maintenance window. [Details](/fleet/manage-versions/#maintenance-windows).

The `maintenance` object accepts:

- `maintenance_allowed_key` (`string`): Key in the sensor's readings whose boolean value says whether maintenance is allowed. [Details](/reference/viam-server/#maintenance-window).
- `sensor_name` (`string`): Full name of the sensor whose reading decides whether maintenance is allowed, such as `rdk:component:sensor/sensor1`; ignored when `follow_part` is set. [Details](/reference/viam-server/#maintenance-window).
- `follow_part` (`{address, auth}`): Another part to follow instead of a sensor, given as an object with that part's `address` and `auth`, in the same form as a remote. [Details](/fleet/manage-versions/#follow-another-parts-maintenance-window).
- `disabled` (`boolean`; not read by `viam-server`): When `true`, the window stays in the saved config but the Viam app leaves `maintenance` out of the config the machine receives, so `viam-server` applies config updates without waiting for a window. [Details](/fleet/manage-versions/#maintenance-windows).

## viam-agent settings (`agent`) {#agent}

Settings that `viam-agent` reads from the cloud to manage `viam-server` and agent versions, networking and provisioning, and operating system settings. [Details](/reference/viam-agent/).

The `agent` object accepts:

- `version_control` (`object`; not read by `viam-server`): Versions to run, with `agent` and `viam-server` keys, each a release channel, an exact version, or a binary URL; usually set through the Viam app. [Details](/reference/viam-agent/#version-control).
- `advanced_settings` (`object`; not read by `viam-server`): Object of `viam-agent` behavior settings such as `debug`, `wait_for_update_check`, `disable_viam_server`, and `viam_server_env`. [Details](/reference/viam-agent/#advanced-settings).
- `network_configuration` (`object`; not read by `viam-server`): Provisioning and hotspot settings for `viam-agent`, using the same fields as the provisioning defaults file's `network_configuration`. [Details](/fleet/provision-devices/#defaults-file-fields).
- `additional_networks` (`object`; not read by `viam-server`): Map of network names to WiFi, wired, or Bluetooth-tethered connection settings, such as `type`, `ssid`, `psk`, and `priority`, that the machine can connect to. [Details](/reference/viam-agent/#additional_networks).
- `system_configuration` (`object`; not read by `viam-server`): Operating system settings that `viam-agent` manages, such as `os_auto_upgrade_type` for package updates and `forward_system_logs` for log forwarding. [Details](/reference/viam-agent/#system-configuration).

## Billing (`billing`) {#billing}

White-labeled pricing that the fragment owner's organization charges for each machine that imports the fragment; set it in a fragment. [Details](/organization/white-labeled-billing/#set-custom-pricing).

The `billing` object accepts:

- `cost_per_month` (`{per_machine, binary_data_upload_bytes, binary_data_egress_bytes, binary_data_cloud_storage_bytes, tabular_data_upload_bytes, tabular_data_egress_bytes, ...}`; not read by `viam-server`): Monthly prices, with `per_machine` as a flat fee and other keys as cost per byte for data upload, egress, and storage; excludes `cost_per_year`. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `cost_per_year` (`{per_machine}`; not read by `viam-server`): Yearly price, set as `per_machine`, charged upfront; can't be combined with `cost_per_month`. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `tier_name` (`string`; not read by `viam-server`): Name of the billing tier. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `description` (`string`; not read by `viam-server`): Description of the billing tier. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `tier_credit` (`number`; not read by `viam-server`): Credit subtracted from this tier's charges on each invoice, down to zero. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `in_arrears` (`boolean`; not read by `viam-server`): When `true`, bills after usage; when `false`, bills upfront, which allows only `per_machine` pricing and is required for yearly billing. [Details](/organization/white-labeled-billing/#set-custom-pricing).
- `free_trial_duration_days` (`integer`; not read by `viam-server`): Length of the free trial, in days, during which machines on this tier are not charged.

## Processes (`processes`) {#processes}

Commands that older versions of `viam-server` ran alongside the machine; `viam-server` v0.74.0 and later ignore this block. [Details](/hardware/machine-configuration/#processes-deprecated).

This block is deprecated.

Each entry in `processes` accepts:

- `id` (`string`; required): Unique identifier for the process.
- `name` (`string`): The program to run, such as an executable path or command name, not a label.
- `args` (`array of string`): Arguments passed to the command, as an array of strings.
- `cwd` (`string`): Working directory to run the command in.
- `log` (`boolean`): When `true`, the process's output goes to the machine's logs.
- `one_shot` (`boolean`): When `true`, the command runs once instead of being kept running.

Also accepts the shared fields [`disabled`](#disabled), [`notes`](#notes), [`ui_folder`](#ui_folder).

## Cloud connection (`cloud`) {#cloud}

Credentials and addresses that connect the machine to the Viam app. The first list comes from the machine's `viam.json` file, which machine setup downloads from the Viam app; don't edit it, except `refresh_interval`. The subsections list what the Viam cloud adds. [Details](/organization/api-keys/#use-a-viamjson-file-instead).

The `cloud` object accepts:

- `id` (`string`; set by Viam, don't edit): ID of this machine part.
- `secret` (`string`; set by Viam, don't edit): Part secret that older setups use to authenticate the part to the Viam app instead of `api_key`.
- `app_address` (`string`; set by Viam, don't edit): Address of the Viam app that `viam-server` connects to for its config.
- `api_key` (`{id, key}`; set by Viam, don't edit): Part API key, an object with `id` and `key`, that `viam-server` uses to authenticate to the Viam app. [Details](/organization/api-keys/#use-a-viamjson-file-instead).
- `refresh_interval` (`string`): How often `viam-server` checks the Viam app for config changes, as a Go duration string such as `30s`; defaults to `10s`. Set it in `viam.json`.

### Sent by the Viam cloud

The Viam cloud sends these with the config and `viam-server` caches them. Read them to check what the machine received; don't set them.

- `location_id` (`string`; set by Viam, don't edit): ID of the location the machine belongs to.
- `primary_org_id` (`string`; set by Viam, don't edit): ID of the organization that owns the machine's location.
- `machine_id` (`string`; set by Viam, don't edit): ID of the machine this part belongs to.
- `managed_by` (`string`; set by Viam, don't edit): Root domain of the part's `fqdn`, such as `viam.cloud`.
- `fqdn` (`string`; set by Viam, don't edit): Fully qualified domain name clients use to reach this part through Viam's cloud.
- `local_fqdn` (`string`; set by Viam, don't edit): Fully qualified domain name clients use to reach this part on the local network.
- `signaling_address` (`string`; set by Viam, don't edit): Address of the WebRTC signaling server `viam-server` registers with so clients can connect.
- `signaling_insecure` (`boolean`; set by Viam, don't edit): When `true`, `viam-server` connects to the signaling server without TLS; used with local development app instances.

### TLS certificate

The Viam cloud issues these and `viam-server` caches them on the machine; don't set them.

- `tls_certificate` (`string`; set by Viam, don't edit): TLS certificate the Viam app issues for this part, cached by `viam-server`.
- `tls_private_key` (`string`; set by Viam, don't edit): Private key for `tls_certificate`, cached by `viam-server`.
