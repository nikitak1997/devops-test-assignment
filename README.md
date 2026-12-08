# DevOps Test Assignment

## Описание проекта

Тестовое задание на позицию DevOps Engineer.

В рамках проекта реализован полный цикл работы с контейнеризированным приложением: разработка, автоматизация развёртывания, оркестрация в Kubernetes, CI/CD, мониторинг и алертинг.

## Структура проекта

| Каталог | Описание |
|---|---|
| [01-application](./01-application/) | Веб-приложение FastAPI, Dockerfile и публикация образа в Docker Hub |
| [02-ansible](./02-ansible/) | Автоматизация развёртывания Docker, Docker Compose и NGINX |
| [03-kubernetes](./03-kubernetes/) | Развёртывание приложения в Kubernetes с использованием Helm и Traefik |
| [04-cicd-observability](./04-cicd-observability/) | CI/CD, мониторинг, алертинг и Grafana Dashboard |
| [.github/workflows](./.github/workflows/) | Конфигурация GitHub Actions |

Каждый этап содержит отдельный README с описанием реализации, командами развёртывания и проверки.

## Используемый стек

- **Application:** Python, FastAPI.
- **Containerization:** Docker, Docker Compose v2, Docker Hub.
- **Configuration Management:** Ansible, Jinja2.
- **Load Balancing:** NGINX, Round Robin.
- **Orchestration:** Kubernetes, Minikube, Helm, Traefik.
- **CI/CD:** GitHub Actions.
- **Monitoring:** Prometheus Operator, Prometheus, Grafana, Node Exporter, kube-state-metrics.
- **Alerting:** PrometheusRule, Alertmanager.
- **Infrastructure:** Selectel Cloud, Ubuntu 26.04 LTS.

## Архитектура

### Ansible

NGINX распределяет входящие HTTP-запросы между тремя экземплярами приложения, запущенными через Docker Compose.

### Kubernetes

Приложение развёрнуто в отдельном namespace с использованием Helm. Deployment поддерживает три реплики, доступ к которым осуществляется через ClusterIP Service и Traefik Ingress Controller.

### CI/CD

GitHub Actions выполняет валидацию Helm-чарта, сборку и публикацию Docker-образа, а также автоматическое развёртывание приложения в Kubernetes по SSH с использованием Helm.

### Observability

Prometheus собирает метрики приложения через ServiceMonitor. Grafana отображает Four Golden Signals: Traffic, Latency, Errors и Saturation. Для обнаружения проблем настроены правила алертинга.

## Docker Hub

Публичный репозиторий образов:

https://hub.docker.com/r/nikitak1997/devops-app

## Результаты выполнения

| Этап | Статус |
|---|---|
| 01 — Application | Выполнен |
| 02 — Ansible | Выполнен |
| 03 — Kubernetes | Выполнен |
| 04 — CI/CD and Observability | Выполнен |

Все четыре этапа реализованы и проверены на тестовой инфраструктуре.

Скриншоты Grafana и успешного выполнения CI/CD доступны в документации четвёртого этапа.

## Безопасность

- Запуск приложения от непривилегированного пользователя.
- Ограничение ресурсов контейнеров в Kubernetes.
- Использование SSH-ключей для подключения к инфраструктуре.
- Хранение приватных ключей и токенов в GitHub Secrets.
- Отсутствие учётных данных в исходном коде репозитория.
