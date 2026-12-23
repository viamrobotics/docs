### Chat

Generate the next assistant message for a conversation, streamed as a series of deltas, with the finish reason and token usage on the final chunk.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(ChatRequest)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#ChatRequest)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(*ChatStream)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#ChatStream)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
stream, err := myChatModel.Chat(ctx, chatmodel.ChatRequest{
  Messages: []chatmodel.Message{chatmodel.TextMessage(chatmodel.RoleUser, "Hello!")},
}, nil)
if err != nil {
  logger.Fatal(err)
}
defer stream.Close()
for {
  chunk, err := stream.Next()
  if errors.Is(err, io.EOF) {
    break
  }
  if err != nil {
    logger.Fatal(err)
  }
  fmt.Print(chunk.ContentDelta)
}
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `options` ([ChatOptions](https://ts.viam.dev/types/ChatOptions.html)) (required): Model, messages, tools, and sampling settings.
- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (AsyncGenerator\<[chatModelApi](https://ts.viam.dev/modules/chatModelApi.html).[ChatResponse](https://ts.viam.dev/classes/chatModelApi.ChatResponse.html), void>)

**Example:**

```ts {class="line-numbers linkable-line-numbers"}
const llm = new VIAM.ChatModelClient(machine, 'llm');
const stream = llm.chat({
  messages: [VIAM.textMessage(VIAM.ChatRole.USER, 'Hello!')],
});
for await (const chunk of stream) {
  process.stdout.write(chunk.contentDelta);
}
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#chat).

{{% /tab %}}
{{< /tabs >}}

### ListModels

List the models the chat model service can serve, including loaded LoRA adapters.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [([]ModelInfo)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#ModelInfo)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[ModelInfo](https://ts.viam.dev/classes/chatModelApi.ModelInfo.html)[]>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#listmodels).

{{% /tab %}}
{{< /tabs >}}

### CountTokens

Get the number of prompt tokens a conversation would use after the model's chat template is applied, along with the model's context length.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `model` [(string)](https://pkg.go.dev/builtin#string)
- `messages` [([]Message)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Message)
- `tools` [([]Tool)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Tool)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(TokenCount)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#TokenCount)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `messages` (PartialMessage\<[Message](https://ts.viam.dev/classes/chatModelApi.Message.html)>[]) (required): The conversation.
- `options` ({ model?: string; tools?: PartialMessage\<[Tool](https://ts.viam.dev/classes/chatModelApi.Tool.html)>[] }) (optional): Model whose tokenizer to use (empty for the default) and tools in the prompt.
- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[CountTokensResponse](https://ts.viam.dev/classes/chatModelApi.CountTokensResponse.html)>>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#counttokens).

{{% /tab %}}
{{< /tabs >}}

### Embed

Get an embedding vector for each input text.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `req` [(EmbedRequest)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#EmbedRequest)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(EmbedResult)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#EmbedResult)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `inputs` (string[]) (required): Texts to embed.
- `options` ({ dimensions?: number; model?: string }) (optional): Embedding model (empty for the default) and output dimensions.
- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[PlainMessage](https://ts.viam.dev/types/PlainMessage.html)\<[EmbedResponse](https://ts.viam.dev/classes/chatModelApi.EmbedResponse.html)>>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#embed).

{{% /tab %}}
{{< /tabs >}}

### LoadAdapter

Load a LoRA adapter on top of a base model without restarting the service, after which the adapter is addressable as a model by its name.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `adapter` [(Adapter)](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Adapter)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `adapterName` (string) (required): Model id to serve the adapter as.
- `path` (string) (required): Location of the adapter weights, such as a local directory or a URL.
- `baseModel` (string) (optional): Model to apply the adapter to. Empty means the default model.
- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<void>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#loadadapter).

{{% /tab %}}
{{< /tabs >}}

### UnloadAdapter

Unload a previously loaded LoRA adapter.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.
- `name` [(string)](https://pkg.go.dev/builtin#string)
- `extra` [(map[string]interface{})](https://go.dev/blog/maps): Extra options to pass to the underlying RPC call.

**Returns:**

- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/services/chatmodel#Service).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `adapterName` (string) (required): The adapter to unload.
- `extra` ({}) (optional): Additional arguments to the method.
- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<void>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#unloadadapter).

{{% /tab %}}
{{< /tabs >}}

### DoCommand

Execute model-specific commands that are not otherwise defined by the service API.
Most models do not implement `DoCommand`.
Any available model-specific commands should be covered in the model's documentation.
If you are implementing your own chat model service and want to add features that have no corresponding built-in API method, you can implement them with [`DoCommand`](/reference/sdks/docommand/).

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
myChatModelSvc, err := chatmodel.FromProvider(machine, "my_chat_model_svc")

command := map[string]interface{}{"cmd": "test", "data1": 500}
result, err := myChatModelSvc.DoCommand(context.Background(), command)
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

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#docommand).

{{% /tab %}}
{{< /tabs >}}

### GetStatus

Get the current status of the chat model service as a map of key-value pairs describing its state.

{{< tabs >}}
{{% tab name="Go" %}}

**Parameters:**

- `ctx` [(Context)](https://pkg.go.dev/context#Context): A Context carries a deadline, a cancellation signal, and other values across API boundaries.

**Returns:**

- [(map[string]interface{})](https://pkg.go.dev/builtin#string)
- [(error)](https://pkg.go.dev/builtin#error): An error, if one occurred.

**Example:**

```go {class="line-numbers linkable-line-numbers"}
myChatModelSvc, err := chatmodel.FromProvider(machine, "my_chat_model_svc")

status, err := myChatModelSvc.Status(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{% tab name="TypeScript" %}}

**Parameters:**

- `callOptions` (CallOptions) (optional)

**Returns:**

- (Promise\<[JsonValue](https://ts.viam.dev/types/JsonValue.html)>)

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#getstatus).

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
myChatModelSvc, err := chatmodel.FromProvider(machine, "my_chat_model_svc")

err = myChatModelSvc.Name()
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
chat_model.name
```

For more information, see the [TypeScript SDK Docs](https://ts.viam.dev/classes/ChatModelClient.html#name).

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
myChatModelSvc, err := chatmodel.FromProvider(machine, "my_chat_model_svc")

err = myChatModelSvc.Close(context.Background())
```

For more information, see the [Go SDK Docs](https://pkg.go.dev/go.viam.com/rdk/resource#Resource).

{{% /tab %}}
{{< /tabs >}}
