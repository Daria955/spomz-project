# СПОМЗ — FastAPI backend
Системы предективного обслуживания 
Служит проектом для автоматизации, быстрому решению проблемных технических устройств на заводах

Бэкенд для **системы предиктивного обслуживания металлургического оборудования**.

## Архитектура

Система соответствует SAD: единый сервер с централизованной бизнес-логикой, тремя клиентами и RBAC по ролям `worker`, `master`, `admin`. Все клиенты работают через единый API `/api/v1/*`, а сложные данные для админа отдаются готовой агрегированной моделью.

Слои:
- `app/api` — роутеры и DTO
- `app/services` — бизнес-логика
- `app/models` — ORM-модели
- `app/worker.py` — Celery worker
- `app/middleware` — безопасность и метрики

## Что реализовано

- FastAPI + Swagger
- PostgreSQL
- JWT access token с ограничением срока жизни
- Refresh token flow
- RBAC и ownership
- Валидация DTO с `extra="forbid"`
- Защита от mass assignment через отдельные входные схемы
- Rate limiting для логина, создания заявок и загрузки файлов
- Security headers: CSP, X-Frame-Options, X-Content-Type-Options и др.
- Audit logging
- Redis + Celery queue
- Delayed task для отчётов
- Статус фоновых задач
- Request metrics и тепловая карта hot spots
- CQRS read-side для админской панели
- BFF endpoints для mobile / web / desktop
- Документация по Git flow, PR и коммитам

## Security

### Валидация входных данных
Все входные DTO ограничены по длине и типам. Лишние поля запрещены через `extra="forbid"`.

### Защита от mass assignment
API принимает только заранее описанные схемы. Пользователь не может подложить произвольные поля модели напрямую.

### Ограничение доступа к данным
- worker видит только свои заявки
- master видит только свои задачи
- admin получает административные эндпоинты

### Токены
- `POST /api/v1/auth/login` — выдает `access_token` и `refresh_token`
- `POST /api/v1/auth/refresh` — обновляет пару токенов

### Защита от атак
- rate limiting по IP
- ORM/parameterized access вместо конкатенации SQL
- ограничение размера и расширения загружаемых файлов
- security headers против XSS/clickjacking

## Метрики и тепловая карта

Добавлены:
- `GET /api/v1/metrics/hotspots` — самые горячие маршруты
- `GET /api/v1/metrics/recent` — последние метрики запросов

Собираются:
- маршрут
- метод
- статус ответа
- время выполнения запроса
- client ip
- количество ошибок

## Где CORS
Настройка находится в `app/main.py`, значения берутся из `.env` (`CORS_ORIGINS`).

## Где очередь
- Celery app: `app/worker.py`
- Redis broker/backend: `REDIS_URL`
- delayed task используется при загрузке отчёта

## Быстрый запуск локально

```bash
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Swagger:
- `http://127.0.0.1:8000/docs`

## Через Docker Compose

```bash
docker compose up --build
```

Проверка:
```bash
docker compose ps
docker compose logs --tail=100 api
docker compose logs --tail=100 worker
docker compose logs --tail=50 redis
docker compose logs --tail=50 postgres
```

## Основные маршруты API

### Auth
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`

### Worker
- `POST /api/v1/requests`
- `GET /api/v1/requests/my/active`
- `GET /api/v1/requests/my/history`
- `GET /api/v1/bff/mobile/dashboard`

### Master
- `POST /api/v1/tasks/{task_id}/start`
- `GET /api/v1/tasks/my/active`
- `GET /api/v1/tasks/my/history`
- `POST /api/v1/reports/upload`
- `GET /api/v1/bff/web/dashboard`

### Admin
- `POST /api/v1/users`
- `GET /api/v1/users/masters`
- `GET /api/v1/users/workers`
- `POST /api/v1/equipment`
- `POST /api/v1/tasks/assign`
- `GET /api/v1/reports`
- `GET /api/v1/bff/desktop/dashboard`
- `GET /api/v1/metrics/hotspots`
- `GET /api/v1/metrics/recent`

## Git и процесс разработки

- стратегия веток: `docs/GIT_STRATEGY.md`
- шаблон Pull Request: `.github/PULL_REQUEST_TEMPLATE.md`

Рекомендуемая ветка для этой доработки:
- `feature/security-and-observability`


## Дополнительная документация
- `docs/SECURITY.md` — карта защит и ограничений
- `docs/TASK_COVERAGE.md` — какой пункт задания чем закрыт
- `docs/HEATMAP_AND_GIT_GUIDE.md` — как сделать heatmap и git-процесс


## Локальная сеть и 3 клиента

Если mobile клиент открывает API по IP вашего Mac, добавьте этот IP в `.env` в `ALLOWED_HOSTS`, `CORS_ORIGINS` и `CSRF_TRUSTED_ORIGINS`. Для web/desktop, работающих с `localhost`, уже предусмотрены локальные origin. Swagger использует ослабленный CSP только на `/docs` и `/openapi.json`, а остальной API остаётся под строгими security headers.
