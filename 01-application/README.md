# DevOps Test Application

## Описание

Веб-приложение на Python FastAPI, упакованное в Docker-образ.

Приложение отображает:
- Hostname контейнера.
- IP-адрес контейнера.
- Имя автора из переменной окружения `AUTHOR`.

Приложение слушает порт `8080` и запускается от непривилегированного пользователя.

## Endpoints

| Endpoint | Назначение |
|---|---|
| `/` | Информация о контейнере |
| `/health` | Проверка работоспособности |
| `/metrics` | Метрики Prometheus |

## Сборка образа

```bash
docker build -t devops-app:1.0.0 .
```

## Запуск контейнера

```bash
docker run -d \
  --name devops-test-app \
  -p 127.0.0.1:18080:8080 \
  -e AUTHOR="Nikita Kalachev" \
  devops-app:1.0.0
```

## Проверка приложения

```bash
curl http://localhost:18080/
curl http://localhost:18080/health
curl http://localhost:18080/metrics
```

## Публикация образа в Docker Hub

```bash
docker login
docker tag devops-app:1.0.0 nikitak1997/devops-app:1.0.0
docker tag devops-app:1.0.0 nikitak1997/devops-app:latest
docker push nikitak1997/devops-app:1.0.0
docker push nikitak1997/devops-app:latest
```

## Скачивание готового образа

```bash
docker pull nikitak1997/devops-app:1.0.0
```

Docker Hub: https://hub.docker.com/r/nikitak1997/devops-app
