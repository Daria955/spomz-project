# Что показать преподавателю

## 1. Основная сущность с 4 состояниями
- `requests.status`: Создана → Назначена → В работе → Выполнена

## 2. Транзакция
- endpoint: `POST /api/v1/tasks/assign`
- создаёт `task`
- меняет `request.status`
- меняет `user.master_status`

## 3. JWT
- endpoint: `POST /api/v1/auth/login`

## 4. RBAC
- зависимости в `app/api/deps.py`

## 5. Ownership
- worker видит только свои заявки
- master видит только свои задачи

## 6. ORM optimization
- eager: `Equipment.sensors`, `User.role`
- lazy: `Task.reports`, `Equipment.requests`

## 7. Logging
- таблица `audit_logs`

## 8. Queue + Worker + delayed task
- Redis + Celery
- `POST /api/v1/reports/upload`
- задача ставится с `countdown=15`

## 9. Статус задачи
- `GET /api/v1/jobs/{celery_task_id}`

## 10. CQRS
- write: обычные таблицы
- read: `equipment_dashboard_read`
- raw SQL: `desktop_dashboard_query`

## 11. BFF
- `/api/v1/bff/mobile/dashboard`
- `/api/v1/bff/web/dashboard`
- `/api/v1/bff/desktop/dashboard`

## 12. Domain Events
- `task.assigned`
- `task.completed`
