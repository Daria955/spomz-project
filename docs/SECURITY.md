# SECURITY

## Что закрыто
- JWT access token с коротким TTL
- Refresh token rotation с отзывом старого токена
- RBAC по ролям `admin`, `master`, `worker`
- ownership / object-level access control для заявок, задач и фоновых job
- защита от IDOR для `jobs/{celery_task_id}` и связанных пользовательских данных
- CSRF-защита для браузерного cookie-flow: `Origin` + double submit token
- rate limiting для login, refresh, создания заявок и upload
- security headers: CSP, frame deny, nosniff, referrer policy, permissions policy
- проверка Host и опциональное принуждение HTTPS
- защита upload по размеру, расширению и сигнатуре файла
- ORM вместо опасной SQL-конкатенации
- audit logging входов и ключевых действий

## IDOR
Каждый endpoint должен либо:
1. работать только для `admin`,
2. работать по ownership,
3. работать по явно разрешённой роли.

Критичная точка `GET /api/v1/jobs/{celery_task_id}` закрыта авторизацией и ownership через `BackgroundJob.created_by_user_id`.

## CSRF
Основной безопасный сценарий — Bearer token в `Authorization` header`.
Для browser-flow добавлены:
- trusted origins,
- CSRF cookie,
- header `X-CSRF-Token`,
- double-submit validation.

## Что ещё можно усилить
- WAF / reverse proxy rate limiting
- антивирусная проверка файлов
- отдельная сессионная модель устройств
- выключение `/docs` и `/openapi.json` на production
