{{- /* Markdown mirror of the Release Notes Hub (releases-hub.html),
     built from the same data/releases_*.yaml files so AI agents and feeds
     get clean, structured release notes at /releases.md. */ -}}
{{- $h := site.Data.releases_highlights -}}
{{- $v := site.Data.releases_versions -}}
{{- $r := site.Data.releases_registry -}}
{{- with $h.spotlight }}
{{- $docsPage := site.GetPage .docs_path }}

## Spotlight: {{ .title }}

*{{ .badge }} · {{ .area_label }} · {{ .date }}*

{{ .summary }}

{{- range .bullets }}
- {{ . }}
{{- end }}

- [{{ .docs_label }}]({{ $docsPage.Permalink }})
{{- end }}

## Product highlights
{{- $prevMonth := "" }}
{{- range $h.highlights }}
{{- $docsPage := site.GetPage .docs_path }}
{{- if ne .month $prevMonth }}

### {{ .month }}
{{- $prevMonth = .month }}
{{- end }}

#### {{ .title }}

*{{ .badge }} · {{ .area_label }} · {{ .date }}{{ with .surface }} · {{ . }}{{ end }}*

{{ .summary }}
{{- with .impact }}

**Customer value:** {{ . }}
{{- end }}

- [{{ .docs_label }}]({{ $docsPage.Permalink }})
{{- end }}

## Latest releases (last synced {{ $v.last_synced }})
{{- range $v.groups }}

### {{ .title }}

| Package | Version | Released | Release notes | Docs |
| --- | --- | --- | --- | --- |
{{- range .items }}
{{- $dp := site.GetPage .docs_path }}
| {{ .name }} (`{{ .repo }}`) | `{{ .version }}` | {{ .released }} | [GitHub Releases]({{ .release_url }}) | [Docs]({{ $dp.Permalink }}) |
{{- end }}
{{- end }}

{{- with $r }}

## {{ .title }}

{{ .description }}
{{ range .items }}
- **{{ .name }}** (`{{ .module_id }}`, {{ .category }} · {{ .status }}): {{ .description }} ([View in Registry]({{ .url }}))
{{- end }}
{{- end }}
