---
linkTitle: "Deploy files"
title: "Deploy files to machines"
weight: 33
layout: "docs"
type: "docs"
description: "Upload configuration, calibration data, model files, and other files to the Viam registry, and deploy them to machines as versioned packages."
capabilities: ["fleet-deployment"]
diataxis: how-to
date: "2026-12-10"
---

Upload configuration files, calibration data, robot model files, or any other files to the Viam registry, and deploy them to one machine or a whole fleet.
Each machine downloads the files and unpacks them into a folder, and component and service attributes point at that folder.
Nothing else is installed or run on the machine.

## How files work {#how-files-work}

Files are a registry item type, alongside modules, ML models, and training scripts.
A file item belongs to your organization and has a name, an optional description, and one or more versions.
Each version is one `.tar.gz` archive of the files you uploaded, stored as an `archive` package.

When a machine's config lists a file item in its `packages` list, `viam-server` downloads the version the config asks for and unpacks it on the machine.
Attributes refer to the unpacked folder with the placeholder `${packages.archive.<name>}`, where `<name>` is the package's `name` in the config.
`viam-server` replaces the placeholder with the folder's path on that machine, so the same config works on every machine that uses it.

Every `archive` package is a file item, whether you upload it in the Viam app, with the CLI, or through the API, as long as no other registry item in your organization uses its name.

## Prerequisites {#prerequisites}

- A machine, or a [fragment](/fleet/reuse-configuration/) for a fleet of machines.
- Write access to your organization.

## 1. Upload files {#upload-files}

{{< tabs >}}
{{% tab name="Viam app" %}}

1. In the [Viam app](https://app.viam.com), go to the **FLEET** page and click the **FILES** tab.
1. Click **Create files**.
1. Drag files or folders into the dialog, or click to choose them.
   The dialog shows the files as a tree; remove any you don't want.
   The app skips `.DS_Store` and `Thumbs.db` files.
1. Enter a **Name**.
   The dialog suggests one from the folder or first file you added.
1. Optionally, enter a **Description**.
1. Keep the suggested **Version**, `1.0.0`, or enter another [semantic version](https://semver.org/).
1. Click **Create**.

The app bundles the files into one archive and uploads it as a private file item.
Uploads from the browser are limited to 100 MB; use the CLI for larger files.

{{% /tab %}}
{{% tab name="CLI" %}}

1. Archive the files, not the folder that holds them, so the files sit at the top level of the archive:

   ```sh {class="command-line" data-prompt="$"}
   tar -czf calibration-data.tar.gz -C ./calibration-data .
   ```

   On macOS, run `tar` with `COPYFILE_DISABLE=1` to keep it from adding hidden `._` metadata files to the archive.

1. Upload the archive as an `archive` package:

   ```sh {class="command-line" data-prompt="$"}
   viam packages upload --path=calibration-data.tar.gz --org-id=<org-id> --name=calibration-data --version=1.0.0 --type=archive
   ```

The first upload under a name creates a private file item, and each later upload under that name adds a version to it.
Use a name that no other registry item in your organization uses, such as a module or ML model.
If the name is taken, the upload still succeeds but doesn't create a file item, and the files don't appear on the **FILES** tab.
Upload the archive again under an unused name.
For every flag, see [`packages upload`](/cli/reference/#packages-upload).

{{% /tab %}}
{{< /tabs >}}

Versions must be semantic versions, such as `1.2.3`, and each version can be uploaded only once.
Prerelease and build suffixes, such as `1.3.0-beta.1`, are allowed.
The app rejects any other version with `file versions must be semantic versions, such as 1.2.3`.

The file item appears on the **FILES** tab and in the registry, with the **Files** type.
To see a version's contents, click the item's name on the **FILES** tab, then choose a version under **Version history**.

## 2. Add the files to a machine {#add-the-files-to-a-machine}

Add the file item to a machine's config or to a fragment:

- **From the builder:** on the machine's or fragment's **CONFIGURE** tab, click **+**, select **Blocks**, search for the file item, and add it.
- **From the registry:** on the file item's page, click **Add to machine** and choose the machine part.
- **Upload and add in one step:** on the machine's or fragment's **CONFIGURE** tab, click **+** and select **Add new files**.
  The dialog is the one from [Upload files](#upload-files); click **Create and add** to upload the files and add them to the config.

The file item appears in the **Files** section of the builder's sidebar.
Click **Save**.

Adding a file item adds an entry like this to the config's `packages` list:

```json
"packages": [
  {
    "name": "calibration-data",
    "package": "<org-id>/calibration-data",
    "type": "archive",
    "version": "latest"
  }
]
```

`name` is the name the placeholder uses on this machine, and `package` is the file item's ID: your organization ID and the item's name.
If the machine already has a resource or package with the item's name, the builder gives the package a different `name`.

On the machine's **CONFIGURE** tab, the file item's card shows whether the machine has downloaded the files.

## 3. Point attributes at the files {#point-attributes-at-the-files}

Set a component's or service's attribute to the path of a file in the package, written as `${packages.archive.<name>}/<path-in-archive>`:

```json
"attributes": {
  "calibration_file": "${packages.archive.calibration-data}/camera-intrinsics.json"
}
```

The file item's card on the **CONFIGURE** tab lists the package's contents.
Click the copy button next to a file to copy its reference, or copy the placeholder for the whole folder.

Write the placeholder with its `archive` type.
A placeholder with no type, such as `${packages.calibration-data}`, refers to an ML model package, and fails for a file item.

## 4. Choose how the machine follows new versions {#choose-how-the-machine-follows-new-versions}

On the file item's card, choose which versions the machine uses, the same way you pin a module's version:

<!-- prettier-ignore -->
| Option | `version` in the config | The machine uses |
| ------ | ----------------------- | ---------------- |
| **Patch (X.Y.Z)** | `1.2.3` | Exactly that version. |
| **Minor (X.Y.\*)** | `~1.2` | The highest `1.2.x` version. |
| **Major (X.\*.\*)** | `^1` | The highest `1.x.x` version. |
| **Latest** | `latest` | The highest version without a prerelease suffix. This is the default. |
| **Latest with Prerelease** | `latest-with-prerelease` | The highest version, including prereleases. |

With any option other than an exact version, the machine picks up a new matching version on its next config sync after you upload it, and resources that use the files reconfigure.
Pin an exact version when the files must not change under running code.
To control when machines pick up new versions, see [Manage versions](/fleet/manage-versions/).

## Update files {#update-files}

1. On the **FILES** tab, open the file item's actions menu and click **Upload new version**.
   With the CLI, upload a new archive with the same `--name`.
1. Add the files.
   A new version replaces the whole archive, so add every file the version needs, not only the ones that changed.
1. Keep the suggested **Version**, the next patch version, or enter a higher one.
1. Click **Upload version**.

Each machine that follows new versions downloads the new version on its next config sync.
For machines pinned to an exact version, change the version on the file item's card, or in the fragment, and save.

## Download files {#download-files}

To download a version of a file item, open the item's page from the **FILES** tab or the registry, click the **...** (**File actions**) menu, and click **Download**.
Choose a **Version**, then click **Download** to save that version as a `.tar.gz` archive.
The dialog selects the version a machine set to **Latest** would use.
You must be logged in, and the file item must have at least one version.

To download a version with the CLI, run `viam packages export` with `--type=archive`:

```sh {class="command-line" data-prompt="$"}
viam packages export --type=archive --org-id=<org-id> --name=calibration-data --version=latest --destination=.
```

The CLI saves the archive as `<destination>/<version>/<name>.tar.gz`.
For every flag, see [`packages export`](/cli/reference/#packages-export).

## Rename files {#rename-files}

On the file item's page, click the **...** (**File actions**) menu, click **Rename**, enter the new name, and click **Rename**.
You need write access to the organization that owns the item.

Machines and fragments that use the item under its old name keep working without config changes, and keep getting new versions.
The old name stays reserved for the renamed item:

- You can't create a new file item under the old name in the Viam app.
- `viam packages upload --type=archive` under the old name adds a version to the renamed item.

## Delete files {#delete-files}

On the **FILES** tab, open the file item's actions menu and click **Delete**.
Deleting a file item deletes all its versions and can't be undone.
You can't delete a file item that a machine's config still uses: remove it from every machine first.

## Related pages {#related-pages}

- [Reuse configuration with fragments](/fleet/reuse-configuration/) to deploy the same files to many machines
- [Simulate hardware the simulator doesn't include](/simulate/add-a-robot-model/) for an example that deploys robot model files
- [Deploy software](/fleet/deploy-software/) to deploy modules
- [Deploy ML models](/fleet/deploy-ml-models/) to deploy trained ML models
