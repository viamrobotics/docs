### GetVideo

Stream the stored video between a start time and an end time as a sequence of chunks in the requested container format.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `startTime`
- `endTime` [(time.Time)](https://pkg.go.dev/time#Time)
- `videoCodec`
- `videoContainer` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- `chan` [(*Chunk)](https://pkg.go.dev/go.viam.com/rdk/services/video#Chunk)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/video#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

To connect from Node.js, which has no built-in WebRTC, see [Node.js setup](/build-apps/setup/node/).

**Parameters:**

- `startTimestamp` (Date) (optional): Start time for the video retrieval.
- `endTimestamp` (Date) (optional): End time for the video retrieval.
- `videoCodec` (string) (optional): Codec for the video (for example, "h264", "h265").
- `videoContainer` (string) (optional): Container format (for example, "mp4", "fmp4").
- `extra` ({}) (optional): Additional arguments.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (AsyncIterable\<[VideoChunk](https://ts.viam.dev/interfaces/VideoChunk.html)>): An async iterable of video chunks.

**Example:**

```ts {class="line-numbers linkable-line-numbers"}
const video = new VIAM.VideoClient(machine, 'my_video');
const videoStream = video.getVideo(
  new Date('2025-01-01T00:00:00Z'),
  new Date('2025-01-01T00:10:00Z'),
  'h264',
  'mp4',
);

for await (const chunk of videoStream) {
  console.log('Received video chunk:', chunk.videoData.length, 'bytes');
}
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/VideoClient.html#getvideo).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `startTimestamp` [DateTime](https://api.flutter.dev/flutter/dart-core/DateTime-class.html)? (optional)
- `endTimestamp` [DateTime](https://api.flutter.dev/flutter/dart-core/DateTime-class.html)? (optional)
- `videoCodec` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `videoContainer` [String](https://api.flutter.dev/flutter/dart-core/String-class.html)? (optional)
- `extra` [Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>? (optional)

**Returns:**

- [Stream](https://api.flutter.dev/flutter/dart-async/Stream-class.html)<[GetVideoResponse](https://flutter.viam.dev/viam_protos.service.video/GetVideoResponse-class.html)>

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
// Example:
var videoStream = myVideoService.getVideo(
  startTimestamp: startTime,
  endTimestamp: endTime,
  videoCodec: 'h264',
  videoContainer: 'mp4',
);
await for (var response in videoStream) {
  // Process video data chunk
  print(response.videoData);
}
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/VideoClient/getVideo.html).

{{% /tab %}}
{{< /tabs >}}

### DoCommand

Execute model-specific commands that are not otherwise defined by the service API.
Any available model-specific commands should be covered in the model's documentation.
For example, the `viam:viamrtsp:video-service` model supports commands to save a clip to a folder the data manager can sync, fetch video bytes, and list the stored time ranges.
If you are implementing your own video service and want to add features that have no corresponding built-in API method, you can implement them with [`DoCommand`](/reference/sdks/docommand/).

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `cmd` [(map[string]interface{})](https://go.dev/blog/maps): The command to execute.

**Returns:**

- [(map[string]interface{})](https://pkg.go.dev/builtin#string): The command response.
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myVideoSvc, err := video.FromProvider(machine, "my_video_svc")

command := map[string]interface{}{"cmd": "test", "data1": 500}
result, err := myVideoSvc.DoCommand(context.Background(), command)
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `command` ([Struct](https://ts.viam.dev/classes/Struct.html) | Record\<string, [JsonValue](https://ts.viam.dev/types/JsonValue.html)>) (required): The command to execute.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[JsonValue](https://ts.viam.dev/types/JsonValue.html)>): The result of the command.

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/VideoClient.html#docommand).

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

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/VideoClient/doCommand.html).

{{% /tab %}}
{{< /tabs >}}

### GetStatus

Get the current status of the video service as a map of key-value pairs describing its state.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(map[string]interface{})](https://pkg.go.dev/builtin#string)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myVideoSvc, err := video.FromProvider(machine, "my_video_svc")

status, err := myVideoSvc.Status(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[JsonValue](https://ts.viam.dev/types/JsonValue.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/VideoClient.html#getstatus).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- None.

**Returns:**

- [Future](https://api.flutter.dev/flutter/dart-async/Future-class.html)<[Map](https://api.flutter.dev/flutter/dart-core/Map-class.html)<[String](https://api.flutter.dev/flutter/dart-core/String-class.html), dynamic>\>

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/VideoClient/getStatus.html).

{{% /tab %}}
{{< /tabs >}}

### GetResourceName

Get the ResourceName for this Resource with the given name.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- None.

**Returns:**

- [(Name)](https://pkg.go.dev/go.viam.com/rdk@v0.89.0/resource#Name)

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myVideoSvc, err := video.FromProvider(machine, "my_video_svc")

err = myVideoSvc.Name()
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
video.name
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/VideoClient.html#name).

{{% /tab %}}
{{% tab name="Flutter" %}}

**Parameters:**

- `name` [String](https://api.flutter.dev/flutter/dart-core/String-class.html) (required)

**Returns:**

- [ResourceName](https://flutter.viam.dev/viam_sdk/ResourceName-class.html)

**Example:**

```dart {class="line-numbers linkable-line-numbers"}
final myVideoServiceResourceName = VideoClient.getResourceName("my_video_service");
```

For more information, see the [Flutter SDK Docs](https://flutter.viam.dev/viam_sdk/VideoClient/getResourceName.html).

{{% /tab %}}
{{< /tabs >}}

### Close

Safely shut down the resource and prevent further use.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myVideoSvc, err := video.FromProvider(machine, "my_video_svc")

err = myVideoSvc.Close(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{< /tabs >}}
