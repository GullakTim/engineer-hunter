# Исследование Cross Vector Agency → выводы для Engineer Hunter

**Источник:** приватный репозиторий владельца [`GullakTim/crossvector-agency`](https://github.com/GullakTim/crossvector-agency), default branch `main`, просмотренный commit `76b79436c9edc9a4e1056f784ad89e4c3d771be0` (commit timestamp 2026-05-14). Дата этого review: 2026-11-27.

**Границы проверки:** изучены README, `CLAUDE.md`, `AGENCY-MENU.md`, `docs/tools-inventory.md`, `memory/skills_inventory.md`, `templates/subagent-lens-prompt.md`, `playbooks/07-marketplace-workflow.md`, `playbooks/08-three-block-pipeline.md`, `playbooks/09-data-quality-protocol.md`, `brand/lens-data-quality-rules.md`, `brand/data-quality-spec.md`, реестр scanners и выборочно реализации browser/agency scripts. Это статическое чтение файлов GitHub; тесты и внешние API здесь не запускались. Числа и статусы, которые сам проект приводит в документации, рассматриваются как claims проекта, а не как независимо перепроверенные результаты runtime.

## 1. Что реально есть в агентстве

Репозиторий заявляет агентский набор на основе набора из 79/81 subskills из шести доменов: Marketing, Ads, Sales, Legal, GEO/SEO, Agency, плюс cold outreach. В `docs/tools-inventory.md` отдельно документированы четыре слоя арсенала:

1. slash-command lenses;
2. production infrastructure (orchestrator, validation, normalizer, client scaffolding);
3. browser/scanning tools (SERP, Pinterest, Instagram, TikTok, Reddit, YouTube, Hacker News, GitHub, Meta/TikTok Ads, Etsy, visual search, link extraction, Lighthouse, Apify helpers, contact map, proxy, YouTube API adapter);
4. utility CLI tools.

Это важное наблюдение: большая часть ценности не в количестве Skills, а в связке **сборщики → нормализатор → специализированные линзы → валидатор/сборщик результата**.

## 2. Наиболее переносимые инженерные идеи

### 2.1. Разделение pipeline на блоки

В `playbooks/08-three-block-pipeline.md` описан процесс Reconnaissance → Audit Lenses → Assembly. Между слоями используются явные файловые контракты (`raw.json`, normalized knowledge bank, `slot.json`, `meta.json`). Владелец каждого слоя обозначен отдельно. Для Engineer Hunter это расширено до четырёх этапов: сбор, нормализация, доменные линзы, детерминистическая сборка/проверка.

### 2.2. Raw is sacred

Исходные ответы источников не нужно переписывать ради удобства модели. Хранить immutable raw results и создавать derived/summary datasets отдельно, с source IDs и provenance. Большие maps следует читать через summaries и адресный поиск по полному raw файлу, а не загружать их целиком в контекст.

### 2.3. Единый scanner registry

В `scripts/agency/scanners-registry.js` у каждого scanner есть каноническое имя, тип, capabilities и metadata для readiness/health check. `health-check.js` разделяет проверки файла/контракта, environment и opt-in live probe; существуют timeout и spend caps. Это переносится в реестр инструментов Engineer Hunter: версия, schema, scopes, стоимость, timeout, retry, upstream/license, smoke test.

### 2.4. Data Quality Protocol

Cross Vector формализует `ok`, `empty`, `error`, `skipped`. Критическое правило: `error` не означает, что данных/канала/конкурента нет. `empty` значит только, что успешный запрос не вернул результат в конкретных рамках. Для Engineer Hunter добавлен отдельный `coverage` (`complete`, `partial`, `unknown`), потому что успешный сбор также может вернуть лишь часть данных.

### 2.5. Lens output contracts

`templates/subagent-lens-prompt.md` заставляет задавать каждой линзе роль, reference paths, explicit inputs/outputs, canonical schema, precision rule, applicability protocol, validation и citations. Это снижает schema drift между параллельными агентами. В EH это превращается в обязательный контракт каждого specialist module.

### 2.6. Deterministic aggregation

В `playbooks/08-three-block-pipeline.md` общий score, grade и cross-lens patterns относятся к orchestrator, не к отдельным линзам. Переносим правило: lens собирает и интерпретирует локальные данные; общий score/агрегат вычисляется единым алгоритмом на canonical input, а не разными моделями независимо.

### 2.7. Citation/freshness verification

`verify-deliverable.js` содержит проверки citation patterns и возраста данных. Для EH это повод сделать отдельный pre-delivery gate: существуют ли источники, точен ли locator, актуальна ли версия, подтверждаются ли precision claims. Устаревшую информацию не следует смешивать с текущим состоянием объекта.

### 2.8. Marketplace-specific routing

`playbooks/07-marketplace-workflow.md` корректно разделяет marketplace-only, own-site и hybrid. Разные бизнес/объектные типы требуют разной применимости источников: marketplace reviews могут быть важнее сайта, а technical SEO/schema собственно marketplace page пользователь не контролирует. В EH это оформлено как адаптивная коммерческая lens pack.

## 3. Какие линзы можно переиспользовать

Из skill inventory, agency menu, playbook и tools inventory выделены следующие **методики**, а не готовые «оценки»:

- competitor teardown / competitive delta;
- marketplace listings and pricing;
- review mining / sentiment / user pain points;
- brand/discoverability / SERP and AI visibility;
- ads library and creative benchmarking;
- visual reverse search and image comparisons;
- landing/UX/CRO/performance audit;
- audience/ICP and product-market fit;
- launch/funnel/copy methods — только когда пользователь исследует коммерческую подачу, а не инженерное устройство.

Они добавлены в `skills/engineer-hunter/references/commercial-lenses.md` и доступны через новый optional `eh-competitive-intelligence`.

## 4. Источники и адаптеры из инвентаря Cross Vector

Подтверждены в `docs/tools-inventory.md`/коде проекта описания адаптеров для:
- Google SERP via Serper/SerpAPI;
- Reddit API;
- YouTube Data API v3 + Apify fallback;
- Hacker News Algolia API;
- GitHub REST;
- Apify Actors для соцсетей, marketplace, ad libraries и визуального поиска;
- Google PageSpeed Insights/Lighthouse;
- Gemini Vision / relevance filtering;
- link extraction/verification и contact mapping.

В `CLAUDE.md` упоминаются MCP-подключения `mcp__chrome-devtools` и `mcp__gemini`, но сам репозиторий не содержит полного переносимого набора MCP connection configs, credentials или внешней reference_tools_stack.md. Поэтому в Engineer Hunter это зафиксировано как возможные интеграции, а не как доказанно доступные MCP-серверы.

## 5. Что не надо копировать

Не переносить 75 маркетинговых линз целиком: большая часть не решает задачу инженерного расследования. Не переносить sales/legal delivery, client PDF/upsell pipeline, маркетинговые weights и composite scores, customer/client data, API keys, cookies, VPN configuration или скрипты с обходными стратегиями защиты площадок. Это отдельная система с другой целью и рисками.

Особо: документация Cross Vector ссылается на 79 физических Skills при заявленных 81; `memory/skills_inventory.md` содержит заметку о 79 реальных subskills и отдельных отсутствующих/ручных линзах. Это полезное предупреждение: **нельзя путать объявленный список с реально установленными и доступными инструментами**.

## 6. Конкретные изменения в Engineer Hunter

- новый optional Skill: `eh-competitive-intelligence`;
- новый reference: `commercial-lenses.md`;
- правила scanner envelope и статусов добавлены в coordinator/source hunter/evidence auditor/archive keeper;
- добавлена методика source registry + preflight + budget cap + smoke test;
- добавлены canonical lens contracts, applicability status, deterministic aggregation и citation/freshness gates;
- добавлены EVAL cases для empty/error/partial, batch schema и marketplace-only.

## 7. Прямые ссылки на проверенные материалы

- [Cross Vector README](https://github.com/GullakTim/crossvector-agency/blob/main/README.md)
- [Operating contract](https://github.com/GullakTim/crossvector-agency/blob/main/CLAUDE.md)
- [Tools inventory](https://github.com/GullakTim/crossvector-agency/blob/main/docs/tools-inventory.md)
- [Skills inventory](https://github.com/GullakTim/crossvector-agency/blob/main/memory/skills_inventory.md)
- [Three-block pipeline](https://github.com/GullakTim/crossvector-agency/blob/main/playbooks/08-three-block-pipeline.md)
- [Marketplace workflow](https://github.com/GullakTim/crossvector-agency/blob/main/playbooks/07-marketplace-workflow.md)
- [Data Quality Protocol](https://github.com/GullakTim/crossvector-agency/blob/main/playbooks/09-data-quality-protocol.md)
- [Reusable subagent lens prompt](https://github.com/GullakTim/crossvector-agency/blob/main/templates/subagent-lens-prompt.md)
- [Lens data quality rules](https://github.com/GullakTim/crossvector-agency/blob/main/brand/lens-data-quality-rules.md)
- [Scanner registry implementation](https://github.com/GullakTim/crossvector-agency/blob/main/scripts/agency/scanners-registry.js)
- [Health-check implementation](https://github.com/GullakTim/crossvector-agency/blob/main/scripts/agency/health-check.js)
- [Deliverable citation verifier](https://github.com/GullakTim/crossvector-agency/blob/main/scripts/agency/verify-deliverable.js)
