---
title: "Chat model service API"
linkTitle: "Chat model"
weight: 15
type: "docs"
tags: ["chat_model", "services", "llm"]
description: "Chat with, count tokens for, embed text with, and load LoRA adapters onto the large language models a chat model service serves."
capabilities: ["sdks", "ml-models"]
diataxis: reference
icon: true
images: ["/icons/components/generic.svg"]
date: "2026-12-17"
# updated: ""  # When the content was last entirely checked
---

The chat model service API (`rdk:service:chat_model`) lets a client use the large language models (LLMs) a chat model service serves.
It supports streaming chat completion with tool calling, token counting, text embeddings, and loading and unloading LoRA adapters without restarting the service.
Request and response shapes mirror the OpenAI Chat Completions API, so a chat model service can wrap an OpenAI-compatible server such as vLLM, llama.cpp, Ollama, or SGLang.

`viam-server` does not include a chat model service that runs a real LLM.
To serve a model, add a chat model service from a [module](/build-modules/use-registry-modules/) in the registry, or [write your own module](/build-modules/write-a-logic-module/) that implements this API.

To test client code without a model, configure the built-in `fake` model.
It streams the last user message back one word at a time, counts whitespace-separated words as tokens, and returns deterministic embeddings:

```json {class="line-numbers linkable-line-numbers"}
{
  "name": "llm",
  "api": "rdk:service:chat_model",
  "model": "rdk:builtin:fake",
  "attributes": {}
}
```

The chat model service supports the following methods:

{{< readfile "/static/include/services/apis/generated/chat_model-table.md" >}}

## API

{{< readfile "/static/include/services/apis/generated/chat_model.md" >}}
