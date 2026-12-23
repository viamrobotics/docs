<!-- prettier-ignore -->
| Method Name | Description | `viam-micro-server` Support |
| ----------- | ----------- | --------------------------- |
| [`MoveStraight`](/reference/apis/components/base/#movestraight) | Move the base in a straight line across the given distance (mm) at the given velocity (mm/sec). |  |
| [`Spin`](/reference/apis/components/base/#spin) | Turn the base in place, rotating it to the given angle (degrees) at the given angular velocity (degrees/sec). |  |
| [`SetPower`](/reference/apis/components/base/#setpower) | Set the linear and angular power of the base, represented as a percentage of max power for each direction in the range of [-1.0 to 1.0]. | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| [`SetVelocity`](/reference/apis/components/base/#setvelocity) | Set the linear velocity (mm/sec) and angular velocity (degrees/sec) of the base. |  |
| [`GetProperties`](/reference/apis/components/base/#getproperties) | Get the width and turning radius of the {{< glossary_tooltip term_id="model" text="model" >}} of base in meters. |  |
| [`IsMoving`](/reference/apis/components/base/#ismoving) | Returns whether the base is actively moving (or attempting to move) under its own power. |  |
| [`Stop`](/reference/apis/components/base/#stop) | Stop the base from moving immediately. | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| [`GetGeometries`](/reference/apis/components/base/#getgeometries) | Get all the geometries associated with the base in its current configuration, in the frame of the base. |  |
| [`Get3DModels`](/reference/apis/components/base/#get3dmodels) | Get the 3D models of the base, keyed by name. |  |
| [`Reconfigure`](/reference/apis/components/base/#reconfigure) | Reconfigure this resource. |  |
| [`DoCommand`](/reference/apis/components/base/#docommand) | Execute model-specific commands that are not otherwise defined by the component API. | <p class="center-text"><i class="fas fa-check" title="yes"></i></p> |
| [`GetStatus`](/reference/apis/components/base/#getstatus) | Get the current status of the base as a map of key-value pairs describing its state. |  |
| [`GetResourceName`](/reference/apis/components/base/#getresourcename) | Get the `ResourceName` for this base. |  |
| [`Close`](/reference/apis/components/base/#close) | Safely shut down the resource and prevent further use. |  |
