# Kubernetes — Application Deployment

## Описание

Развёртывание веб-приложения в Kubernetes с использованием Helm.

В качестве Kubernetes-кластера выбран Minikube с Docker driver.

## Архитектура

- Namespace: devops-test.
- Deployment: 3 реплики приложения.
- Service: ClusterIP.
- ConfigMap: передача переменной AUTHOR.
- Ingress Controller: Traefik.
- Ingress: HTTP-доступ к приложению.
- Readiness и Liveness probes: проверка эндпоинта /health.
- Docker-образ: nikitak1997/devops-app:1.0.0.

## Предварительные требования

- Ubuntu 26.04 LTS или Ubuntu 24.04 LTS.
- 4 vCPU.
- 8 ГБ RAM.
- 40 ГБ SSD.
- Docker Engine.
- kubectl.
- Helm.
- Minikube.

Docker Engine устанавливается с помощью Ansible в рамках задания 02-ansible.

## Установка инструментов

Команды приведены для архитектуры Linux amd64.

### Установка kubectl

```bash
curl -LO "https://dl.k8s.io/release/$(curl -Ls https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl

rm kubectl

kubectl version --client
```

### Установка Helm

```bash
curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 -o get_helm.sh

chmod 700 get_helm.sh

./get_helm.sh

rm get_helm.sh

helm version
```

### Установка Minikube

```bash
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64

sudo install minikube-linux-amd64 /usr/local/bin/minikube

rm minikube-linux-amd64

minikube version
```

### Настройка доступа к Docker

Для запуска Minikube с Docker driver необходимо предоставить текущему пользователю доступ к Docker:

```bash
sudo usermod -aG docker "$USER"
```

После выполнения команды необходимо переподключиться к серверу по SSH.

Проверка:

```bash
docker ps
```

Участие в группе docker предоставляет пользователю привилегии, эквивалентные root.

## Подготовка Kubernetes-кластера

Запуск Minikube от обычного пользователя:

```bash
minikube start --driver=docker --cpus=3 --memory=5120
```

Установка Ingress Controller:

```bash
minikube addons enable traefik
```

Проверка состояния кластера:

```bash
minikube status

kubectl get nodes

kubectl get pods -A

kubectl get pods -n kube-system -l app.kubernetes.io/name=traefik

kubectl get ingressclass
```

## Проверка Helm-чарта

Проверка структуры и синтаксиса:

```bash
helm lint helm/devops-app --strict
```

Генерация Kubernetes-манифестов:

```bash
helm template devops-app helm/devops-app \
  --namespace devops-test
```

Данные команды могут выполняться без подключения к Kubernetes-кластеру.

## Развёртывание приложения

Создание отдельного Namespace:

```bash
kubectl apply -f namespace.yaml
```

Установка Helm-релиза:

```bash
helm upgrade --install devops-app helm/devops-app \
  --namespace devops-test \
  --wait --timeout 5m
```

## Проверка ресурсов

```bash
kubectl get pods,deploy,svc,ingress,cm -n devops-test

kubectl rollout status deployment/devops-app -n devops-test

helm list -n devops-test
```

Ожидаемый результат:

- Deployment имеет 3 доступные реплики.
- Все Pod находятся в статусе Running и готовы принимать трафик.
- Service имеет тип ClusterIP.
- Созданы ConfigMap и Ingress.
- Helm-релиз находится в статусе deployed.

## Проверка доступности приложения

Проверка через Ingress выполняется непосредственно на VM с Minikube:

```bash
curl -H "Host: devops-app.local" http://$(minikube ip)/

curl -H "Host: devops-app.local" http://$(minikube ip)/health
```

Проверка распределения запросов между репликами:

```bash
for i in {1..9}; do
  curl -s -H "Host: devops-app.local" \
    http://$(minikube ip)/ | grep Hostname
done
```

Проверка эндпоинта метрик:

```bash
curl -H "Host: devops-app.local" http://$(minikube ip)/metrics
```

## Особенности реализации

- RollingUpdate обеспечивает постепенное обновление приложения.
- maxSurge: 1 — допускается создание одной дополнительной реплики при обновлении.
- maxUnavailable: 0 — сохранение количества доступных реплик при штатном обновлении.
- Requests используются для планирования ресурсов.
- Limits ограничивают потребление ресурсов контейнерами.
- SecurityContext обеспечивает запуск контейнеров без root-привилегий.
- Checksum-аннотация инициирует обновление Pod при изменении ConfigMap через Helm.
- Параметры приложения централизованно управляются через values.yaml.
- Переиспользуемые шаблоны вынесены в _helpers.tpl.

## Диагностика

```bash
kubectl get events -n devops-test \
  --sort-by=.metadata.creationTimestamp

kubectl describe deployment devops-app -n devops-test

kubectl logs -n devops-test \
  -l app.kubernetes.io/name=devops-app \
  --tail=100

kubectl get endpointslices -n devops-test

kubectl describe ingress devops-app -n devops-test
```

## Удаление приложения

```bash
helm uninstall devops-app -n devops-test
```

Удаление Namespace:

```bash
kubectl delete namespace devops-test
```

Остановка Minikube:

```bash
minikube stop
```

Полное удаление локального кластера:

```bash
minikube delete
```

## Статус тестирования

- Проверка Helm lint выполнена успешно.
- Генерация Kubernetes-манифестов выполнена успешно.
- Приложение успешно развёрнуто в Minikube.
- Все три реплики находятся в состоянии Running и Ready.
- Доступ к приложению через Ingress Controller Traefik проверен.
- Распределение запросов между репликами проверено.
- Эндпоинты /health и /metrics доступны.

## Официальная документация

- Kubernetes: https://kubernetes.io/docs/
- Helm: https://helm.sh/docs/
- Minikube: https://minikube.sigs.k8s.io/docs/
