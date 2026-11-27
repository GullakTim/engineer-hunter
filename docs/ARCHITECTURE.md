# Архитектура Engineer Hunter

## Идея

Проект состоит из координатора и специализированных модулей. Координатор отвечает за целостность процесса и единый архив; специалисты решают узкие задачи. Это уменьшает размер главного `SKILL.md` и позволяет подгружать только актуальные инструкции.

## Процесс

```text
Запрос / URL / файл / существующий архив
                 |
                 v
          eh-intake-planner
                 |
                 v
       Вопросы, scope, критерии
                 |
                 v
          eh-source-hunter
                 |
                 v
        Источники и extracts
                 |
                 v
        eh-evidence-auditor <------+
                 |                 |
                 v                 |
     Доменные специалисты          |
  +-----------+-------------+      |
  |           |             |      |
Видео      Физический     ПО / digital
анализ     teardown       teardown
  +-----------+-------------+      |
                 |                 |
                 v                 |
        Новые unknowns / ---------+
        дополнительный поиск
                 |
                 v
      eh-market-intelligence
      (спрос, рынок, экономика)
      + eh-competitive-intelligence
      (конкуренты, отзывы, listing/ads/visual lenses)
                 |
                 v
         eh-archive-keeper
                 |
                 v
        Прикладной ответ + досье
```

Это условная последовательность, а не обязательный линейный конвейер. Например, физический продукт может требовать сразу видеометодики и закупок; веб-приложение — browser evidence и software teardown.

## Модули

- `engineer-hunter`: главный координатор и Output Contract.
- `eh-intake-planner`: scope, дерево вопросов, приоритеты, критерии завершения.
- `eh-source-hunter`: добыча источников и fallback routes.
- `eh-evidence-auditor`: provenance, проверки, независимость, конфликты.
- `eh-video-intelligence`: captions, ASR, keyframes, timestamps.
- `eh-physical-engineering`: узлы, материалы, BOM, производство, снабжение.
- `eh-software-teardown`: поведение, архитектура, код, API, runtime, reverse engineering.
- `eh-market-intelligence`: спрос, география, цены, экономика, MVP.
- `eh-competitive-intelligence`: конкурентные product/marketplace/review/search/ads/visual линзы.
- `eh-archive-keeper`: архив и последующие вопросы.

## Human Gate

Не превращай исследование в цепочку бесконечных согласований. Разумные допущения записывай и продолжай. План можно показать, но подтверждение не требуется, если пользователь уже поручил исследование.

Согласование обязательно перед:
- платными API, облачными кредитами и платными Actors;
- установкой или обновлением ПО/расширений;
- входом в аккаунт или использованием авторизованной сессии;
- передачей приватных материалов внешнему сервису;
- действиями, которые публикуют, отправляют, покупают, удаляют или изменяют данные.

## Pipeline и контракты

При большом количестве источников используй независимые блоки: (1) reconnaissance/scanners, (2) raw capture и normalization в knowledge bank, (3) specialist lenses с canonical output contracts, (4) deterministic assembly, schema/citation/freshness verification и archive. Сырьё неизменно; derived summaries ссылаются на raw source IDs. Не допускай, чтобы lens самостоятельно переписывала raw или рассчитывала общий агрегат.

Каждый connector/scanner возвращает status `ok|empty|error|skipped`; coverage `complete|partial|unknown` хранится отдельно. `empty` относится только к заданному query scope; `error` и `skipped` не доказывают отсутствие. Линзы должны явно ставить `applicable:true|false`.

## Модель данных

`Raw source → normalized knowledge bank → Evidence → Claim → Inference/Hypothesis → Object Model → Decision/Recommendation`.

Отдельные реестры:
- `sources.jsonl` — provenance источников;
- `evidence.jsonl` — фрагменты/наблюдения;
- `claims.jsonl` — атомарные утверждения;
- `unknowns.jsonl` — нерешённые вопросы;
- `conflicts.md` — несовместимые данные;
- `manifest.json` — состояние и версия досье; statuses, coverage, scanner versions и update history.

## Progressive disclosure

Сначала читается главный `SKILL.md`; затем профильный модуль и только необходимые references. Каталог инструментов читается при выборе способа доступа, шаблоны — при записи.

## Методика ≠ инфраструктура

Skill задаёт процесс и выбор инструментов. Хост, MCP, CLI, API, browser extension и права пользователя предоставляют фактические возможности. Агент обязан проверять их в конкретной сессии.
