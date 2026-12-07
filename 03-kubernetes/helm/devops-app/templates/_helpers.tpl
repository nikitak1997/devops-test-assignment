{{- define "devops-app.name" -}}
{{- .Chart.Name -}}
{{- end -}}

{{- define "devops-app.fullname" -}}
{{- .Release.Name -}}
{{- end -}}

{{- define "devops-app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "devops-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "devops-app.labels" -}}
{{ include "devops-app.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}
