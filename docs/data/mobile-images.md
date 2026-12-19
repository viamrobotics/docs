---
linkTitle: "Images on mobile"
title: "Browse and organize images on your phone"
weight: 31
layout: "docs"
type: "docs"
description: "Find a JPEG or PNG in the Viam mobile app, tag it, and verify that it belongs to a training dataset."
capabilities: ["mobile-app", "datasets", "data-storage"]
diataxis: how-to
---

Use the **Data** tab in the [Viam mobile app](/monitor/mobile-app/) to browse JPEG and PNG images stored in the cloud.
For example, you can collect a photo of a dented can during an inspection and add it to a training dataset before you leave the site.

Use an account with permission to upload and tag images and manage datasets, such as an [organization owner](/organization/rbac/).

## Find an uploaded image

1. [Upload a photo of a dented can](/data/capture-sync/upload-other-data/#upload-images-with-the-mobile-app) and note the organization, location, and machine you used.
1. In the same organization, tap **Data** > **Images**.
1. Tap the filter icon, choose the **Location** and **Machine**, then tap **Apply**.
   Tap the thumbnail to open the photo.

If the photo is missing, tap **Clear** in the filter panel to remove any active filters, then pull down to refresh.
Check the organization, confirm the upload finished, and add one filter at a time.
A **Dataset** or **Tags** filter can hide a new image until you add it to that dataset or give it that tag.

## Tag the image and add it to a dataset

1. Under **Tags**, enter `dented` in **Add a tag** and tap **+**.
   The tag describes the whole image. To mark the dent's position, [draw a bounding box](/train/annotate-data/) in the web app.
1. Under **Datasets**, tap **Choose or create dataset** and enter `can-inspection`.
   Tap the matching binary dataset, or tap **Create new dataset** if there are no matches.
1. Check that `can-inspection` appears under **Datasets** on the image.
1. Return to **Images**, clear the filters, then filter by **Dataset** and select `can-inspection`.
   Tap **Apply** and confirm the photo appears.
   To find only dented cans in that dataset, also enter `dented` under **Tags**, press Enter, and tap **Apply**.

To remove just this photo from the dataset, open the photo and tap **×** next to `can-inspection`.
The photo stays in cloud storage and in any other datasets.
To remove the tag, tap **×** next to `dented` under **Tags**. This leaves dataset membership unchanged.

## Manage datasets

Open **Data** > **Datasets** in the organization that owns the images.
To change an existing dataset, tap **...** next to its name.

| Task   | Steps                                                                              | Result                                                                                        |
| ------ | ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Create | Tap **Create dataset**, enter a name, and tap **Create**.                          | Creates an empty binary dataset.                                                              |
| Rename | Tap **Rename**, enter a new name, and tap **Save**.                                | Changes the name for everyone in the organization. The images stay in the dataset.            |
| Merge  | Tap **Merge**, choose another binary dataset, enter a new name, and tap **Merge**. | Creates a third dataset containing images from both originals. Both originals stay unchanged. |
| Delete | Tap **Delete**, check the dataset name, and confirm **Delete**.                    | Removes the dataset and its links to images and trained models. The images and models remain. |

**Merge** appears when there is another binary dataset to combine with the first.
For sequence datasets and other training workflows, see [Create a dataset](/train/create-a-dataset/).
