<!-- prettier-ignore -->
| Method Name | Description |
| ----------- | ----------- |
| [`Chat`](/reference/apis/services/chat-model/#chat) | Generate the next assistant message for a conversation, streamed as a series of deltas, with the finish reason and token usage on the final chunk. |
| [`ListModels`](/reference/apis/services/chat-model/#listmodels) | List the models the chat model service can serve, including loaded LoRA adapters. |
| [`CountTokens`](/reference/apis/services/chat-model/#counttokens) | Get the number of prompt tokens a conversation would use after the model's chat template is applied, along with the model's context length. |
| [`Embed`](/reference/apis/services/chat-model/#embed) | Get an embedding vector for each input text. |
| [`LoadAdapter`](/reference/apis/services/chat-model/#loadadapter) | Load a LoRA adapter on top of a base model without restarting the service, after which the adapter is addressable as a model by its name. |
| [`UnloadAdapter`](/reference/apis/services/chat-model/#unloadadapter) | Unload a previously loaded LoRA adapter. |
| [`DoCommand`](/reference/apis/services/chat-model/#docommand) | Execute model-specific commands that are not otherwise defined by the service API. |
| [`GetStatus`](/reference/apis/services/chat-model/#getstatus) | Get the current status of the chat model service as a map of key-value pairs describing its state. |
| [`GetResourceName`](/reference/apis/services/chat-model/#getresourcename) | Get the ResourceName for this Resource with the given name. |
| [`Close`](/reference/apis/services/chat-model/#close) | Safely shut down the resource and prevent further use. |
