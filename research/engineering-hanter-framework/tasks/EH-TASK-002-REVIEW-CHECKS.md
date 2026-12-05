# EH-TASK-002 — Canonical Review checks для schema 2.2

**Статус:** `ACCEPTED` — независимая архитектурная проверка 05.12.2026: PASS, материальных замечаний нет.
**База перед rework:** `76d536f6a08393f8cdcd09431e078a7e3a896a50`.
**Принятый commit:** `b9cbd310eab1ac78f3a6b8503f707c18276ffd1b` (parent — указанная база).
**Дата реализации:** 4 декабря 2026 года.
**Дата независимой приёмки:** 5 декабря 2026 года.
**Ветка:** `feature/p2-first-vertical-slice`.
**Связанный gap:** EH-GAP-001.
**Слой:** validator / schema contract.
**Версии:** Skill `1.7.0`, Validator `2.4.0`.

## Цель

Закрыть EH-GAP-001 в новой схеме 2.2: `VERIFIED` Claim не должен принимать формально существующий, пустой или неполный Review. Claim verification и отдельный review artifact должны описывать один и тот же проверенный результат.

Строгий контракт перенесён из schema 2.1 в schema 2.2. Schema 2.1 возвращается к прежнему поведению и остаётся совместимой с историческими архивами EH-LIVE-002/003 без миграции. Schema 2.0 и 1.0 не меняются.

Дополнительно закрывается обход через смешанные schema labels: `manifest.json` остаётся источником выбранного контракта, но четыре остальных корневых объекта не могут объявлять другую версию. Иначе замена только manifest на 2.1 отключала бы строгий Review при фактических артефактах 2.2.

## Контракт schema 2.2

Актуальные архивы используют `schema_version = "2.2"` в `manifest.json`, `brief.json`, `coverage.json`, `options.json` и `decision.json`. Валидатор принимает также историческую 2.1 и legacy 2.0; schema 1.0 остаётся read-only. Во всех поддерживаемых версиях 2.0/2.1/2.2 значение `schema_version` каждого из этих пяти объектов должно точно совпадать с manifest.

Для каждого `VERIFIED` Claim обязательны ровно эти canonical checks:

- `source_reopened`;
- `exact_locator_checked`;
- `scope_version_checked`;
- `quote_or_observation_matches`;
- `counter_evidence_search`;
- `numbers_units_rechecked`.

Требования:

1. `review.checks` и `claims.jsonl.verification.checks` должны быть непустыми JSON-объектами.
2. Набор ключей каждого объекта должен быть ровно равен шести canonical checks. Отсутствующий или лишний ключ блокирует gate.
3. Значение каждого ключа должно быть именно JSON boolean `true` (`is True`). `false`, `null`, строки, числа, массивы, объекты и иные значения блокируются.
4. Наборы и значения checks в Claim и review artifact должны совпадать. Расхождение блокируется с указанием конкретного поля.
5. Поля review artifact должны совпадать с Claim/verification: `claim_id`, `claim_statement`, `claim_scope`, `evidence_ids`, `reviewer_id`, `reviewer_session_id` ↔ `review_session_id`, `reviewer_mode` ↔ `mode`, `reviewer_relationship`, `execution_mode`, `checked_at`, а также результаты checks.
6. `reviewer_mode` и `verification.mode` должны быть `internal_reviewer`; `reviewer_relationship` — `internal`; `execution_mode` — одно из допустимых значений; `checked_at` — валидное ISO-8601; reviewer не совпадает с researcher.
7. Для `decision_relevant` Claim в regime E2 сохраняется требование genuinely fresh-context/subagent review; обычного adversarial second pass недостаточно.

Ошибки возвращаются через существующий `Report`, поэтому итоговый gate становится `BLOCKED`. Валидный набор проходит без ошибок. `validation-report.json.schema_version` отражает фактическую схему проверяемого архива.

## Защита от смешанных версий

`validate_schema_versions` вызывается из `validate_v2` после чтения пяти корневых объектов и до остальных проверок. Если `manifest.schema_version` входит в `{2.0, 2.1, 2.2}`, то `brief.json`, `coverage.json`, `options.json` и `decision.json` обязаны объявлять ровно ту же версию. Любое расхождение, включая отсутствующее поле, добавляет явную ошибку вида `brief.json.schema_version must match manifest.schema_version '2.1' (got '2.2')`; gate становится `BLOCKED`. Это не даёт заменить только manifest и отключить strict 2.2.

Проверка применяется к 2.0, 2.1 и 2.2. Schema 1.0 продолжает идти по прежней ветке `validate_research.py`; архивы не переписываются и не мигрируются.

## Версионные границы

- `SCHEMA_VERSION = "2.2"`; `SCHEMA_VERSION_2_1 = "2.1"`; legacy `"2.0"`; `SUPPORTED_SCHEMA_VERSIONS` содержит все три.
- `STRICT_REVIEW_SCHEMA_VERSIONS = {"2.2"}`: строгий helper вызывается только для 2.2.
- `validate_schema_versions` требует точного совпадения `schema_version` в `manifest.json`, `brief.json`, `coverage.json`, `options.json` и `decision.json` для 2.0/2.1/2.2; mixed labels дают `Report.error` и `BLOCKED`.
- `PURCHASE_READINESS_SCHEMA_VERSIONS` и `AVAILABILITY_FRESHNESS_SCHEMA_VERSIONS` включают 2.1 и 2.2: itemized procurement, purchase readiness, availability/freshness/staleness, Options/Decision coupling, action/analysis modes, price leadership и decision authority сохраняются.
- Полный согласованный schema 2.1 принимает исторические структурированные checks, в том числе false/отсутствующие исторические значения, и не требует `verification.checks`, `reviewer_session_id` или `checked_at`.
- Schema 2.0 с согласованными пятью labels сохраняет прежний review-путь.
- Schema 1.0 идёт через прежнюю ветку `validate_research.py` без нового строгого helper.
- Исторические архивы не переписываются и не получают вымышленных checks.

## Реализация

- `skills/engineer-hunter/scripts/protocol_v2.py`: новые константы версий и feature-gates; `validate_schema_versions` сверяет пять корневых `schema_version` и блокирует mixed labels; строгий helper, добавленный EH-TASK-002, переименован из `validate_schema_2_1_claim_review` в `validate_schema_2_2_claim_review` (относительно baseline `ae707a8` он новый) и вызывается только для 2.2; `validate_claim_review` принимает фактическую версию manifest; `_result` сохраняет её в отчёте; `VALIDATOR_VERSION = "2.4.0"`.
- `skills/engineer-hunter/scripts/validate_research.py`: `CONTRACT_VERSION = "2.4.0"`; маршрутизация 2.0/2.1/2.2 не менялась.
- `skills/engineer-hunter/scripts/owner_input.py`: диагностика допускает 2.0/2.1/2.2.
- `skills/engineer-hunter/tests/_v2_fixture.py`: synthetic archive переведён на 2.2 с валидными шестью checks в Claim verification и review.
- `skills/engineer-hunter/tests/test_review_checks.py`: 18 targeted тестов на 2.2, регрессии согласованных 2.1/2.0 и mixed-label bypass; отдельная проверка реальных EH-LIVE-002/003 и версий их пяти объектов; legacy 1.0 проверяется в `test_validate_research.py`. Оба legacy-review-shape теста теперь выставляют версию во всех пяти файлах, а смешанные архивы проверяются отдельно.
- `skills/engineer-hunter/tests/test_v2_contract.py`: 65 тестов; добавлены 2.1-регрессии purchase readiness и analysis mode; 2.2 использует полный контракт.
- `skills/engineer-hunter/SKILL.md`: версия 1.7.0; schema 2.2, шесть canonical checks и сохранение путей 2.1/2.0/1.0.
- `skills/engineer-hunter/references/archive-schema-v2.md` и `references/p2-first-slice.md`: нормативный контракт 2.2 и явное legacy-поведение 2.1.
- `skills/engineer-hunter/templates/brief-v2.json`, `options.json`, `decision.json`: новые архивы генерируются как 2.2; active buy options в `options.json` получили честный `purchase_readiness` scaffold (`unknown`, `purchase_ready=false`), а `decision.json` — `price_leader_option_id: "O-001"` для пары с этими buy-опциями. Шаблоны остаются skeleton с `REPLACE`; готовность и решения заполняет исследователь. Пара шаблонов не является валидным архивом до заполнения: `purchase_ready=false` и `PRELIMINARY` намеренно оставляют availability/action gates заблокированными.

## Регрессионное покрытие

1. Валидный набор из шести `true` принимается для всех VERIFIED claims и даёт `PASS`.
2. Пустой `{}`, `[]`, `null` и отсутствующий `checks` блокируются с обеих сторон.
3. Каждый из шести ключей обязателен; удаление любого ключа блокирует gate.
4. `false`, `null`, строка, число, `0`, `{}` и непустой JSON-объект вместо `true` блокируются; проверяется и несовпадение с Claim.
5. Одинаковый лишний ключ в обоих объектах блокируется; лишний ключ только с одной стороны также блокируется.
6. Проверяются mismatch для claim ID, statement, scope, evidence IDs, reviewer ID/session, relationship, execution mode, timestamp и checks, в обе стороны Claim/review.
7. Schema 2.2 с прежним неполным/структурированным Review и без `verification.checks` блокируется.
8. Полный согласованный schema 2.1 с тем же прежним Review остаётся `PASS`; schema 2.1 не требует новых полей 2.2.
9. Реальные EH-LIVE-002/003 валидируются с теми же gate/counts/warnings/partial_reasons, что и до исправления; меняется только `validator_version`.
10. Полный согласованный schema 2.0 с прежним Review и legacy schema 1.0 сохраняют прежние результаты.
11. 2.1-регрессии подтверждают работу purchase readiness, блокировку stale availability/freshness и analysis mode.
12. Manifest 2.1 при brief/coverage/options/decision 2.2 даёт четыре явные version-mismatch ошибки и `BLOCKED`.
13. Manifest 2.0 при остальных четырёх объектах 2.2 также даёт `BLOCKED`.
14. Manifest 2.2 поочерёдно с каждым из brief/coverage/options/decision 2.1 даёт `BLOCKED` с указанием конкретного файла.
15. Manifest 2.1 с прежним неполным Review больше не даёт `PASS`: mixed-label проверка блокирует обход strict 2.2.

## Фактические проверки

Все команды запускались из корня рабочей копии на Windows, Python 3.12.8.

**История внутренних review:** предыдущая редакция прошла round 2 (PASS); mixed-schema rework — round 3 (PASS), non-material observations исправлены. Round 1 ранее дал FAIL по F-1 (в 2.2-шаблоне `decision.json` отсутствовал обязательный `price_leader_option_id`); F-1 исправлен в предыдущей редакции.

**Независимая архитектурная приёмка 05.12.2026:** `PASS`, материальных замечаний нет. Проверены опубликованный diff commit `b9cbd31`, ancestry рабочей ветки, реализация `validate_schema_versions`, порядок вызова до остальных gate-проверок, mixed-label и согласованные legacy-регрессии, сохранение scope (без изменений `pilots/` и `main`). EH-TASK-002 принят; EH-GAP-001 закрыт.

```text
python -m unittest -v skills/engineer-hunter/tests/test_review_checks.py
# exit 0; Ran 18 tests; OK

python -m unittest -v skills/engineer-hunter/tests/test_v2_contract.py
# exit 0; Ran 65 tests; OK

python skills/engineer-hunter/tests/test_validate_research.py
# exit 0; Ran 30 tests; OK

python skills/engineer-hunter/tests/test_validate_research.py ResearchValidatorTests.test_legacy_schema_1_0_keeps_its_prior_check_contract
# exit 0; Ran 1 test; OK

python skills/engineer-hunter/tests/test_review_checks.py ClaimReviewChecksTests.test_schema_2_0_legacy_review_checks_are_unchanged
# exit 0; Ran 1 test; OK

python -m unittest discover -s skills/engineer-hunter/tests -v
# exit 1; Ran 126 tests; FAILED (failures=3)

python -m py_compile skills/engineer-hunter/scripts/protocol_v2.py skills/engineer-hunter/scripts/validate_research.py skills/engineer-hunter/scripts/owner_input.py skills/engineer-hunter/tests/_v2_fixture.py skills/engineer-hunter/tests/test_review_checks.py skills/engineer-hunter/tests/test_v2_contract.py skills/engineer-hunter/tests/test_validate_research.py
# exit 0

python scripts/check_markdown_links.py
# exit 0; OK: checked 18 Markdown file(s) and 6 local link(s).

git diff --check
# exit 0
```

Три failures полного suite: по отчёту Кодера, на baseline `ae707a8` до изменений было `Ran 104 tests`, `FAILED (failures=3)` с теми же именами. Сырые baseline stdout/stderr/tracebacks к задаче не приложены, поэтому статус этих отказов как pre-existing здесь не считается независимо воспроизведённым:

- `test_live_run_is_structurally_valid_but_not_verified`;
- `test_migrated_canonical_copy_keeps_original_recommendation`;
- `test_migrated_clean_copy_is_structurally_valid`.

Они относятся к историческим/миграционным архивам, не исправлялись в этой задаче, и полный suite не объявляется зелёным.

Реальные архивы после исправления:

| Архив | manifest | brief | coverage | options | decision | Результат |
|---|---|---|---|---|---|---|
| EH-LIVE-002 | 2.1 | 2.1 | 2.1 | 2.1 | 2.1 | PARTIAL / PASS / PRELIMINARY / blocked; 12/17/21/9/0; errors []; warnings 1; partial 4 |
| EH-LIVE-003 | 2.1 | 2.1 | 2.1 | 2.1 | 2.1 | PARTIAL / PASS / PRELIMINARY / requires_owner_decision; 21/30/40/12/3; errors []; warnings 0; partial 5 |
| EH-CLEAN-E2E | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | BLOCKED / FAIL / PRELIMINARY / requires_owner_decision; 19/19/21/6/3; errors 46 |
| EH-CLEAN-E2E-M2 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | BLOCKED / FAIL / PRELIMINARY / requires_owner_decision; 19/19/21/7/3; errors 18 |
| EH-LIVE-001 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | BLOCKED / FAIL / PRELIMINARY / requires_owner_decision; 4/4/8/4/3; errors 14 |
| EH-PILOT-001 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | BLOCKED / FAIL / PRELIMINARY / requires_owner_decision; 7/14/17/5/4; errors 43 |
| EH-PILOT-001-M2 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | BLOCKED / FAIL / PRELIMINARY / requires_owner_decision; 7/14/17/6/4; errors 8 |

Все девять доступных pilot-архивов имеют одинаковую версию во всех пяти корневых объектах; EH-AUDIO-001 и EH-LIVE-001-M2 — schema 2.1, в обязательное сравнение не входят.

Сравнение JSON-отчётов baseline и candidate для EH-LIVE-002/003: единственное отличие — `validator_version` `2.3.1` → `2.4.0`; gate, counts, errors, warnings, partial reasons и `schema_version=2.1` совпадают. Для реальных 2.0-архивов отчёт теперь честно сообщает `schema_version=2.0` вместо прежней ошибочной `2.1`, а `validator_version` меняется `2.3.1` → `2.4.0`; gate, counts, errors, warnings и partial reasons совпадают с baseline. Архивы не переписывались; `git diff --stat ae707a8 -- pilots` пуст.

## Совместимость и границы

- Schema 1.0 читается по прежнему контракту; новые canonical checks к ней не применяются.
- Schema 2.0 сохраняет старый структурированный review и отсутствие `verification.checks`.
- Schema 2.1 не мигрируется: исторические 10-ключевые/частичные checks и отсутствие session/timestamp не являются ошибкой.
- Для schema 2.0 `_result` теперь сообщает фактическую `schema_version = "2.0"`, а не прежнюю ошибочную `"2.1"`; gate/counts/errors/warnings/partial_reasons при этом совпадают с baseline.
- 2.0/2.1 feature-тесты используют `set_schema`, который выставляет версию во всех пяти файлах. Оба legacy-review-shape теста теперь используют `set_versions` и представляют согласованный архив; смешанный manifest-only сценарий проверяется отдельным тестом и должен быть `BLOCKED`, а не `PASS`.
- Mixed-label правило проверяется на manifest 2.1 + четыре 2.2, на manifest 2.0 + четыре 2.2, поочерёдно на каждом из brief/coverage/options/decision при manifest 2.2, а также на manifest 2.1 со старым неполным Review.
- EH-LIVE-002/003 content, архивы, EH-GAP-002, EH-GAP-006, Stage 5, новые пилоты, физические тесты и архитектурные решения не менялись; ARCHITECTURE.md обновлён только в части нормативной схемы 2.2.
- Main не изменялся; создание новой ветки/PR не выполнялось.

## Итог независимой архитектурной приёмки — 05.12.2026

**Вердикт:** `ACCEPTED / PASS`. Требования EH-TASK-002 по strict Review contract schema 2.2, совпадению пяти корневых `schema_version`, блокировке mixed-label обхода и сохранению исторических review-path 2.1/2.0/1.0 подтверждены кодом и регрессионным покрытием. EH-GAP-001 получает статус `CLOSED_VERIFIED`.

**Границы доказательства:** команды и числа прогонов в разделе выше приведены из отчёта Кодера; в текущем независимом review локальное повторное выполнение Python suite не проводилось. Полный suite остаётся `126 tests / 3 failures / exit 1`. Кодер сообщает, что те же имена failures были на baseline `ae707a8` (104 tests), но сырые baseline logs/tracebacks в репозитории не приложены и здесь не воспроизводились. Поэтому три отказа не объявляются независимо доказанными pre-existing, а полный suite не маркируется зелёным.

**Что принято:** только исправление EH-GAP-001 в валидаторе и его документированном контракте. EH-LIVE-004 / Stage 4, EH-GAP-002, EH-GAP-005, EH-GAP-006, Stage 5, новые пилоты и физические проверки этой приёмкой не закрываются. Код и пилоты после commit `b9cbd31` не изменялись в рамках данного review.

**Дальше:** обсуждение приоритетов с владельцем. Новое ТЗ Кодеру не создано и не назначено.
