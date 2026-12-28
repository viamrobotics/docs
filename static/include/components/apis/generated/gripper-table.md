<!-- prettier-ignore -->
| Method Name | Description |
| ----------- | ----------- |
| [`Open`](/reference/apis/components/gripper/#open) | Opens the gripper. |
| [`Grab`](/reference/apis/components/gripper/#grab) | Closes the gripper until it grabs something or closes completely, and returns whether it grabbed something or not. |
| [`SetPercentOpen`](/reference/apis/components/gripper/#setpercentopen) | Move the gripper to an opening from 0.0 (closed, where `Grab` moves it) to 1.0 (open, where `Open` moves it), and block until the move completes or `Stop` cancels it. On a gripper that doesn't support percent open, `viam-server` calls `Grab` for values below 0.5 and `Open` otherwise. |
| [`GetPercentOpen`](/reference/apis/components/gripper/#getpercentopen) | Get the gripper's measured opening, from 0.0 (closed) to 1.0 (open), on the same scale as `SetPercentOpen`. Returns an error if the gripper doesn't support percent open; check `GetProperties` first. |
| [`GetProperties`](/reference/apis/components/gripper/#getproperties) | Get whether the gripper supports `SetPercentOpen` and `GetPercentOpen`. |
| [`IsMoving`](/reference/apis/components/gripper/#ismoving) | Returns whether the gripper is actively moving (or attempting to move) under its own power. |
| [`IsHoldingSomething`](/reference/apis/components/gripper/#isholdingsomething) | Return if the gripper is holding something. |
| [`Stop`](/reference/apis/components/gripper/#stop) | Stops the gripper. |
| [`GetGeometries`](/reference/apis/components/gripper/#getgeometries) | Get all the geometries associated with the gripper in its current configuration, in the frame of the gripper. |
| [`Get3DModels`](/reference/apis/components/gripper/#get3dmodels) | Get the 3D models of the gripper, keyed by name. |
| [`GetCurrentInputs`](/reference/apis/components/gripper/#getcurrentinputs) | Get the current joint input values of the gripper. |
| [`GoToInputs`](/reference/apis/components/gripper/#gotoinputs) | Move the gripper to the specified joint input values. |
| [`Reconfigure`](/reference/apis/components/gripper/#reconfigure) | Reconfigure this resource. |
| [`DoCommand`](/reference/apis/components/gripper/#docommand) | Execute model-specific commands that are not otherwise defined by the component API. |
| [`GetStatus`](/reference/apis/components/gripper/#getstatus) | Get the current status of the gripper as a map of key-value pairs describing its state. |
| [`GetKinematics`](/reference/apis/components/gripper/#getkinematics) | Get the kinematics information associated with the gripper as the format and byte contents of the kinematics file. |
| [`GetResourceName`](/reference/apis/components/gripper/#getresourcename) | Get the `ResourceName` for this gripper. |
| [`Close`](/reference/apis/components/gripper/#close) | Safely shut down the resource and prevent further use. |
