{{- $versions := site.Data.package_versions -}}
Latest stable GitHub releases. Last updated {{ $versions.checked }}.
The CLI, Go SDK, and `viam-server` share the RDK release tag.
{{ range site.Data.packages }}
## {{ .title }}

| Package | Changelog | Released | Update |
| --- | --- | --- | --- |
{{ range .items -}}
{{- $release := index $versions.releases .repo -}}
| [{{ .name }}]({{ .path | absURL }}) | [{{ strings.TrimPrefix "releases/" $release.tag }}]({{ $release.url }}) | {{ $release.date }} | {{ if .command }}`{{ .command }}`{{ with .context }} ({{ . }}){{ end }}{{ else }}[{{ .guide }}]({{ .update | absURL }}){{ end }} |
{{ end -}}
{{ end -}}
