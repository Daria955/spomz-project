# Стратегия веток

## Ветки
- `main` — только стабильный код
- `develop` — интеграционная ветка
- `feature/<task-name>` — отдельная ветка под каждую задачу
- `hotfix/<issue-name>` — срочные исправления

Прямые коммиты в `main` запрещены.

## Поток работы
1. Создать ветку от `develop`: `feature/security-refresh-rate-limit`
2. Сделать маленькие осмысленные коммиты
3. Открыть Pull Request в `develop`
4. После ревью влить PR
5. В `main` попадает только протестированный код

## Стандарт сообщений коммитов
Использовать Conventional Commits:
- `feat(auth): add refresh token flow`
- `fix(report): validate uploaded file extension`
- `docs(readme): add security section`
- `refactor(metrics): extract request timing middleware`
- `chore(git): add pull request template`

Формат:
`<type>(<scope>): <message>`

Типы:
- `feat`
- `fix`
- `docs`
- `refactor`
- `test`
- `chore`

## Что должно быть в Pull Request
- что реализовано
- зачем это изменение
- как проверить
- что изменилось в API / БД / очередях
