# Схема исследовательского архива (legacy 1.0)

> Для схемы `2.0` используй `references/archive-schema-v2.md` и `references/p2-first-slice.md`. Этот файл описывает только прежний контракт `1.0`; не добавляй legacy-архивам поля v2 автоматически.

## Назначение и место хранения

Архив сохраняет всё необходимое для проверки выводов и продолжения работы без повторного сбора. Храни его вне каталога установленного Skill: research/<target-slug>/. Не помещай пользовательские досье, секреты и крупные пользовательские медиафайлы в репозиторий Skill.

## Структура

    research/<target-slug>/
    ├── README.md
    ├── brief.json
    ├── plan.md
    ├── tool-preflight.json
    ├── logs/
    │   └── tool-preflight/
    ├── coverage.json
    ├── raw/
    │   ├── web/
    │   ├── documents/
    │   ├── repositories/
    │   ├── video/
    │   └── other/
    ├── derived/
    │   ├── normalized/
    │   ├── transcripts/
    │   ├── extracted/
    │   └── summaries/
    ├── sources.jsonl
    ├── evidence.jsonl
    ├── claims.jsonl
    ├── unknowns.jsonl
    ├── reviews/
    │   └── C-001.json
    ├── analysis/
    │   ├── object-model.md
    │   ├── process-map.md
    │   └── diagrams/
    ├── report.md
    ├── manifest.json
    └── validation-report.json

Одиннадцать корневых REQUIRED-файлов валидатора обязательны. Дополнительные каталоги создавай по задаче. Если записей нет, JSONL могут быть пустыми, но coverage/manifest должны объяснять статус. Не создавай фиктивные записи.

## Разделение данных

- raw/ — неизменённые исходные ответы/файлы или разрешённые фрагменты.
- derived/ — транскрипты, OCR, извлечённые поля, summaries, нормализованные таблицы.
- tool-preflight.json — проверенные возможности, статусы инструментов и результаты smoke-check.
- sources.jsonl — реестр источников и условий получения.
- evidence.jsonl — проверяемые фрагменты и наблюдения.
- claims.jsonl — атомарные утверждения и результаты проверки.
- unknowns.jsonl — открытые вопросы и противоречия.
- analysis/ — предметная модель и редактируемые схемы.
- report.md — канонический человекочитаемый отчёт.
- manifest.json — версии, этапы, артефакты, статусы и SHA-256.
- validation-report.json — машинный результат валидатора; вручную не редактировать.

RAW не перезаписывай. Новый захват — отдельный файл/версия.

## tool-preflight.json

Файл обязателен и содержит реальную проверку инструментального окружения. Минимальный формат:

    {"platform":"agent-platform","checked_at":"2026-11-27T12:00:00Z","capabilities":[{"capability":"python3","required":true,"status":"AVAILABLE_VERIFIED","verification_method":"python3 --version","observed_result":"Python 3.x","verification_artifact_path":"logs/tool-preflight/python3.txt"},{"capability":"browser_mcp","required":false,"status":"NOT_REQUIRED","reason":"The task uses only supplied local files."}]}

Статусы: AVAILABLE_VERIFIED, AVAILABLE_NOT_TESTED, UNAVAILABLE, AUTH_REQUIRED, NOT_REQUIRED, BLOCKED. AVAILABLE_VERIFIED требует фактические verification_method, observed_result и существующий verification_artifact_path с логом smoke-check. NOT_REQUIRED, UNAVAILABLE, AUTH_REQUIRED, BLOCKED и AVAILABLE_NOT_TESTED требуют reason. Любая требуемая capability, которая не имеет AVAILABLE_VERIFIED, переводит итог как минимум в PARTIAL. Лог входит в SHA-256 manifest; маскируй секреты, токены и персональные данные. Наличие названия в списке инструментов не является smoke-check.

## Source JSONL

Одна JSON-запись на строку. Пример:

    {"source_id":"S-001","title":"Manufacturer specification","locator":"https://example.org/spec","scope":"model X, rated voltage section","access_method":"browser","captured_at":"2026-11-27T12:00:00Z","retrieval_status":"ok","coverage":"complete","query_or_request":"Open rated-voltage section","capture_policy":"raw_artifact","artifact_path":"raw/web/S-001.html","artifact_sha256":"<real SHA-256>","authority":"primary","independence_group":"manufacturer-site"}

retrieval_status: ok, empty, error, skipped. coverage: complete, partial, unknown.

- error/skipped требуют reason.
- empty требует точного query_or_request и ограниченного scope.
- ok требует capture_policy и либо artifact_path с файлом, либо retention_reason для reference-only сохранения.
- Не утверждай, что весь источник сохранён, если сохранена только ссылка.

## Evidence JSONL

    {"evidence_id":"E-001","source_id":"S-001","kind":"quote","locator":"section 2, paragraph 3","captured_at":"2026-11-27T12:03:00Z","excerpt_or_observation":"Rated voltage: 12 V","context":"Manufacturer specification for model X","applicability":{"target_scope":"model X, revision 1","target_name":"Model X","target_version":"revision 1","status":"current"}}

Каждое Evidence ссылается на существующий Source. applicability.status: current, historical, unknown. historical/unknown не подтверждает актуальный Claim как VERIFIED. Нельзя создавать Evidence из error/skipped. empty допускает только bounded_search_result/empty_result, относящийся к ограниченному запросу.

## Claim JSONL

Пример записи:

    {"claim_id":"C-001","statement":"Model X has a rated voltage of 12 V.","type":"FACT","evidence_ids":["E-001"],"scope":"model X, revision 1","status":"VERIFIED","confidence":"high","include_in_report":true,"criticality":"high","numeric_claim":true,"verification":{"mode":"internal_reviewer","reviewer_id":"internal-reviewer","review_session_id":"research-session-1","reviewer_relationship":"internal","execution_mode":"adversarial_second_pass","review_artifact_path":"reviews/C-001.json","checked_at":"2026-11-27T12:20:00Z","checks":{"source_reopened":true,"exact_locator_checked":true,"scope_version_checked":true,"quote_or_observation_matches":true,"counter_evidence_search":true,"numbers_units_rechecked":true},"independent_source_ids":[],"independent_evidence_ids":[],"single_source_rationale":"The manufacturer datasheet is the authoritative primary specification for its own rated value."}}

Для каждого существенного VERIFIED Claim обязателен файл `reviews/<claim-id>.json`. Пример:

    {"claim_id":"C-001","claim_statement":"Model X has a rated voltage of 12 V.","claim_scope":"model X, revision 1","evidence_ids":["E-001"],"independent_source_ids":[],"independent_evidence_ids":[],"reviewer_id":"internal-reviewer","reviewer_session_id":"research-session-1","reviewer_mode":"internal_reviewer","reviewer_relationship":"internal","execution_mode":"adversarial_second_pass","decision":"confirm","checked_at":"2026-11-27T12:20:00Z","checks":{"source_reopened":true,"exact_locator_checked":true,"scope_version_checked":true,"quote_or_observation_matches":true,"counter_evidence_search":true,"numbers_units_rechecked":true}}

Имена session-полей намеренно различаются по объектам: в `claims.jsonl.verification` используется `review_session_id`, а в `reviews/<claim-id>.json` — `reviewer_session_id`. Значения обязаны совпадать; валидатор сравнивает их.

Внутренний ревьюер — обязательная роль текущего исследовательского агента. Используй reviewer-subagent только если его запуск явно разрешён всеми применимыми инструкциями и permissions платформы, пользователя и проекта. Техническая доступность не означает разрешение. При запрете, неясности или конфликте выполни отдельный adversarial second pass самостоятельно; не обходи запрет другим видом делегирования. Не выдавай этот процесс за внешнюю независимую экспертизу. Для VERIFIED требуется mode=internal_reviewer, reviewer_relationship=internal, execution_mode=subagent или adversarial_second_pass, decision=confirm и заполненный review artifact. Валидатор сверяет artifact с Claim.

Внешний reviewer (другой агент или человек) — необязательное дополнение и не требуется для VERIFIED, COMPLETE или PASS. Его можно подключить после выдачи отчёта. Отсутствие внешнего review не блокирует материал.

type: FACT, OBSERVATION, INFERENCE, HYPOTHESIS, UNKNOWN, CONFLICT.
status: VERIFIED, PARTIALLY_VERIFIED, UNVERIFIED, CONFLICTED, REJECTED.

FACT/OBSERVATION требуют Evidence. INFERENCE требует Evidence и reasoning. VERIFIED означает, что Claim подтверждён первоисточником и прошёл внутренний критический reviewer-pass; это не независимая внешняя сертификация. Если внутренний reviewer не подтвердил Claim, используй PARTIALLY_VERIFIED/UNVERIFIED/CONFLICTED и объясни причину. Для critical/high/numeric Claim нужны контрдоказательства, повторная проверка чисел/единиц и независимый источник или single_source_rationale. Независимый источник — это другой источник данных, а не внешний проверяющий. При partial/unknown coverage укажи scope_limitations. Пустой результат — только ограниченное отрицательное OBSERVATION/UNKNOWN с polarity=negative и negative_scope.

## Unknown JSONL

    {"unknown_id":"U-001","question":"Does voltage differ by regional model?","priority":"medium","status":"open","supporting_evidence_ids":[],"contradicting_evidence_ids":[],"what_would_resolve":"Regional model datasheet","include_in_report":true}

priority: critical, high, medium, low. status: open, in_progress, resolved, blocked. Критический открытый Unknown переводит gate в PARTIAL.

## coverage.json

Включает каждую исследовательскую ветку и её статус. Пример:

    {"questions":[{"question_id":"Q-001","question":"What is the rated voltage?","priority":"critical","applicability":"applicable","status":"PASS","source_ids":["S-001"],"evidence_ids":["E-001"],"claim_ids":["C-001"]},{"question_id":"Q-002","question":"Is video analysis needed?","priority":"low","applicability":"not_applicable","status":"NOT_APPLICABLE","reason":"No video is part of this investigation."}]}

PASS требует ссылку на source/evidence/claim. Другой применимый статус требует reason. NOT_APPLICABLE требует объяснение.

## manifest.json

Минимальный пример:

    {"schema_version":"1.0","research_id":"research-device-x-2026-11","target":{"name":"Device X","version":"revision 1"},"created_at":"2026-11-27T12:00:00Z","updated_at":"2026-11-27T12:30:00Z","research_status":"COMPLETE","skill_version":"1.3.2","researcher_id":"agent-a","research_session_id":"session-a","pipeline":[{"step_id":"scope","status":"PASS","result_artifacts":["brief.json"]},{"step_id":"plan","status":"PASS","result_artifacts":["plan.md"]},{"step_id":"tool_preflight","status":"PASS","result_artifacts":["tool-preflight.json"]},{"step_id":"reconnaissance","status":"PASS","result_artifacts":["sources.jsonl"]},{"step_id":"normalization","status":"NOT_APPLICABLE","reason":"No normalized dataset is needed for one value."},{"step_id":"specialist_analysis","status":"PASS","result_artifacts":["analysis/object-model.md"]},{"step_id":"claim_verification","status":"PASS","result_artifacts":["claims.jsonl"]},{"step_id":"archive","status":"PASS","result_artifacts":["manifest.json"]},{"step_id":"report_generation","status":"PASS","result_artifacts":["report.md"]}],"artifacts":[]}

research_status: COMPLETE, PARTIAL, BLOCKED. pipeline содержит девять обязательных step_id из примера. Каждый PASS обязан содержать непустой result_artifacts с существующими файлами; валидатор это проверяет. status: PASS, PARTIAL, BLOCKED, NOT_STARTED, NOT_APPLICABLE. NOT_APPLICABLE всегда имеет reason.

После подготовки запусти validator с --refresh-manifest. Он вычисляет SHA-256 файлов архива, кроме manifest.json и validation-report.json. Массив artifacts в примере пустой только как заготовка до первого запуска; итоговый архив обязан содержать реальные записи хешей. Не вводи хеши вручную.

## Продолжение исследования

1. Прочитай README, manifest и прошлые реестры.
2. Сверь target/version и актуальность Evidence.
3. Повторно используй только подходящие current Evidence.
4. Старые данные помечай historical.
5. Новые захваты сохраняй отдельно.
6. Обнови coverage, report, manifest и validation-report после повторной проверки.