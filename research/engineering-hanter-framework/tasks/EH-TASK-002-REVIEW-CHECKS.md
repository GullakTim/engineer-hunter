# EH-TASK-002 — Canonical Review checks для schema 2.1

**Статус:** `IMPLEMENTED / READY_FOR_INDEPENDENT_REVIEW`.
**Дата:** 4 декабря 2026 года.
**Ветка:** `feature/p2-first-vertical-slice`.
**Связанный gap:** EH-GAP-001.
**Слой:** validator / schema contract.

## Цель

Закрыть подтверждённый EH-GAP-001: schema 2.1 не должна принимать формально существующий, но пустой или неполный `review.checks`; Claim и review artifact должны описывать один и тот же проверенный результат.

Изменение узкое: только schema 2.1. Поведение legacy schema 1.0 не меняется; schema 2.0 сохраняет прежнюю ветку валидации. Реальные исторические review-артефакты не переписываются и не дополняются вымышленными checks.

## Контракт для schema 2.1 VERIFIED

Обязательны ровно эти канонические ключи проверки:

- `source_reopened`;
- `exact_locator_checked`;
- `scope_version_checked`;
- `quote_or_observation_matches`;
- `counter_evidence_search`;
- `numbers_units_rechecked`.

Для каждого VERIFIED Claim:

1. `review.checks` и `claims.jsonl.verification.checks` должны быть непустыми JSON-объектами.
2. Каждый из шести ключей должен присутствовать в обоих объектах; отсутствие ключа блокирует gate.
3. Значение каждого ключа должно быть именно булевым `true` (`is True`). `false`, `null`, строки, числа, списки, объекты и прочие значения блокируются.
4. Наборы checks в Claim и review artifact должны совпадать; лишний или отсутствующий ключ с любой стороны блокируется.
5. Поля review artifact должны совпадать с Claim/verification: `claim_id`, `claim_statement`, `claim_scope`, `evidence_ids`, `reviewer_id`, `reviewer_session_id` ↔ `review_session_id`, `reviewer_mode` ↔ `mode`, `reviewer_relationship`, `execution_mode`, `checked_at`, а также результаты checks.
6. `reviewer_mode` и `verification.mode` должны быть `internal_reviewer`; `reviewer_relationship` — `internal`; `execution_mode` — одно из допустимых значений; `checked_at` — валидное ISO-8601; reviewer не совпадает с researcher.

Ошибки возвращаются через существующий `Report`, поэтому итоговый gate становится `BLOCKED`; валидный набор проходит без ошибок.

## Реализация

- `skills/engineer-hunter/scripts/protocol_v2.py`: добавлен `REQUIRED_REVIEW_CHECKS`; `validate_claim_review` принимает `schema_version`; для schema 2.1 вызывается `validate_schema_2_1_claim_review`, который требует точного равенства множества ключей каждого checks-объекта и `REQUIRED_REVIEW_CHECKS`, проверяет boolean `true`, идентичность checks и согласованность Claim ↔ review artifact. `validate_claims` передаёт версию схемы из manifest.
- `skills/engineer-hunter/tests/_v2_fixture.py`: synthetic schema 2.1 archive приведён к валидному контракту — шесть boolean checks в Claim verification и review, а также согласованные поля review.
- `skills/engineer-hunter/tests/test_review_checks.py`: новые регрессии EH-GAP-001.
- `skills/engineer-hunter/tests/test_validate_research.py`: явная регрессия неизменности legacy schema 1.0: при удалении двух новых canonical checks старый контракт по-прежнему даёт PASS.
- `skills/engineer-hunter/tests/test_review_checks.py`: отдельная регрессия schema 2.0 — старые структурированные checks и отсутствие `verification.checks` по-прежнему дают PASS, то есть canonical-контракт не применяется задним числом.
- `skills/engineer-hunter/references/archive-schema-v2.md`: нормативный раздел Claim Review для schema 2.1.

## Регрессионное покрытие

1. Валидный набор из шести `true` принимается для всех VERIFIED claims synthetic fixture.
2. Пустой `{}`, `[]`, `null` и отсутствующий `checks` блокируются с обеих сторон — review artifact и Claim verification.
3. Каждый из шести ключей обязателен; удаление любого ключа блокирует gate.
4. `false`, `null`, строка, число, `0`, `{}` и непустой JSON-объект вместо `true` блокируются; проверяется и несовпадение с Claim.
5. Одинаковый лишний ключ в обоих checks-объектах блокируется; лишний ключ только с одной стороны также блокируется; набор ключей должен быть ровно шесть canonical.
6. Проверяются mismatch для claim ID, statement, scope, evidence IDs, reviewer ID/session, relationship, execution mode, timestamp и checks, причём в обе стороны Claim/review.
7. Существующие валидные VERIFIED claims synthetic fixture продолжают проходить.
8. Legacy schema 1.0 с прежними четырьмя checks остаётся поведенчески неизменной.
9. Schema 2.0 со старым структурированным review и без `verification.checks` остаётся поведенчески неизменной.

## Фактические проверки

Все команды запускались из корня рабочей копии на Windows, Python 3.12.8.

```text
python -m unittest -v skills/engineer-hunter/tests/test_review_checks.py
# exit 0; Ran 11 tests; OK

python skills/engineer-hunter/tests/test_validate_research.py ResearchValidatorTests.test_legacy_schema_1_0_keeps_its_prior_check_contract
# exit 0; Ran 1 test; OK

python skills/engineer-hunter/tests/test_review_checks.py ClaimReviewChecksTests.test_schema_2_0_legacy_review_checks_are_unchanged
# exit 0; Ran 1 test; OK

python -m unittest discover -s skills/engineer-hunter/tests -v
# exit 1; Ran 116 tests; FAILED (failures=3)

python -m py_compile skills/engineer-hunter/scripts/protocol_v2.py skills/engineer-hunter/tests/_v2_fixture.py skills/engineer-hunter/tests/test_review_checks.py skills/engineer-hunter/tests/test_validate_research.py
# exit 0
```

Три failures полного suite — pre-existing относительно EH-TASK-002; они воспроизводятся на baseline до изменений (baseline: `Ran 104 tests`, `FAILED (failures=3)`):

- `test_live_run_is_structurally_valid_but_not_verified`;
- `test_migrated_canonical_copy_keeps_original_recommendation`;
- `test_migrated_clean_copy_is_structurally_valid`.

Они относятся к историческим/миграционным архивам и не были исправлены в этой узкой задаче. Зелёными объявляются только targeted EH-TASK-002 тесты; полный suite остаётся красным по указанным pre-existing причинам.

## Совместимость и границы

- Schema 1.0 идёт через `validate_research.py` и не использует новый helper; регрессия подтверждает неизменность при удалении двух новых canonical checks.
- Schema 2.0 идёт по прежней ветке `validate_claim_review`; canonical checks к ней не применяются. Регрессия с пустым/отсутствующим `verification.checks` и старым структурированным review подтверждает PASS.
- Schema 2.1 с историческими структурированными checks не мигрируется задним числом. Такие архивы, включая EH-LIVE-001-M2/002/003, не изменялись; после включения контракта их review-формат не выдаётся за canonical boolean contract.
- Физические измерения, новый пилот, Stage 4/5, EH-LIVE-003, EH-LIVE-004 content, EH-GAP-002 и EH-GAP-006 не затрагивались.

## Следующий шаг

Независимый архитектурный review diff, targeted/full test evidence и границ совместимости. До независимой приёмки EH-TASK-002 не считается DONE, EH-GAP-001 не закрыт, Stage 5 не начинать.
