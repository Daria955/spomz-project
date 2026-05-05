# TASK COVERAGE

## Клиент-серверная архитектура
Клиенты работают только через единый backend API `/api/v1/*`.
Серверная часть слоистая: `api -> schemas -> services -> models/db`.

## Пункт 1
- основная сущность: `Request`
- 4 состояния: `Создана -> Назначена -> В работе -> Выполнена`
- транзакция назначения реализована в `app/services/task_service.py`
- JWT и access code: `app/api/endpoints/auth.py`, `app/services/auth_service.py`

## Пункт 2
- RBAC: `app/api/deps.py`
- ownership: `app/services/ownership.py`, `app/services/job_service.py`
- eager/lazy loading: `app/models/*`, `app/services/equipment_service.py`
- audit log: `app/services/audit.py`
- queue/worker/delayed task: `app/worker.py`, `app/services/report_service.py`
- job tracking: `app/api/endpoints/jobs.py`, `app/models/background_job.py`

## Пункт 3
- единый backend API: `app/api/api.py`
- разные сценарии для клиентов: `/bff/mobile`, `/bff/web`, `/bff/desktop`
- синхронизация: единая БД + read model + queue

## Пункт 4
- CQRS read model: `equipment_dashboard_read`
- raw SQL: `app/services/cqrs_service.py`
- domain events: `task.assigned`, `task.completed`

## Пункт 5
- Git strategy: `docs/GIT_STRATEGY.md`
- PR template: `.github/PULL_REQUEST_TEMPLATE.md`
- heatmap / hotspots: `app/middleware/request_metrics.py`, `app/services/metrics_service.py`, `app/api/endpoints/metrics.py`

## Пункт 6
- strict validation DTO: `app/schemas/*`
- refresh token: `app/models/refresh_token.py`, `app/services/auth_service.py`
- CSRF/Origin/Host/Headers: `app/middleware/*`
- rate limiting: `app/services/rate_limit.py`
- upload hardening: `app/services/file_validation.py`, `app/services/report_service.py`
