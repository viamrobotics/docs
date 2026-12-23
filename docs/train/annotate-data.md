---
linkTitle: "Annotate data"
title: "Annotate data"
weight: 15
layout: "docs"
type: "docs"
description: "Label images with tags or bounding boxes, and tag sequences with their task, for training an ML model."
capabilities: ["datasets", "sequences"]
diataxis: how-to
date: "2025-01-30"
aliases:
  - /train/annotate-images/
  - /data-ai/train/capture-annotate-images/
---

Label your data so a model can learn from it.
For a vision model, label images with tags for classification or bounding boxes for object detection.
For a robot policy, tag each recorded sequence with the task it demonstrates.
Organizing your data into a [dataset](/train/create-a-dataset/) makes bulk annotation and training workflows easier.

{{% alert title="Tip" color="tip" %}}
Once you've hand-labeled a small set of images and trained a first model on them, use [automated annotation](/train/automate-annotation/) to have that model predict labels for the rest.
You review and correct the predictions instead of labeling every image by hand.
Automated annotation is available for classification and object detection models.
{{% /alert %}}

## Tag images for classification

Tags are labels that apply to an entire image. Use them when you are building
a classification model -- for example, labeling images as "good-part" or
"defective-part".

{{< tabs >}}
{{% tab name="Viam app" %}}

1. In the **DATA** tab, click an image to open it in the detail view.
2. On the right side panel, find the **Tags** section.
3. Click the **+** button next to **Tags**.
4. Type a tag name (for example, `good-part`) and press Enter.
5. The tag is saved immediately. Repeat for each image.

To tag multiple images at once, use an SDK.

{{% /tab %}}
{{% tab name="Python" %}}

```python
async def main():
    viam_client = await connect()
    data_client = viam_client.data_client

    binary_data_ids = ["binary-data-id-1", "binary-data-id-2"]

    await data_client.add_tags_to_binary_data_by_ids(
        tags=["good-part"],
        binary_ids=binary_data_ids,
    )
    print("Tags added.")

    viam_client.close()
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
binaryIDs := []string{"binary-data-id-1", "binary-data-id-2"}

err = dataClient.AddTagsToBinaryDataByIDs(
    ctx,
    []string{"good-part"},
    binaryIDs,
)
if err != nil {
    logger.Fatal(err)
}
fmt.Println("Tags added.")
```

{{% /tab %}}
{{< /tabs >}}

You can get binary data IDs by querying for images using the data client's
`binary_data_by_filter` method, which returns objects that include the binary
data ID.

Choose tag names that are clear, consistent, and descriptive. Use lowercase with
hyphens (for example, `good-part`, `defective-part`, `no-part`). Avoid vague names like
`type1` or `other`.

## Draw bounding boxes for object detection

Bounding boxes mark the location of specific objects within an image. Use them
when you are building an object detection model -- for example, detecting
packages on a conveyor belt.

In the Viam app, you can draw bounding boxes and run model predictions only on JPEG and PNG images.
Other files in a dataset, including other image types such as WebP, can have tags but not bounding boxes.

{{< tabs >}}
{{% tab name="Viam app" %}}

1. Open your dataset and click an image to open the detail view.
2. In the side panel, click the **Actions** tab.
3. Click **Annotate** to enter annotation mode.
4. Select or create a label (for example, `package`).
5. Hold **Cmd** (macOS) or **Ctrl** (Windows/Linux) and click-and-drag on the
   image to draw a rectangle around the object.
6. The bounding box appears with your selected label. Adjust the box edges by
   dragging them if needed.
7. Repeat for every object in the image that should be detected.
8. Move to the next image and repeat.

{{% /tab %}}
{{% tab name="Python" %}}

```python
async def main():
    viam_client = await connect()
    data_client = viam_client.data_client

    bbox_id = await data_client.add_bounding_box_to_image_by_id(
        binary_id="binary-data-id-1",
        label="package",
        x_min_normalized=0.15,
        y_min_normalized=0.20,
        x_max_normalized=0.85,
        y_max_normalized=0.90,
    )
    print(f"Added bounding box: {bbox_id}")

    viam_client.close()
```

{{% /tab %}}
{{% tab name="Go" %}}

```go
bboxID, err := dataClient.AddBoundingBoxToImageByID(
    ctx,
    "binary-data-id-1",
    "package",
    0.15, // x_min_normalized
    0.20, // y_min_normalized
    0.85, // x_max_normalized
    0.90, // y_max_normalized
)
if err != nil {
    logger.Fatal(err)
}
fmt.Printf("Added bounding box: %s\n", bboxID)
```

{{% /tab %}}
{{< /tabs >}}

Draw tight bounding boxes that closely fit the object. Do not include excessive
background. If an image contains multiple objects, draw a separate bounding box
for each one.

From code, coordinates are normalized 0.0-1.0, where (0.0, 0.0) is the top-left corner
and (1.0, 1.0) is the bottom-right corner.

## Tag sequences

A sequence's tags label the whole sequence, such as the task a robot policy demonstration shows.
You usually set them when you record, through the `capture-control` module's `start_sequence` command or `CreateSequence`.
See [Sequences](/data/sequences/).

If you didn't tag sequences while recording, add a tag with the CLI or from code.
The Viam app can't edit a sequence.

<!-- Editing a sequence's tags isn't in the Viam app yet. Add a Viam app tab here when it is. -->

The update replaces the sequence's tags, so read the current tags first and pass them back with the new one.

{{< tabs >}}
{{% tab name="CLI" %}}

Get the sequence and note its current tags on the `Tags:` line:

```sh {class="command-line" data-prompt="$"}
viam data sequence get --sequence-id=<sequence-id>
```

Pass the current tags back with the new one:

```sh {class="command-line" data-prompt="$"}
viam data sequence update --sequence-id=<sequence-id> --tags=<current-tags>,pick-up-cup
```

`--tags` changes only the tags. The sequence's resources and time window stay the same.

{{% /tab %}}
{{% tab name="Python" %}}

```python
sequence = await data_client.get_sequence("<sequence-id>")
await data_client.update_sequence(
    id="<sequence-id>",
    sequence_tags=list(sequence.sequence_tags) + ["pick-up-cup"],
)
```

The SDK builds the field mask from the arguments you pass, so you don't set it yourself.

{{% /tab %}}
{{% tab name="Go" %}}

```go
sequence, err := dataClient.GetSequence(ctx, "<sequence-id>")
if err != nil {
    logger.Fatal(err)
}
err = dataClient.UpdateSequence(ctx, "<sequence-id>", &app.UpdateSequenceOptions{
    SequenceTags: append(slices.Clone(sequence.SequenceTags), "pick-up-cup"),
    FieldMask:    []string{"sequence_tags"},
})
if err != nil {
    logger.Fatal(err)
}
```

The field mask is required. It names the fields to change.

{{% /tab %}}
{{% tab name="TypeScript" %}}

```typescript
const sequence = await dataClient.getSequence("<sequence-id>");
await dataClient.updateSequence(
  "<sequence-id>",
  undefined, // resources
  [...sequence.sequenceTags, "pick-up-cup"],
  undefined, // startTime
  undefined, // endTime
  { paths: ["sequence_tags"] },
);
```

The field mask is required. It names the fields to change.

{{% /tab %}}
{{< /tabs >}}

To confirm, get the sequence again: its `sequence_tags` include the new tag.
Use the same tag for every demonstration of the same task.
To check a sequence dataset's tags, see [Verify dataset quality](/train/create-a-dataset/#verify-dataset-quality).

## Label a sequence's frames {#label-a-sequences-frames}

A sequence's tags label the whole sequence.
To label what's in each frame, annotate the frame images themselves, the same way as any other image.
The sequence page doesn't have annotation tools, so open the images in the **DATA** tab:

1. Open the sequence from **DATA** > **SEQUENCES**.
1. Select the camera in the resource dropdown, then click **View in data gallery**.
   The **DATA** tab opens, filtered to that camera's images from the sequence's time window.
1. [Tag the images](#tag-images-for-classification) or [draw bounding boxes](#draw-bounding-boxes-for-object-detection) on them.

You can also annotate the images from code with their binary data IDs.

The labels belong to the images, so any sequence that includes an image includes its labels.
When you export a sequence dataset or train on it, each image's current tags and bounding boxes are in the `classifications` and `bounding_boxes` columns of [`binary_data.parquet`](/train/dataset-formats/#binary-data-parquet).

## Troubleshooting

{{< expand "Bounding boxes not saving" >}}

- **Annotation mode not active.** You must click the **Annotate** button before
  drawing boxes. Without annotation mode, click-and-drag does nothing.
- **No label selected.** You must select or create a label before drawing a
  bounding box. If no label is selected, the box will not persist.
- **Box too small.** Very small bounding boxes (a few pixels) may not register.
  Draw boxes that clearly encompass the object.

{{< /expand >}}

{{< expand "Tags applied to wrong images" >}}

- **Remove incorrect tags.** In the Viam app, click the image, find the tag in
  the Tags section, and click the **x** next to it to remove it.
- **Programmatically remove tags.** Use `remove_tags_from_binary_data_by_ids`
  in the SDK to remove tags from specific images.

{{< /expand >}}

## What's next

- [Automate annotation](/train/automate-annotation/): speed up labeling by using an existing ML model to generate predictions automatically.
- [Train a vision model with built-in training](/train/train-a-model/): use your labeled dataset to train a classification or object detection model.
- [Train a model with a custom training script](/train/custom-training-scripts/): train on a sequence dataset, such as a robot policy.
