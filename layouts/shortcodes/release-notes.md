[Latest package versions]({{ "releases/versions.md" | absURL }})
{{ range partial "release-months.html" . }}
## {{ .month }}
{{ range .notes }}
### [{{ .title }}]({{ $.Page.Permalink }}#{{ .id }})

**{{ delimit .interfaces ", " }}**{{ with .tags }} · {{ delimit . ", " }}{{ end }}{{ if .module }} · `{{ .module }}` v{{ .version }}{{ end }} · {{ if .released }}Released {{ .released }}{{ else }}Documented {{ .documented }}{{ end }}

{{ .use_case }}

{{ .details }}

{{ range $i, $link := .links }}{{ if $i }} · {{ end }}[{{ .label }}]({{ .path | absURL }}){{ end }}
{{ end -}}
{{ end -}}
