# Долговременный исследовательский архив

Архив должен позволять следующему запуску/модели отвечать без повторного сбора уже полученных данных. Храни не только summary, но и происхождение выводов.

## Рекомендуемая структура

```text
research/<target-slug>/
├── README.md
├── brief.yaml
├── plan.md
├── source-map.md
├── sources.jsonl
├── evidence.jsonl
├── claims.jsonl
├── object-model.md
├── process-map.md              # если уместно
├── bom.csv                     # если уместно
├── sourcing.csv                # если уместно
├── unknowns.jsonl
├── conflicts.md                # если есть
├── report.md
├── manifest.json
├── updates/
└── media/<media-id>/
    ├── metadata.json
    ├── transcript.vtt|json
    ├── timeline.json
    └── frames/
```

Файлы создаются по релевантности; пустые артефакты не нужны.

## Принципы

- `source_id`, `evidence_id`, `claim_id`, `unknown_id` устойчивы в пределах досье.
- `manifest.json` хранит schema_version, target_id, created_at, updated_at, версию объекта и список файлов.
- Разделяй дату публикации, дату получения и период актуальности.
- Сохраняй URL, заголовок, автора/организацию, тип, язык, даты, метод доступа, статус, выборку и ограничения.
- Сохраняй оригиналы только если это законно и уместно. Не архивируй cookies, credentials и чужие закрытые данные.
- Hash указывай только если реально посчитал.
- Фиксируй coverage: полный crawl не равен полному анализу; исчерпание страниц не доказывает полноту источника.
- Не переписывай историю незаметно: delta записывай в `updates/` с датой и причиной.

## Пример Source JSONL

```json
{"source_id":"S-0001","url":"https://example.org/spec","title":"Official specification","publisher":"Example Corp","source_type":"official_documentation","language":"en","published_at":null,"captured_at":"2026-11-27T10:00:00+02:00","access_method":"browser|web_search|crawl|api|cli|user_file","status":"read|partial|blocked|not_relevant","coverage":"page / section / sampled comments","authority":"primary","limitations":[]}
```

## Пример Claims JSONL

```json
{"claim_id":"C-0001","statement":"Устройство использует USB-C для питания.","type":"FACT","evidence_ids":["E-0003"],"confidence":"high|medium|low","scope":"конкретная модель/ревизия","valid_as_of":"2026-11-27","notes":[]}
```

## Пример Unknowns JSONL

```json
{"unknown_id":"U-0001","question":"Какой контроллер установлен на плате?","priority":"critical|high|medium|low","why_it_matters":"Влияет на повторение электроники","what_would_resolve":"Фото маркировки, схема, datasheet или разборка","supporting_evidence_ids":[],"contradicting_evidence_ids":[],"status":"open|in_progress|resolved|blocked","revision":1}
```

## README досье

За минуту должно быть понятно: что исследуется, когда обновлялось, основные выводы, ключевые неизвестные, карта файлов и версия объекта.

## Ответ по существующему архиву

1. Найди проект.
2. Прочитай manifest и README.
3. Сверь дату/версию объекта и актуальность.
4. Ответь по Evidence/Claims с локаторами.
5. Если нужны свежие данные — выполни точечный delta research.
6. Запиши update и обнови manifest.
