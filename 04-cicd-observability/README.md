# CI/CD and Observability

## 1. Описание

В рамках данного этапа реализованы автоматизация сборки, публикации и развёртывания приложения, а также конфигурация мониторинга Kubernetes.

Используемые инструменты:

- GitHub Actions
- Docker Hub
- Helm
- Minikube
- Prometheus Operator
- Prometheus
- Grafana
- Alertmanager
- Node Exporter
- Kube State Metrics

## 2. Структура проекта

```text
.github/
└── workflows/
    └── ci-cd.yml

04-cicd-observability/
├── README.md
├── dashboards/
│   └── devops-app.json
└── monitoring/
    ├── values.yaml
    ├── servicemonitor.yaml
    └── prometheusrule.yaml
```

## 3. CI/CD pipeline

Pipeline запускается при:

- Push в ветку main.
- Pull Request в ветку main.
- Ручном запуске через workflow_dispatch.

Pipeline состоит из трёх jobs:

### Validate

- Проверка Helm-чарта через helm lint.
- Генерация Kubernetes-манифестов через helm template.

### Build

- Сборка Docker-образа приложения.
- Авторизация в Docker Hub.
- Публикация образа с тегами latest и SHA коммита.

При Pull Request выполняется сборка без публикации образа.

### Deploy

- Подключение к удалённой VM по SSH.
- Копирование Helm-чарта.
- Развёртывание приложения в Minikube через helm upgrade --install.
- Использование SHA коммита в качестве тега образа.
- Проверка статуса Deployment.

Автоматическое развёртывание выполняется только для ветки main при DEPLOY_ENABLED=true, за исключением событий Pull Request.

## 4. GitHub Secrets и Variables

Настройки находятся в разделе Settings → Secrets and variables → Actions.

### Secrets

| Название | Назначение |
|---|---|
| DOCKERHUB_USERNAME | Имя пользователя Docker Hub |
| DOCKERHUB_TOKEN | Токен для публикации образов |
| VM_SSH_PRIVATE_KEY | Приватный SSH-ключ для подключения к VM |

### Variables

| Название | Назначение |
|---|---|
| DEPLOY_ENABLED | Включение автоматического деплоя |
| VM_HOST | IP-адрес удалённой VM |
| VM_USER | Пользователь удалённой VM |
| VM_SSH_KNOWN_HOSTS | Проверенный публичный ключ SSH-сервера в формате known_hosts |

Приватные ключи и токены не хранятся в репозитории.

До подготовки целевой инфраструктуры используется DEPLOY_ENABLED=false.

После подготовки инфраструктуры и настройки SSH-доступа
необходимо установить DEPLOY_ENABLED=true.

## 5. Предварительные требования

На целевой VM должны быть установлены:

- Docker Engine.
- kubectl.
- Helm.
- Minikube.

Minikube должен быть запущен, а приложение развёрнуто согласно инструкции из каталога 03-kubernetes.

Пользователь, используемый для автоматического деплоя, должен иметь доступ к Minikube и его kubeconfig.

Все последующие команды выполняются из корневого каталога репозитория на целевой VM.

## 6. Установка kube-prometheus-stack

Добавление Helm-репозитория:

```bash
helm repo add prometheus-community \
  https://prometheus-community.github.io/helm-charts

helm repo update
```

Установка стека мониторинга:

```bash
helm upgrade --install monitoring \
  prometheus-community/kube-prometheus-stack \
  --kube-context minikube \
  --namespace monitoring \
  --create-namespace \
  -f 04-cicd-observability/monitoring/values.yaml \
  --wait \
  --timeout 10m
```

Проверка компонентов:

```bash
kubectl --context minikube get pods -n monitoring

kubectl --context minikube get svc -n monitoring
```

Конфигурация предусматривает ограничение ресурсов компонентов, хранение метрик до двух дней и сбор метрик с интервалом 15 секунд.

Для тестового окружения постоянное хранилище метрик не предусмотрено.

## 7. Настройка сбора метрик

Приложение предоставляет метрики через эндпоинт /metrics с использованием библиотеки prometheus-fastapi-instrumentator.

Для автоматического обнаружения целей используется ServiceMonitor.

```bash
kubectl --context minikube apply \
  -f 04-cicd-observability/monitoring/servicemonitor.yaml
```

Проверка:

```bash
kubectl --context minikube get servicemonitor \
  devops-app -n monitoring

kubectl --context minikube describe servicemonitor \
  devops-app -n monitoring
```

ServiceMonitor обнаруживает Service приложения в namespace devops-test по меткам и имени порта.

Prometheus собирает метрики непосредственно с обнаруженных endpoints приложения.

## 8. Настройка алертинга

Применение PrometheusRule:

```bash
kubectl --context minikube apply \
  -f 04-cicd-observability/monitoring/prometheusrule.yaml
```

Проверка:

```bash
kubectl --context minikube get prometheusrule \
  devops-app-alerts -n monitoring
```

Настроены следующие алерты:

| Алерт | Условие | Severity |
|---|---|---|
| ApplicationTargetDown | Ошибка сбора метрик с обнаруженной цели | critical |
| ApplicationTargetsMissing | Отсутствие всех целей приложения | critical |
| ApplicationReadinessFailed | Количество готовых реплик меньше желаемого | warning |

Алерты переходят в состояние Firing, если условие выполняется непрерывно в течение двух минут.

Для обработки алертов используется Alertmanager. Внешние каналы уведомлений не настроены.

## 9. Grafana Dashboard

Дашборд хранится в репозитории в формате JSON.

Для автоматического импорта используется Grafana Sidecar, обнаруживающий ConfigMap с меткой grafana_dashboard=1.

Создание ConfigMap:

```bash
kubectl --context minikube create configmap devops-app-dashboard \
  --from-file=04-cicd-observability/dashboards/devops-app.json \
  --namespace monitoring \
  --dry-run=client -o yaml |
kubectl --context minikube apply -f -
```

Добавление метки:

```bash
kubectl --context minikube label configmap devops-app-dashboard \
  grafana_dashboard=1 \
  --namespace monitoring \
  --overwrite
```

Дашборд DevOps Application - Golden Signals содержит следующие панели:

| Golden Signal | Метрика |
|---|---|
| Traffic | HTTP Requests per second |
| Latency | HTTP request duration p95 |
| Errors | HTTP 5xx percentage |
| Saturation | CPU usage / limit |
| Saturation | Memory usage / limit |

Отношение потребления CPU и памяти к установленным лимитам
используется как косвенный показатель насыщения ресурсов приложения.

Служебные запросы к эндпоинтам /health и /metrics исключены
из графиков HTTP-трафика, задержек и ошибок.

## 10. Локальная проверка

Проверка Helm-чарта:

```bash
helm lint 03-kubernetes/helm/devops-app --strict

helm template devops-app 03-kubernetes/helm/devops-app \
  --namespace devops-test
```

Локальная сборка Docker-образа:

```bash
docker build -t devops-app:local ./01-application
```

Проверка состояния приложения после деплоя:

```bash
kubectl get pods -n devops-test

kubectl rollout status deployment/devops-app -n devops-test

kubectl get deployment devops-app -n devops-test \
  -o jsonpath='{.spec.template.spec.containers[0].image}'
```

## 11. Доступ к интерфейсам мониторинга

Prometheus:

```bash
kubectl port-forward -n monitoring \
  svc/monitoring-kube-prometheus-prometheus 9090:9090
```

Grafana:

```bash
kubectl port-forward -n monitoring \
  svc/monitoring-grafana 3000:80
```

При работе с удалённой VM используется SSH-туннель:

```bash
ssh -N \
  -L 3000:127.0.0.1:3000 \
  -L 9090:127.0.0.1:9090 \
  devops@VM_HOST
```

Интерфейсы доступны по адресам:

- Grafana: http://localhost:3000
- Prometheus: http://localhost:9090

## Результаты выполнения

В ходе практической проверки подтверждены:

- Успешная валидация Helm-чарта.
- Сборка и публикация Docker-образа в Docker Hub.
- Автоматическое развёртывание приложения в Minikube.
- Обновление образа приложения с использованием SHA коммита.
- Сбор метрик Prometheus со всех трёх реплик.
- Отображение всех пяти панелей Grafana.
- Срабатывание алерта ApplicationTargetsMissing
  при остановке всех реплик приложения.

### Grafana — Four Golden Signals

![Grafana Dashboard](скрин%20дашборда.png)

### Успешный прогон CI/CD workflow

![GitHub Actions](Успешное%20выполнение%20CICD%20workflow%20с%20автоматическим%20развёртыванием%20приложения%20в%20Kubernetes.png)
