# HEATMAP AND GIT GUIDE

## Что такое тепловая карта
Для backend тепловая карта показывает самые горячие точки системы:
- какие маршруты вызываются чаще,
- какие работают дольше,
- где больше ошибок.

Удобнее всего показывать её как таблицу hot spots:
| Route | Requests | Avg ms | Max ms | Errors | Hot score |
|---|---:|---:|---:|---:|---:|

`Hot score = requests * avg_ms`.

## Как строить в этом проекте
1. middleware `request_metrics` записывает путь, метод, статус, длительность, IP.
2. `metrics_service` агрегирует данные.
3. admin получает их через:
   - `GET /api/v1/metrics/hotspots`
   - `GET /api/v1/metrics/recent`
4. frontend админа отображает таблицу или цветовую карту.

## Как представить преподавателю
- таблица hot spots в admin UI;
- пояснение, что красные маршруты — самые частые/медленные/ошибочные;
- можно добавить цветовую подсветку по `hot_score`.

## Git flow
Рекомендуемая схема:
- `main` — стабильная версия;
- `develop` — основная разработка;
- `feature/*` — отдельные задачи;
- `hotfix/*` — срочные исправления.

Пример:
```bash
git checkout develop
git checkout -b feature/security-hardening
# работа
 git add .
 git commit -m "feat(security): add csrf and object-level guards"
 git push -u origin feature/security-hardening
```

После этого создаётся Pull Request в `develop`, затем `develop` вливается в `main`.
