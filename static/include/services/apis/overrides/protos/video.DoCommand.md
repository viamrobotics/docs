Execute model-specific commands that are not otherwise defined by the service API.
Any available model-specific commands should be covered in the model's documentation.
For example, the `viam:viamrtsp:video-service` model supports commands to save a clip to a folder the data manager can sync, fetch video bytes, and list the stored time ranges.
If you are implementing your own video service and want to add features that have no corresponding built-in API method, you can implement them with [`DoCommand`](/reference/sdks/docommand/).
