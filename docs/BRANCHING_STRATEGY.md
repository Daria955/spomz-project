# Стратегия веток проекта СПОМЗ

## Цель

Стратегия веток используется для управления разработкой как процессом.  
Проект использует разделение стабильной версии, текущей разработки и отдельных задач.

## Основные ветки

### main

`main` — стабильная версия проекта.

Правила:

- напрямую в `main` коммитить запрещено;
- изменения попадают в `main` только через Pull Request;
- в `main` попадает только проверенный код;
- перед сдачей проекта именно `main` считается финальной версией.

### develop

`develop` — ветка текущей разработки.

Правила:

- все рабочие ветки создаются от `develop`;
- готовые задачи вливаются обратно в `develop`;
- `develop` должен оставаться рабочим;
- перед сдачей из `develop` создаётся `release/*`.

## Рабочие ветки

### feature/*

Используются для новой функциональности.

Примеры:

- `feature/backend-jwt-auth`
- `feature/mobile-create-request`
- `feature/web-master-tasks`
- `feature/desktop-delete-employees`

### fix/*

Используются для исправления ошибок.

Примеры:

- `fix/mobile-timeout`
- `fix/desktop-network-error`
- `fix/email-validation`

### security/*

Используются для задач безопасности.

Примеры:

- `security/rate-limiting`
- `security/cors-csrf-protection`
- `security/jwt-refresh-token`

### docs/*

Используются для документации.

Примеры:

- `docs/branching-strategy`
- `docs/readme-update`
- `docs/security-description`

### release/*

Используются для подготовки версии к сдаче.

Пример:

- `release/v1.0-demo`

### hotfix/*

Используются для срочного исправления ошибок в `main`.

Пример:

- `hotfix/login-500-error`

## Схема работы над задачей

1. Обновить `develop`:

```bash
git checkout develop
git pull origin develop

