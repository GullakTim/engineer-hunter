# EH-TASK-002 — Canonical Review checks для schema 2.2

**Статус:** `IMPLEMENTED / INTERNAL_REVIEW_PASS / READY_FOR_INDEPENDENT_REVIEW`.
**Дата:** 4 декабря 2026 года.
**Ветка:** `feature/p2-first-vertical-slice`.
**Связанный gap:** EH-GAP-001.
**Слой:** validator / schema contract.
**Версии:** Skill `1.7.0`, Validator `2.4.0`.

## Цель

Закрыть EH-GAP-001 в новой схеме 2.2: `VERIFIED` Claim не должен принимать формально существующий, пустой или неполный Review. Claim verification и отдельный review artifact должны описывать один и тот же проверенный результат.

Строгий контракт перенесён из schema 2.1 в schema 2.2. Schema 2.1 возвращается к прежнему поведению и остаётся совместимой с историческими архивами EH-LIVE-002/003 без миграции. Schema 2.0 и 1.0 не меняются.

## Контракт schema 2.2

Актуальные архивы используют `schema_version = "2.2"` в `manifest.json`, `brief.json`, `coverage.json`, `options.json` и `decision.json`. Валидатор принимает также историческую 2.1 и legacy 2.0; schema 1.0 остаётся read-only.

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

## Версионные границы

- `SCHEMA_VERSION = "2.2"`; `SCHEMA_VERSION_2_1 = "2.1"`; legacy `"2.0"`; `SUPPORTED_SCHEMA_VERSIONS` содержит все три.
- `STRICT_REVIEW_SCHEMA_VERSIONS = {"2.2"}`: строгий helper вызывается только для 2.2.
- `PURCHASE_READINESS_SCHEMA_VERSIONS` и `AVAILABILITY_FRESHNESS_SCHEMA_VERSIONS` включают 2.1 и 2.2: itemized procurement, purchase readiness, availability/freshness/staleness, Options/Decision coupling, action/analysis modes, price leadership и decision authority сохраняются.
- Schema 2.1 принимает исторические структурированные checks, в том числе false/отсутствующие исторические значения, и не требует `verification.checks`, `reviewer_session_id` или `checked_at`.
- Schema 1.0 идёт через прежнюю ветку `validate_research.py` без нового строгого helper.
- Исторические архивы не переписываются и не получают вымышленных checks.

## Реализация

- `skills/engineer-hunter/scripts/protocol_v2.py`: новые константы версий и feature-gates; строгий helper, добавленный EH-TASK-002, переименован из `validate_schema_2_1_claim_review` в `validate_schema_2_2_claim_review` (относительно baseline `ae707a8` он новый) и вызывается только для 2.2; `validate_claim_review` принимает фактическую версию manifest; `_result` сохраняет её в отчёте; `VALIDATOR_VERSION = "2.4.0"`.
- `skills/engineer-hunter/scripts/validate_research.py`: `CONTRACT_VERSION = "2.4.0"`; маршрутизация 2.0/2.1/2.2 не менялась.
- `skills/engineer-hunter/scripts/owner_input.py`: диагностика допускает 2.0/2.1/2.2.
- `skills/engineer-hunter/tests/_v2_fixture.py`: synthetic archive переведён на 2.2 с валидными шестью checks в Claim verification и review.
- `skills/engineer-hunter/tests/test_review_checks.py`: 14 targeted тестов на 2.2 и регрессии 2.1/2.0; отдельная проверка реальных EH-LIVE-002/003; legacy 1.0 проверяется в `test_validate_research.py`.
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
8. Schema 2.1 с тем же прежним Review остаётся `PASS`; schema 2.1 не требует новых полей 2.2.
9. Реальные EH-LIVE-002/003 валидируются с теми же gate/counts/warnings/partial_reasons, что и до исправления; меняется только `validator_version`.
10. Schema 2.0 и legacy schema 1.0 сохраняют прежние результаты.
11. 2.1-регрессии подтверждают работу purchase readiness, блокировку stale availability/freshness и analysis mode.

## Фактические проверки

Все команды запускались из корня рабочей копии на Windows, Python 3.12.8.

**Независимый внутренний review round 2 (04.12.2026): PASS, material findings нет.** Round 1 дал FAIL по F-1 (в 2.2-шаблоне `decision.json` отсутствовал обязательный `price_leader_option_id`); F-1 исправлен, повторная проверка F-1 закрыла. Ниже — повторные прогоны после исправления. Внешний архитектурный review не выполнялся.

```text
python -m unittest -v skills/engineer-hunter/tests/test_review_checks.py
# exit 0; Ran 14 tests; OK

python -m unittest -v skills/engineer-hunter/tests/test_v2_contract.py
# exit 0; Ran 65 tests; OK

python skills/engineer-hunter/tests/test_validate_research.py ResearchValidatorTests.test_legacy_schema_1_0_keeps_its_prior_check_contract
# exit 0; Ran 1 test; OK

python skills/engineer-hunter/tests/test_review_checks.py ClaimReviewChecksTests.test_schema_2_0_legacy_review_checks_are_unchanged
# exit 0; Ran 1 test; OK

python -m unittest discover -s skills/engineer-hunter/tests -v
# exit 1; Ran 122 tests; FAILED (failures=3)

python -m py_compile skills/engineer-hunter/scripts/protocol_v2.py skills/engineer-hunter/scripts/validate_research.py skills/engineer-hunter/scripts/owner_input.py skills/engineer-hunter/tests/_v2_fixture.py skills/engineer-hunter/tests/test_review_checks.py skills/engineer-hunter/tests/test_v2_contract.py skills/engineer-hunter/tests/test_validate_research.py
# exit 0

python scripts/check_markdown_links.py
# exit 0; OK: checked 18 Markdown file(s) and 6 local link(s).
```

Три failures полного suite — pre-existing относительно EH-TASK-002; на baseline `ae707a8` до изменений было `Ran 104 tests`, `FAILED (failures=3)` с теми же именами:

- `test_live_run_is_structurally_valid_but_not_verified`;
- `test_migrated_canonical_copy_keeps_original_recommendation`;
- `test_migrated_clean_copy_is_structurally_valid`.

Они относятся к историческим/миграционным архивам, не исправлялись в этой задаче, и полный suite не объявляется зелёным.

Реальные архивы после исправления:

- EH-LIVE-002: `PARTIAL / PASS / PRELIMINARY / blocked`, counts 12/17/21/9/0, errors `[]`, прежнее warning Q-011; exit 1.
- EH-LIVE-003: `PARTIAL / PASS / PRELIMINARY / requires_owner_decision`, counts 21/30/40/12/3, errors `[]`, warnings `[]`; exit 1.

Сравнение JSON-отчётов baseline и candidate для обоих архивов: единственное отличие — `validator_version` `2.3.1` → `2.4.0`; gate, counts, errors, warnings, partial reasons и `schema_version=2.1` совпадают.

## Совместимость и границы

- Schema 1.0 читается по прежнему контракту; новые canonical checks к ней не применяются.
- Schema 2.0 сохраняет старый структурированный review и отсутствие `verification.checks`.
- Schema 2.1 не мигрируется: исторические 10-ключевые/частичные checks и отсутствие session/timestamp не являются ошибкой.
- Для schema 2.0 `_result` теперь сообщает фактическую `schema_version = "2.0"`, а не прежнюю ошибочную `"2.1"`; gate/counts/errors/warnings/partial_reasons при этом совпадают с baseline.
- 2.0/2.1 feature-тесты используют `set_schema`, который выставляет версию во всех пяти файлах. Два legacy-review-shape теста в `test_review_checks.py` переключают только `manifest.schema_version`, чтобы изолировать gate; это остаточное ограничение тестового доказательства, а полные формы реальных архивов покрыты отдельным сравнением `EH-LIVE-002/003`.
- EH-LIVE-002/003 content, архивы, EH-GAP-002, EH-GAP-006, Stage 5, новые пилоты, физические тесты и архитектурные решения не менялись; ARCHITECTURE.md обновлён только в части нормативной схемы 2.2.
- Main не изменялся; создание новой ветки/PR не выполнялось.

## Следующий шаг

Внутренний независимый review round 2 — PASS, F-1 исправлен, material findings нет. Остаётся внешний архитектурный review diff, targeted/full evidence, сравнения реальных архивов и границ совместимости. До внешней приёмки EH-TASK-002 не считается DONE, EH-GAP-001 не закрыт, Stage 5 не начинать.
