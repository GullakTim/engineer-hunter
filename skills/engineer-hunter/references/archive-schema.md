# Схема долговременного исследовательского досье

## Назначение

Создавай архив, чтобы последующие вопросы пользователя использовали накопленные данные и не повторяли полное исследование без причины. Храни исходные материалы, проверяемые доказательства, выводы, неизвестные и историю изменений.

## Место хранения

Создавай досье в рабочей файловой области пользователя/проекта, отдельно от файлов установленного Skill:

research/<target-slug>/

Не сохраняй персональные досье, клиентские данные, секреты и крупные медиафайлы в репозитории Skill.

## Рекомендуемая структура

    research/<target-slug>/
    ├── README.md
    ├── brief.yaml
    ├── plan.md
    ├── source-map.md
    ├── sources.jsonl
    ├── evidence.jsonl
    ├── claims.jsonl
    ├── object-model.md
    ├── process-map.md
    ├── bom.csv
    ├── sourcing.csv
    ├── unknowns.jsonl
    ├── conflicts.md
    ├── report.md
    ├── manifest.json
    ├── updates/
    └── media/<media-id>/
        ├── metadata.json
        ├── transcript.json
        ├── timeline.json
        └── frames/

Создавай только нужные файлы. Не оставляй пустые артефакты для формального заполнения.

## Правила хранения

- Используй устойчивые IDs: source, evidence, claim, unknown.
- Храни URL и точный locator, автора/организацию, тип, язык, даты публикации и получения, метод доступа, статус и покрытие.
- Сохраняй исходные ответы неизменными; summaries и normalized data — отдельно.
- Сохраняй оригинальные файлы только если это разрешено и действительно нужно.
- Для больших карт создавай краткие summaries и индексы, но оставляй полный raw dataset отдельно.
- Фиксируй coverage, фильтры, временной диапазон и ограничения.
- Указывай hash только если он действительно рассчитан.
- Не сохраняй cookies, API keys, пароли, session tokens и секреты.
- Не копируй полные защищённые авторским правом материалы, если достаточно ссылки и короткого фрагмента.
- Не переписывай историю незаметно: изменения фиксируй в updates/.

## Пример Source JSONL

    {"source_id":"S-0001","url":"<адрес источника>","title":"<название>","publisher":"<автор или организация>","source_type":"official_documentation","language":"en","published_at":null,"captured_at":"<ISO-8601>","access_method":"browser|web_search|crawl|api|cli|user_file","retrieval_status":"ok|empty|error|skipped","review_status":"not_reviewed|reviewed|relevant|not_relevant","coverage":"complete|partial|unknown","scope":"<страница, раздел или выборка>","authority":"primary","limitations":[]}

## Пример Claim JSONL

    {"claim_id":"C-0001","statement":"<проверяемое утверждение>","type":"FACT","evidence_ids":["E-0003"],"confidence":"high|medium|low","scope":"<модель или версия>","valid_as_of":"<дата>","notes":[]}

## Пример Unknown JSONL

    {"unknown_id":"U-0001","question":"<что неизвестно>","priority":"critical|high|medium|low","why_it_matters":"<почему важно>","what_would_resolve":"<какое свидетельство нужно>","supporting_evidence_ids":[],"contradicting_evidence_ids":[],"status":"open|in_progress|resolved|blocked","revision":1}

## Manifest

manifest.json должен содержать:
- schema_version;
- target_id и понятное имя объекта;
- дату создания и последнего обновления;
- модель/версию/регион объекта, если известны;
- перечень файлов;
- статусы исследовательских этапов;
- coverage и существенные ограничения;
- историю обновлений и устаревшие claims.

## Продолжение исследования

1. Найди досье по target slug/ID.
2. Прочитай manifest и README.
3. Проверь модель/версию объекта и актуальность нужных данных.
4. Ответь по сохранённым Evidence и Claims.
5. Выполни точечное обновление только там, где есть пробел или устаревшая информация.
6. Сохрани новые сведения и обнови manifest.
