Get the current pose of each body the pose tracker tracks, as a map from body name to a pose in a reference frame.
Pass a list of body names to get only those bodies, or an empty list to get every body the pose tracker can currently report.
Each model chooses the reference frame of its poses, so check the reference frame of each returned pose.
