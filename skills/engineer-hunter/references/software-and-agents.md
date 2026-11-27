# Линза: ПО, веб-сервис, AI-агент и цифровой продукт

## 1. Паспорт

Задача и пользователь; форм-фактор (сайт, SaaS, desktop/mobile, бот, CLI, API, SDK, MCP, extension); deployment (local/cloud/hybrid); лицензия; версия/build/commit/date наблюдения; основные сценарии.

## 2. Наблюдаемое поведение

Для каждого сценария: начальное состояние → действие → видимый результат → изменение состояния/данных → ошибки и границы. Различай пассивное наблюдение и активные действия. Запись/удаление/отправка/оплата требуют отдельного разрешения и тестовой среды.

## 3. Архитектура

Строй цепочку `вход → UI/API → обработка/оркестрация → модель/сервис → инструменты/интеграции → хранилище → выход/уведомление`.

Опиши только подтверждённые элементы: frontend/backend/БД/очереди/события/API/auth/model/retrieval/memory/MCP/webhooks/polling/storage/deployment. Отделяй наблюдаемую архитектуру от предположения.

## 4. Функции и UX

Для функции фиксируй цель/триггер, вход, шаги/ветвления, состояние/feedback в UI, выход, ошибки/повтор/отмену, права/опасные действия и Evidence (страницы, сетевой трафик, код, runtime capture, тесты).

## 5. Источники кода и инструменты

- Для обычного репозитория сначала README, структура, entrypoints, dependencies, tests, config, migrations, workflows, docs, commits/issues/PR; зафиксируй branch и commit SHA.
- Для закрытого/упакованного приложения, APK, ASAR, binary или firmware — профильный reverse engineering.
- REA (`https://github.com/morluto/rea`) — специализированная ветка для бинарников, JS/Electron, Android, firmware, сетевых/runtime наблюдений и Evidence bundles. Читай актуальный SKILL и references; проверяй реальные MCP tools/schema и release boundary.
- Static analysis не доказывает runtime-поведение. Отсутствие строки в частичном анализе не доказывает отсутствия функции.
- Browser capture фиксирует конкретные действия и наблюдения. Не заявляй, что агент нажал кнопку, если был только пассивный просмотр.

## 6. Инженерный teardown

Для переносимых решений используй цепочку:

`source evidence → observation → mechanism → destination problem → transfer conditions → adaptation → validation`.

Вердикты: `ADOPT`, `EXPERIMENT`, `CANDIDATE`, `BACKLOG`, `REJECT`, `REVIEW_REQUIRED`. Не переносить фичу без механизма, fit, цены, зависимостей, безопасности и плана проверки.

## 7. Актуальность

Сравни версии, dependencies, deprecations, releases и актуальные альтернативы. Каждое утверждение «устарело» должно иметь датированный источник.
