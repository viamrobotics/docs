<!-- prettier-ignore -->
| Method Name | Description |
| ----------- | ----------- |
| [`GetImages`](/reference/apis/components/camera/#getimages) | `GetImages` is used for getting simultaneous images from different imagers from 3D cameras along with associated metadata, and single images from non-3D cameras, for example webcams, RTSP cameras, etc. in the image list in the response. |
| [`Stream`](/reference/apis/components/camera/#stream) | Stream live video frames from the camera. |
| [`GetPointCloud`](/reference/apis/components/camera/#getpointcloud) | Get a point cloud from the camera as bytes with a MIME type describing the structure of the data. |
| [`GetProperties`](/reference/apis/components/camera/#getproperties) | Get the camera intrinsic parameters and camera distortion, as well as whether the camera supports returning point clouds. |
| [`DoCommand`](/reference/apis/components/camera/#docommand) | Execute model-specific commands that are not otherwise defined by the component API. |
| [`GetStatus`](/reference/apis/components/camera/#getstatus) | Get the current status of the camera as a map of key-value pairs describing its state. |
| [`GetGeometries`](/reference/apis/components/camera/#getgeometries) | Get all the geometries associated with the camera in its current configuration, in the frame of the camera. |
| [`Get3DModels`](/reference/apis/components/camera/#get3dmodels) | Get the 3D models of the camera, keyed by name. |
| [`GetResourceName`](/reference/apis/components/camera/#getresourcename) | Get the `ResourceName` for this camera. |
| [`Close`](/reference/apis/components/camera/#close) | Safely shut down the resource and prevent further use. |
