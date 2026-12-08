---
linkTitle: "Custom training containers"
title: "Custom training containers"
tags: ["data management", "ml", "model training"]
weight: 40
layout: "docs"
type: "docs"
languages: ["python"]
platformarea: ["ml"]
description: "Register a Docker Hub image with Viam so custom training jobs run in an environment with your dependencies already installed."
capabilities: ["ml-training"]
diataxis: how-to
date: "2026-10-12"
updated: "2026-10-29"
---

A custom training container is a Docker Hub image that your organization registers with Viam.
When you start a [custom training job](/train/custom-training-scripts/), you can run it in your custom container instead of one of the Viam-managed containers.

Viam-managed containers come with Python and TensorFlow.
Any other dependency your training script lists in `setup.py` gets installed with pip at the start of every job, using GPU time that counts toward your organization's usage.
For large dependency stacks, such as the libraries for fine-tuning a vision-language-action (VLA) model, that install can take a long time.
A custom container has those dependencies built in.
As long as the container includes every dependency your training script needs, jobs don't spend time installing dependencies with pip and start training right away.

The container holds only the environment.
Your training script stays in the registry and works without changes: the same `setup.py` and `model/training.py` structure runs in a custom container just as it does in a Viam-managed one.

## Requirements

Your image must:

- Be on Docker Hub (`docker.io`). Other registries aren't supported.
- Be **public**, so anyone can pull it without credentials.
- Be built for the `linux/amd64` platform.
- Have `bash`, `python3`, and `pip` on the `PATH`.

The image doesn't need any Viam-specific contents.
Viam starts each job with its own launcher command, so the image's `ENTRYPOINT` and `CMD` are ignored.
Environment variables you set with `ENV` still apply.

To register or delete a custom container, you must be an [organization owner](/organization/rbac/).

{{< alert title="Caution" color="caution" >}}
Your image is public, so anyone can pull it and read everything in it.
Don't put secrets, credentials, API keys, or proprietary code in the image.
Keep your training code in your training script, which stays private to your organization unless you make it public.
{{< /alert >}}

## Build and push an image

Build an image that meets the [requirements](#requirements) and includes the packages your training script needs.
You can start from any base image.

Build the image for `linux/amd64` and push it to Docker Hub:

```sh {class="command-line" data-prompt="$"}
docker buildx build --platform linux/amd64 \
  -t docker.io/<your-username>/<image>:<tag> --push .
```

Make sure the repository is public on Docker Hub.

You can use any tool that produces a standard Docker image.

### Give your script access to the GPU

Training jobs run on Google Cloud GPU machines, which typically mount the NVIDIA driver into your container under `/usr/local/nvidia`.
Viam doesn't add that directory to the container's search paths, so your image has to.
If it doesn't, frameworks such as PyTorch can't find the driver and don't detect the GPU.

Base images from [`nvidia/cuda`](https://hub.docker.com/r/nvidia/cuda) already set these paths.
If you start from a different base image, or your Dockerfile sets `PATH` or `LD_LIBRARY_PATH` and overwrites the base image's values, add them yourself:

```dockerfile
ENV PATH=/usr/local/nvidia/bin:/usr/local/cuda/bin:${PATH} \
    LD_LIBRARY_PATH=/usr/local/nvidia/lib64:/usr/local/nvidia/lib:/usr/local/cuda/lib64${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}
```

To confirm your script sees the GPU, read the GPU check at the start of the [job logs](/train/custom-training-scripts/#monitor-and-debug).
Before your script starts, Viam runs `nvidia-smi` in your container and, if PyTorch or TensorFlow is installed, runs a small operation on the GPU.
A line such as `GPU check: torch 2.7.0+cu128 ran on 2 GPU(s): Tesla T4` means the framework used the GPU.
A line that starts with `WARNING: GPU check:` means the driver or the framework can't use the GPU, and training may run on the CPU or fail.
The check never stops the job.
If your script uses another framework, or imports PyTorch or TensorFlow from a separate Python environment, the check covers only `nvidia-smi`, so log your own check, such as `torch.cuda.is_available()`, at the start of training.

## Register the container

Registering a container tells Viam about your image and gives it a Viam container ID.
You give Viam the Docker image URI when you register.
After that, you use the **Viam container ID**, not the Docker image URI or a Docker image ID, everywhere you choose a container.
The description you give the container is its display name: it's the name the container appears under when you pick a container for a training job.

<!-- Registration isn't available in the Viam web UI yet. Add a Web UI tab here when it is. -->

{{< tabs >}}
{{% tab name="CLI" %}}

Run [`viam train containers register`](/cli/reference/#train-containers-register):

```sh {class="command-line" data-prompt="$"}
viam train containers register \
  --uri=docker.io/<your-username>/<image>:<tag> \
  --description="My training environment" \
  --org-id=<org-id>
```

If you omit `--org-id`, the CLI uses the default organization you set with `viam defaults set-org`.

The CLI prints the container ID:

```sh {class="command-line" data-prompt="$" data-output="1"}
Container successfully registered. Container ID: <container-id>
```

{{% /tab %}}
{{% tab name="Python" %}}

Use [`register_custom_training_container`](/reference/apis/ml-training-client/#registercustomtrainingcontainer), which returns the container ID:

```python {class="line-numbers linkable-line-numbers"}
container_id = await ml_training_client.register_custom_training_container(
    org_id="<org-id>",
    image_uri="docker.io/<your-username>/<image>:<tag>",
    description="My training environment",
)
print(container_id)
```

{{% /tab %}}
{{< /tabs >}}

When you register a container, Viam checks that the image exists on Docker Hub, is public, and is built for `linux/amd64`.
If a check fails, registration fails with an error that names the problem, for example:

- `image URI must reference an image on Docker Hub`
- `image could not be found on Docker Hub; it must exist and be public`
- `image must be built for the linux/amd64 platform`

Viam doesn't check that your image has Python, pip, or your script's dependencies.
If `python3` or `pip` is missing, the training job fails when it starts.

## Test locally (optional)

To check that your script runs in your custom container before you start a cloud training job, pass the container ID to `viam training-script test-local`.
See [Test locally with Docker](/train/custom-training-scripts/#test-locally-with-docker) for what local testing catches and its limits.

```sh {class="command-line" data-prompt="$"}
viam training-script test-local \
  --training-script-directory=my-training/ \
  --dataset-file=dataset.jsonl \
  --dataset-root=<destination> \
  --container-id=<container-id> \
  --model-output-directory=<output-dir>
```

## Train with the container

Submit a custom training job as described in [Submit a training job](/train/custom-training-scripts/#submit-a-training-job), and choose your container:

- **Web UI**: select it in the **Container version** dropdown.
- **CLI**: pass its ID as `--container-id`.
- **Python**: pass its ID as `container_id`.

Monitor the job the same way as any custom training job.
The job's **Details** panel shows which container it ran in.
See [Verify the training job succeeded](/train/custom-training-scripts/#verify-the-training-job-succeeded).

## Manage containers

### List containers

<!-- Listing isn't available in the Viam web UI outside the training job dropdown. Add a Web UI tab here when it is. -->

{{< tabs >}}
{{% tab name="CLI" %}}

Run [`viam train containers list`](/cli/reference/#train-containers-list) with your organization ID:

```sh {class="command-line" data-prompt="$"}
viam train containers list --org-id=<org-id>
```

{{% /tab %}}
{{% tab name="Python" %}}

Use [`list_containers`](/reference/apis/ml-training-client/#listcontainers):

```python {class="line-numbers linkable-line-numbers"}
containers = await ml_training_client.list_containers(org_id="<org-id>")
for container in containers:
    print(container.id, container.description)
```

{{% /tab %}}
{{< /tabs >}}

### Delete a container

<!-- Deletion isn't available in the Viam web UI yet. Add a Web UI tab here when it is. -->

Deleting a custom container removes it from your organization's list of containers, so you can't start new training jobs with it.
Training jobs that are already running finish normally, and past jobs still show which container they used.
Deleting a container doesn't delete the image from Docker Hub.

{{< tabs >}}
{{% tab name="CLI" %}}

Run [`viam train containers delete`](/cli/reference/#train-containers-delete) with the container ID:

```sh {class="command-line" data-prompt="$"}
viam train containers delete --id=<container-id>
```

{{% /tab %}}
{{% tab name="Python" %}}

Use [`delete_custom_training_container`](/reference/apis/ml-training-client/#deletecustomtrainingcontainer):

```python {class="line-numbers linkable-line-numbers"}
await ml_training_client.delete_custom_training_container(id="<container-id>")
```

{{% /tab %}}
{{< /tabs >}}

## Limitations

- Images must be public and on Docker Hub. Private images and other registries, such as GitHub Container Registry or NVIDIA NGC, aren't supported.
- Viam doesn't host a container registry or build images for you.
- A custom container belongs to the organization that registered it. You can't share it with other organizations.

## Next steps

{{< cards >}}
{{% card link="/train/custom-training-scripts/" %}}
{{% card link="/cli/datasets-and-training/" %}}
{{% card link="/reference/apis/ml-training-client/" %}}
{{< /cards >}}
