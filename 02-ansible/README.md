# Ansible — Application Deployment

## Описание

Автоматизированное развёртывание приложения на Ubuntu с использованием Ansible, Docker Compose и NGINX.

## Архитектура

- Docker Engine и Docker Compose v2.
- Три экземпляра приложения из публичного Docker Hub.
- NGINX в качестве reverse proxy и балансировщика нагрузки.
- Контейнеры доступны только через локальные порты 8081, 8082 и 8083.
- Внешний доступ к приложению осуществляется через NGINX на порту 80.

## Роли Ansible

| Роль | Назначение |
|---|---|
| docker | Установка Docker Engine и Docker Compose |
| application | Генерация Docker Compose и запуск контейнеров |
| nginx | Установка и настройка балансировщика |

## Алгоритм балансировки

Используется Round Robin — стандартный алгоритм NGINX.

Данный алгоритм выбран, поскольку экземпляры приложения идентичны, не хранят состояние пользовательских сессий и имеют примерно одинаковую вычислительную нагрузку.

## Развёртывание

Установка необходимых коллекций:

```bash
ansible-galaxy collection install -r requirements.yml
```

Подготовка inventory:

```bash
cp inventory/hosts.ini.example inventory/hosts.ini
```

Указать IP-адрес целевого сервера и SSH-пользователя в inventory/hosts.ini.

Проверка подключения:

```bash
ansible app_servers -m ping
```

Проверка синтаксиса:

```bash
ansible-playbook playbook.yml --syntax-check
```

Запуск плейбука:

```bash
ansible-playbook playbook.yml
```

## Проверка приложения

```bash
curl http://SERVER_IP/
curl http://SERVER_IP/health
```

Проверка распределения запросов между контейнерами:

```bash
for i in {1..9}; do
  curl -s http://SERVER_IP/ | grep Hostname
done
```

Проверка идемпотентности выполняется повторным запуском плейбука:

```bash
ansible-playbook playbook.yml
```
