# BRIEF-AND-INTERVIEW-SPEC

**Статус:** Implementation Spec к Architecture v1, редакция 5. Нормативный контракт поведения; не разрешение на реализацию и не замена архитектуры.

**База:** Architecture v1, редакция 4 (`ARCHITECTURE.md`), prior-art исследование `PRIOR-ART-HUMAN-INTERACTION.md`, срез `feature/human-interaction-protocol` от `2ce991712f3cd7ae811bd3dc4c3b9dbf56be9ca0`.

**Связанные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) — единая целевая архитектура и границы; [PRIOR-ART-HUMAN-INTERACTION.md](PRIOR-ART-HUMAN-INTERACTION.md) — prior-art основание механизмов.

---

## 0. Назначение, границы и способ чтения

### 0.1. Что фиксирует документ

Spec описывает полный протокол взаимодействия владельца с Engineering-Hanter: приём сырого рассказа, нормализацию Brief, происхождение сведений, выбор вопросов, права решений, противоречия, влияние изменений, достаточность, паузу и возобновление. Он охватывает S0–S6 и все гейты EH-0…EH-6.

Протокол не является «интервью для заполнения формы». Его задача — как можно раньше получить достаточное понимание, самостоятельно закрыть доступные неизвестные и продолжать полезную работу, не ожидая команды «достаточно, выполняй».

### 0.2. Что документ не делает

- не вводит новый runtime, оркестратор или LangGraph;
- не создаёт пятый реестр и не заменяет четыре существующих;
- не меняет финансовые, safety- и decision-инварианты Architecture v1 редакции 4;
- не требует согласования владельцем каждого внутреннего шага;
- не делает software-поля обязательными для физических, электронных, материальных, процессных или бизнес-задач;
- не запускает тесты и не объявляет сценарии пройденными.

### 0.3. Термины

| Термин | Значение |
|---|---|
| **Сырой вход** | Неизменённое сообщение, файл, изображение, транскрипт или измерение, полученное от владельца или приложенное им. |
| **Owner input** | Запись в `brief.owner_inputs[]`: сообщение, ответ, исправление, делегирование, отказ или директива. |
| **Brief** | Текущая нормализованная версия понимания: `brief.json`. Не сырой текст и не отчёт. |
| **Поле Brief** | Типизированная запись `BriefField` с единицей, условиями, провенансом и статусом. |
| **Вопрос владельцу** | Запись `coverage.owner_questions[]`; не хранится в `waiting_for_user`. |
| **Неизвестное** | Запись `unknowns.jsonl`; включает фактические, расчётные, измерительные, рисковые и противоречивые пробелы. |
| **Противоречие** | Неизвестное с `type=contradiction`; оба утверждения и источники сохраняются. |
| **Достаточность** | Разрешение начать работу, сравнение или окончательное действие; три разных уровня. |
| **Влияние** | `ImpactReport`: какие объекты стали stale, invalidated, требуют пересчёта, перепроверки или пересмотра. |

### 0.4. Маркеры нормативности

В документе используются **ДОЛЖЕН**, **НЕ ДОЛЖЕН**, **СЛЕДУЕТ** и **МОЖЕТ** в обычном нормативном смысле. Если правило не помечено иначе, оно обязательно для реализации протокола.

---

## 1. Принципы и инварианты

1. **Сырьё неизменяемо, понимание версионируется.** Исходные сообщения и файлы не перезаписываются. Нормализованный Brief получает новую версию; старая версия остаётся читаемой.
2. **Один объект — одно каноническое место.** Текущий Brief — `brief.json`; его история — `brief/revisions/`; вопросы — `coverage.owner_questions[]`; неизвестные и противоречия — `unknowns.jsonl`; прогресс — `manifest.progress`.
3. **Владелец авторитетен в своих фактах, предпочтениях и целях, но не во внешнем мире.** Его сообщение не становится подтверждением datasheet, закона или физического свойства.
4. **Агент сначала ищет, считает, проверяет и только потом спрашивает.** Вопрос владельцу — последний инструмент, а не первый.
5. **Происхождение, способ получения, уверенность и способ разрешения — разные измерения.** Нельзя заменять одно другим.
6. **Противоречие не разрешается молча.** Оба утверждения сохраняются; исключение — точный обратимый пересчёт единиц без потери источника.
7. **Достаточность имеет три уровня.** Начать исследование, сравнить варианты и разрешить окончательное действие — разные гейты.
8. **Один активный блокирующий запрос.** Одновременно владельцу может быть предъявлен пакет независимых вопросов, но `waiting_for_user` содержит не более одного активного блокирующего вопроса; при паузе — ровно один, без паузы — `null`.
9. **Неблокирующий вопрос не останавливает исследование.** Он хранится как `queued`/`deferred`, а не превращается в паузу.
10. **Ответ меняет затронутое, а не весь проект.** Влияние считается по зависимостям; история и прежние выводы не удаляются.
11. **Нет обязательного согласования каждого шага.** Вмешательство владельца требуется для значимого решения, риска, безопасности, закона, необратимости или существенной стоимости.
12. **Единицы и условия обязательны для количественных утверждений.** Число без единицы и условий не является полным инженерным значением.
13. **Нельзя выдавать допущение за факт, расчёт за измерение, а планируемое испытание за подтверждённое свойство.**
14. **Язык вопросов — язык владельца.** Исходные цитаты сохраняются в оригинале; нормализация и отчёт — на выбранном языке.
15. **Безопасность и закон не становятся предметом делегирования или «принятия риска».**

---

## 2. Каноническая карта данных

### 2.1. Файлы и роли

| Файл или каталог | Каноническая роль | Что не является |
|---|---|---|
| `brief.json` | Текущая версия Brief, `owner_inputs[]`, поля, ограничения, критерии, risk/thresholds, `impact_reports[]`, `version_history[]`. | Не сырой текст; не второй экземпляр отчёта. |
| `brief/revisions/BRIEF-NNNN.json` | Неизменяемые снимки прошлых версий Brief. | Не текущий Brief; не источник прогресса. |
| `raw/inputs/` | Неизменённые исходные сообщения, транскрипты, изображения, документы, таблицы. | Не нормализованные значения. |
| `derived/` | OCR, ASR, парсинг, извлечённые поля и таблицы с методом и уверенностью. | Не факт и не замена оригиналу. |
| `coverage.json.questions[]` | Исследовательские Decision Questions с планками. | Не журнал вопросов владельцу. |
| `coverage.json.owner_questions[]` | Канонический жизненный цикл вопросов владельцу. | Не `waiting_for_user`; не второй Brief. |
| `unknowns.jsonl` | Неизвестные, включая `type=contradiction`. | Не отдельный реестр противоречий. |
| `sources.jsonl` | Source: откуда, когда, для какой модели/региона. | Не интерпретация. |
| `evidence.jsonl` | Evidence: фрагмент, измерение, документ, оффер. | Не вывод. |
| `claims.jsonl` | Claim: атомарное утверждение с типом, origin/method и статусом. | Не Brief-поле и не решение. |
| `options.json` | Варианты решения. | Не вопросы. |
| `decision.json` | Решение и `action_gate`. | Не второй статус прогресса. |
| `manifest.progress` | Единственный источник текущего прогресса, `next_action` и `waiting_for_user`. | Не хранилище текста вопросов. |
| `report.md` | Человекочитаемый результат. | Не источник истины для Brief. |

**Запрещены как параллельные источники истины:** `contradictions.jsonl`, `questions.jsonl`, `brief-raw.md` как единственный Brief, второй `manifest.progress`, второй `decision.json`, копия вопроса в `waiting_for_user`.

### 2.2. Пространства ID

| Префикс | Объект | Где живёт |
|---|---|---|
| `IN-` | Вход или ответ владельца | `brief.owner_inputs[]` |
| `F-` | Поле Brief | `brief.fields{}` |
| `CON-` | Ограничение | `brief.constraints[]` |
| `CR-` | Критерий успеха | `brief.success_criteria[]` |
| `Q-` | Вопрос владельцу | `coverage.owner_questions[]` |
| `DQ-` | Исследовательский Decision Question | `coverage.questions[]` |
| `U-` | Неизвестное или противоречие | `unknowns.jsonl` |
| `S-` | Source | `sources.jsonl` |
| `E-` | Evidence | `evidence.jsonl` |
| `C-` | Claim | `claims.jsonl` |
| `O-` | Option | `options.json` |
| `IMP-` | Impact report | `brief.impact_reports[]` |

ID не переиспользуются. Удаление объекта запрещено; допустимы `superseded`, `withdrawn`, `not_applicable` с причиной.

### 2.3. Версии схемы

- `brief.schema_version` — версия контракта Brief, для этого документа `2.0`.
- `brief.brief_version` — целое, монотонно растёт при материальном изменении.
- `brief.supersedes` — предыдущая `brief_version` или `null`.
- `brief.version_history[]` — путь, SHA-256 и время каждого снимка.
- Старый Brief читается в режиме legacy, но не получает автоматически новые поля и не объявляется `research_ready` без проверки.

---

## 3. Вход и сохранение сырья

### 3.1. Типы входа

`owner_inputs[].kind` принимает:

`message`, `voice_transcript`, `photo`, `sketch`, `cad`, `datasheet`, `manual`, `measurement_table`, `test_report`, `specification`, `supplier_offer`, `answer`, `correction`, `delegation`, `refusal`, `directive`, `other`.

Один вход может содержать несколько модальностей; тогда создаются отдельные записи с одним `batch_id` и ссылками друг на друга. Текстовая часть не должна терять оригинальную формулировку.

### 3.2. Запись `owner_inputs[]`

| Поле | Тип | Обязательность | Смысл |
|---|---|---|---|
| `input_id` | `IN-…` | да | Уникальный ID; не переиспользуется. |
| `kind` | enum | да | Тип входа. |
| `received_at` | ISO-8601 | да | Когда получено. |
| `language` | BCP-47 | да | Язык исходного owner input; для смешанного/неизвестного языка допустим `und`. Не выводить язык из языка интерфейса/ответа агента. |
| `raw_path` | путь | да | Файл в `raw/inputs/`; оригинал. |
| `raw_sha256` | hex | да | Хеш исходных байт. |
| `bytes` | integer | да | Размер. |
| `verbatim` | boolean | да | Текст/транскрипт сохранён дословно. |
| `extraction` | object/null | при наличии | При `verbatim=false` обязателен объект `{method, source, limitations}`; дополнительные поля `tool`, `confidence`, `artifact_path`, `needs_confirmation` допустимы. При `verbatim=true` — `null`. |
| `question_id` | `Q-…`/null | для ответа | Какой вопрос закрывает вход. |
| `answer_type` | enum/null | для ответа | `answered`, `partial`, `unknown`, `delegate`, `refuse`. |
| `answer_value` | any/null | для ответа | Нормализованное значение; оригинал — в raw. |
| `delegation` | object/null | для делегирования | Границы делегирования. |
| `risk_acceptance` | object/null | для accept_risk | `{residual_risk, consequences, scope, accepted_at}`; отдельно от `answer_value`. |
| `directive` | object/null | для директивы | Например, запрет вопросов до триггера. |
| `supersedes` | `IN-…`/null | при исправлении | Предыдущий вход; старый не удаляется. |
| `batch_id` | `B-…`/null | для пакета | Группа сообщений/файлов одного хода. |
| `affected_ids` | массив | да | Поля/вопросы/объекты, на которые повлиял вход. |
| `impact_id` | `IMP-…`/null | при влиянии | Ссылка на отчёт влияния. |

### 3.3. Правила приёма

1. Каждый вход сначала сохраняется в `raw/inputs/` и только потом интерпретируется.
2. `raw_path` и `raw_sha256` обязательны; ручная правка raw запрещена. Новый захват — новый `IN-…`.
3. OCR/ASR/vision/parser, перевод, конспектирование и импорт контекста создают `derived/`-артефакт и `extraction`; это извлечение, а не дословный ввод владельца. `verbatim=false`.
4. `extraction.needs_confirmation=true`, если возможна ошибка распознавания, влияющая на решение.
5. Секреты, токены, пароли и лишние персональные данные удаляются до записи в архив; факт удаления фиксируется, исходный секрет не сохраняется.
6. Несколько сообщений подряд принимаются без вопросов; агент не обязан отвечать после каждого.
7. Исправление создаёт новый `IN-…` с `supersedes`; предыдущая запись и её влияние сохраняются.
8. Приложенный datasheet — вход владельца и одновременно Source с `source_type` и `raw_input_id`; это не делает его автоматически истинным для конкретного экземпляра.
9. Если вход противоречит ранее сказанному, создаётся `U-…` с `type=contradiction`; не выбирается «последний победил».
10. `owner_inputs[]` — append-only. `owner_inputs[]` не хранит вопросы агента; вопросы живут в `coverage.owner_questions[]`.

### 3.4. `story_raw` и совместимость

- Для нового архива `brief.story_raw` — объект `{input_id: "IN-001"}`; это ссылка на первый содержательный вход.
- Legacy-строка в `story_raw` сохраняется как есть и не переписывается; при миграции создаётся `IN-…` и ссылка, но исходная строка остаётся в legacy-поле.
- `story_raw` не является вторым хранилищем текста: текст находится в `raw/inputs/`.

### 3.5. Понимание задачи и поправка владельца

Это часть S0, а не отдельный этап и не гейт.

1. После приёма первого содержательного пакета входов агент формирует краткое нормализованное понимание: цель, ожидаемый результат, границы, основные ограничения, услышанные предпочтения и существенные неизвестные.
2. В сообщении владельцу отдельно помечается, что является его словами, а что — интерпретацией или предположением агента. Для слов указываются `IN-…` и, где полезно, короткая цитата; для интерпретации — `origin=agent`, `method=inferred|assumed` и `field_id`.
3. Владелец получает возможность поправить понимание. Это приглашение, а не запрос обязательного подтверждения: `waiting_for_user` для него не создаётся, если есть полезное следующее действие.
4. Исправление сохраняется как новый `IN-…` с `kind=correction`, `supersedes` (если исправляется конкретный вход), `affected_ids` и, при существенном изменении, `ImpactReport`. Запись добавляется в `owner_inputs[]`, не заменяя старую. При необходимости создаётся новая версия Brief. Исходные raw-слова не изменяются.
5. Показ понимания не является условием `research_ready` и не блокирует EH-0. Агент начинает полезное действие, не ожидая ответа «всё правильно». Явное «всё верно» можно сохранить как новый вход, но оно не требуется и не превращает интерпретацию в факт.
6. `BriefField.status=confirmed` означает, что значение имеет источник/Claim и не stale; это **не** означает, что владелец подтвердил интерпретацию агента. `understanding_check.status=shown` также не означает одобрения; только `corrected` фиксирует полученную поправку.

```json
{
  "shown_at": "2026-03-01T10:03:00Z",
  "basis_input_ids": ["IN-001"],
  "field_ids": ["F-001", "F-002", "F-003"],
  "status": "shown",
  "correction_input_ids": []
}
```

`status`: `not_shown`, `shown`, `corrected`. `not_shown` допустим только до первого показа; `corrected` требует непустой `correction_input_ids`. Это состояние понимания, а не подтверждение и не `risk_acceptance`.

---

## 4. Нормализованный Brief

### 4.1. Верхний уровень `brief.json`

| Поле | Тип | Обязательность | Смысл |
|---|---|---|---|
| `schema_version` | `"2.0"` | да | Версия контракта. |
| `brief_id` | `BRIEF-…` | да | Идентификатор исследования. |
| `brief_version` | integer | да | Текущая версия. |
| `supersedes` | integer/null | да | Предыдущая версия. |
| `status` | enum | да | `draft`, `research_ready`, `compare_ready`, `decision_ready`, `blocked`, `superseded`. |
| `created_at`, `updated_at` | ISO-8601 | да | Время. |
| `language`, `region` | BCP-47 / ISO | да | Язык и рынок; регион влияет на нормы, единицы и доступность. |
| `story_raw` | object/string | да | Ссылка на первый вход; legacy-строка допустима. |
| `owner_inputs` | array | да | Append-only журнал входов и ответов. |
| `understanding_check` | object | да | `{shown_at,basis_input_ids,field_ids,status,correction_input_ids}`; `shown` — показ, не одобрение и не гейт. |
| `need_statement` | `BriefField` | да | Потребность и желаемый результат. |
| `fields` | object `F-…` | да | Типизированные инженерные поля. |
| `constraints` | array `CON-…` | да | Ограничения и предпочтения. |
| `success_criteria` | array `CR-…` | да | Проверяемые критерии успеха. |
| `risk` | object | да | `risk_class`, `basis`, `evidence_regime`, `decided_by`. |
| `thresholds` | object | да | `p0_purchase`, `p1_purchase`, `r2_financial`, `r3_financial`, `currency`. |
| `freshness_policy` | object/null | да | Классы свежести; `null` означает дефолты Architecture v1. |
| `version_history` | array | да | Снимки и хеши. |
| `impact_reports` | array | да | Append-only журнал влияния. |

`fields` — объект, ключом которого является `field_id`. Это не второй Brief: значение, единица и провенанс хранятся в одном `BriefField`.

### 4.2. `BriefField`

| Поле | Тип | Обязательность | Правило |
|---|---|---|---|
| `field_id` | `F-…` | да | Стабильный ID. |
| `path` | dot-path | да | Например, `physical.mass.dry`. |
| `group` | enum | да | `identity`, `requirements`, `physical`, `production`, `verification`, `commercial`, `risk`, `domain`. |
| `label` | string | да | Человеческое название. |
| `value` | scalar/object/array/null | да | `null` только при `status=open`/`to_test`/`assumption`. |
| `unit` | string/null | для количественного | SI по умолчанию; локальная единица допустима с пересчётом. |
| `range` | object/null | опционально | `{min,max,unit}`; не заменяет `value`, если значение точное. |
| `tolerance` | object/null | опционально | `{minus,plus,unit}` или `{lower,upper,unit}`. |
| `conditions` | string/null | для измеряемых | Условия, при которых значение действительно. |
| `applicability` | enum | да | `required`, `optional`, `not_applicable`, `unknown`. |
| `origin` | enum | да | `owner`, `external`, `measurement`, `agent`, `mixed`. |
| `method` | enum | да | `reported`, `observed`, `measured`, `calculated`, `inferred`, `assumed`, `hypothesized`. |
| `confidence` | enum | да | `high`, `medium`, `low`. |
| `uncertainty` | object/null | при существенности | `{kind,value,unit,coverage}`; `kind`: `none`, `range`, `expanded`, `standard`, `qualitative`. |
| `source_ids` | array | для external/measurement | Source, подтверждающие значение. |
| `input_ids` | array | для owner | Входы владельца. |
| `evidence_ids` | array | по применимости | Evidence. |
| `claim_ids` | array | по применимости | Claim, если значение выражено утверждением. |
| `status` | enum | да | `open`, `confirmed`, `assumption`, `to_test`, `delegated`, `risk_accepted`, `conflicted`, `not_applicable`. |
| `freshness` | enum | да | `fresh`, `stale`, `unknown`. |
| `resolution` | enum | да | `research`, `calculate`, `test`, `ask_owner`, `delegate`, `accept_risk`, `competent_confirmation`, `not_applicable`. |
| `decision_right` | enum | да | `agent`, `owner`, `competent_person`. |
| `risk_authority` | enum | да | `none`, `agent`, `owner`, `competent_person`. |
| `verification` | object/null | для критериев | `{method,acceptance,test_plan_id}`; `method`: `test`, `inspection`, `analysis`, `demonstration`. |
| `owner_visible` | boolean | да | Показывать ли владельцу существенное значение/конфликт. |
| `question_id` | `Q-…`/null | при вопросе | Активный/последний вопрос. |
| `reason` | string/null | для `not_applicable`/`withdrawn` | Причина; обязательна для этих статусов. |
| `superseded_by` | `F-…`/null | при замене | Новое поле/версия; старое сохраняется. |
| `updated_at` | ISO-8601 | да | Время изменения. |

### 4.3. Допустимые комбинации

| `status` | `resolution` | Условие |
|---|---|---|
| `confirmed` | `research`, `calculate`, `test`, `delegate`, `not_applicable` | Есть источник/Claim/запись делегирования; `freshness != stale`; это подтверждение значения, а не одобрение интерпретации владельцем. |
| `assumption` | `calculate`, `research`, `test` | `origin=agent`, `method=inferred/assumed`; владелец не является автором допущения. |
| `to_test` | `test` | Есть `test_plan` или `next_action` на его создание; значение не считается фактом. |
| `delegated` | `delegate` | Есть `IN-…` с `delegation`; полномочие не нарушает D2/D3. |
| `risk_accepted` | `accept_risk` | Есть явная запись владельца, `risk_acceptance`, residual risk и отсутствие safety/legal запрета. |
| `conflicted` | `ask_owner`, `research`, `test`, `competent_confirmation` | Есть `U-…` типа `contradiction`; оба утверждения сохранены. |
| `open` | любое | `value=null`; есть `next_action` или вопрос. |
| `not_applicable` | `not_applicable` | Есть причина. |

**Запрещено:** `confirmed` без источника/Claim; `assumption` с `origin=owner`; `risk_accepted` для безопасности/закона; `to_test` без плана или next action; `confirmed` при `freshness=stale` без перепроверки.

### 4.4. Универсальное ядро полей

| Группа | Обязательные поля ядра | Условные поля |
|---|---|---|
| `identity` | `object`, `purpose`, `system_boundary` | `stakeholders`, `environment`, `lifecycle` |
| `requirements` | `need_statement`; хотя бы один `success_criterion` или явное Unknown | `functions`, `performance`, `interfaces`, `operating_modes`, `duty_cycle` |
| `physical` | — | `materials`, `dimensions`, `mass`, `tolerances`, `surface`, `thermal`, `loads` |
| `production` | — | `process`, `tooling`, `assembly`, `joining`, `inspection`, `volume`, `lead_time` |
| `verification` | для каждого критерия — `verification.method` | `test_plan`, `instrumentation`, `sample_size` |
| `commercial` | `region` | `currency` (при стоимости), `budget`, `target_cost`, `supplier`, `logistics`, `warranty` |
| `risk` | `risk_class`, `basis` | `L`, `hazards`, `regulatory`, `end_of_life` |
| `domain` | — | Доменные расширения §4.5. |

Обязательны только `need_statement`, `object`, `purpose`, `system_boundary`, `risk_class`/`basis`, `region`, а также критерий успеха или Unknown с планом его определения. Остальные поля обязательны только по применимости; отсутствие поля — `not_applicable` с причиной или Unknown, а не выдуманное значение.

### 4.5. Доменные расширения

| Домен | Дополнительные поля |
|---|---|
| **Физическое изделие / механика** | `loads`, `materials`, `dimensions`, `mass`, `tolerances`, `surface`, `thermal`, `fatigue`, `manufacturing_process`, `assembly`, `inspection`, `test_plan`. |
| **Электроника** | `voltage`, `current`, `power`, `efficiency`, `interfaces`, `connectors`, `protocols`, `emc`, `thermal`, `battery`, `certification`. |
| **Материалы / процесс** | `material_grade`, `process_window`, `temperature`, `pressure`, `throughput`, `yield`, `tolerances`, `utilities`, `safety`, `inspection`. |
| **Software / AI** | `interfaces`, `protocols`, `data`, `security`, `deployment`, `slo`, `failure_modes`, `human_factors`; software-поля не обязательны для не-software задач. |
| **Бизнес / рынок** | `market`, `unit_economics`, `volume`, `lead_time`, `compliance`, `operations`, `warranty`, `total_cost`. |

### 4.6. Ограничения и критерии

`constraints[]` — ограничения и предпочтения:

```text
CON-001 {kind, statement, value?, unit?, mandatory: must|should|may,
          origin, method, input_ids/source_ids, field_ids, status, reason?}
```

`success_criteria[]` — проверяемые критерии:

```text
CR-001 {statement, metric, target, unit, verification: {method, acceptance, test_plan_id},
        priority: must|should|could, origin, input_ids/source_ids, status}
```

`kind` ограничения: `limit`, `interface`, `environment`, `budget`, `schedule`, `legal`, `safety`, `preference`, `other`. Предпочтение — не факт и не требование; оно хранится с `mandatory=should|may`.

### 4.7. Минимум для EH-0

`research_ready` не требует заполнения всех полей. Требуются:

1. сохранённый raw input с хешем;
2. `need_statement` и `object/purpose`;
3. `system_boundary` или явный Unknown с `next_action`;
4. хотя бы один критерий успеха либо явный Unknown с планом его определения;
5. `risk_class` и `basis`;
6. `region` и `language`;
7. `next_action` одного из типов `search`, `calculate`, `measure`, `test`, `analyze`, `review`;
8. отсутствие start-blocking неизвестного (см. §8);
9. owner-visible противоречия показаны или поставлены в очередь, а не скрыты.

Бюджет, точные технические параметры, материалы, допуски и полный TCO **не обязательны** для EH-0. Они могут быть Unknown, assumption или `not_applicable`. Показ `understanding_check` выполняется в S0, но его подтверждение владельцем **не входит** в условия `research_ready`: это не гейт.

### 4.8. Алгоритм формирования

```text
1. Сохранить все входы; не задавать вопросы во время приёма, если можно продолжить.
2. Выделить потребность, объект, границу, критерии, ограничения, риск.
3. Для каждого сведения создать BriefField/Constraint/Criterion с origin, method, confidence.
4. Сформировать understanding_check и показать краткое понимание: цель, результат, ограничения, предпочтения, существенные Unknowns; отделить слова владельца от интерпретации. Не ждать ответа.
5. Найти уже известные ответы в документах и предыдущих сообщениях; не спрашивать повторно.
6. Разделить открытые сведения по resolution: research/calculate/test/ask_owner/delegate/accept_risk/competent_confirmation.
7. Создать Unknown для каждого существенного пробела; связать с полем/вопросом/решением.
8. Проверить противоречия; не выбирать победителя молча.
9. Проверить research_ready; если есть полезное действие — начать, не ожидая команды.
10. Если полезного действия нет, а blocking owner-only остаётся — один waiting question.
11. Записать версию Brief и impact report, если что-то изменилось.
```

### 4.9. Изменение Brief

1. Материальное изменение создаёт новую `brief_version`; `supersedes` указывает предыдущую.
2. Перед изменением текущая версия копируется в `brief/revisions/BRIEF-NNNN.json` с SHA-256.
3. Новый `IN-…` получает `affected_ids`; для high-impact изменения создаётся `IMP-…`.
4. Старые значения не удаляются; они получают `superseded_by` или остаются в истории.
5. Если изменилась цель/ограничение, переоткрываются Options и Decision Questions; если параметр — только затронутые расчёты; если Evidence — затронутые Claims.
6. Версия Brief не меняется от косметического переименования или форматирования; меняется от смысла, единицы, условия, статуса или источника.

### 4.10. Legacy и совместимость

- Старый `brief.json` без `brief_version` читается как версия 1; отсутствующие поля не подставляются автоматически.
- Legacy `story_raw`-строка сохраняется; новый `owner_inputs[]` добавляется только при новом захвате.
- `brief.schema_version=2.0` не означает, что старый архив автоматически стал 2.0; миграция — отдельное осознанное действие.
- Старые поля `target`/`objective` не удаляются; они отображаются в `object`/`need_statement` только при явной миграции.

---

## 5. Провенанс и отображение в Source / Evidence / Claim

### 5.1. Сохраняемая цепочка

```text
raw input → Source → Evidence → Claim → BriefField / Option / Decision / Report
```

Не каждый объект обязан пройти всю цепочку. Владельческое предпочтение может быть `Constraint` без Claim; внешний факт обязан иметь Source и Evidence; расчёт — исходные Claims и метод; измерение — протокол и прибор.

### 5.2. Source

`Source` отвечает на вопросы «откуда», «когда», «для какого региона/модели», «насколько первичен». Минимально: `source_id`, `locator`, `source_type`, `captured_at`, `retrieval_status`, `authority`, `artifact_path`, `artifact_sha256`.

Дополнительно для этого протокола:

| Поле | Значение |
|---|---|
| `source_type` | `owner_message`, `owner_document`, `manufacturer`, `supplier`, `standard`, `regulator`, `test_lab`, `measurement`, `marketplace`, `other`. |
| `raw_input_id` | `IN-…`, если источник приложен владельцем. |
| `publisher` | Кто опубликовал. |
| `independence_group` | Группа независимости; одинаковые перепечатки — не независимые подтверждения. |
| `applicability` | Модель, регион, редакция, условия. |
| `freshness_class` | `stable`, `seasonal`, `volatile`, `unknown`. |

### 5.3. Evidence

`Evidence` — фрагмент, наблюдение, измерение, документ или оффер, привязанный к Source. Оно не является выводом. Для инженерных значений Evidence должно содержать условия и единицы либо ссылку на них.

Дополнительно: `raw_input_id`, `extraction_method`, `extraction_confidence`, `conditions`, `measurement`, `stale`, `supersedes`.

`evidence.stale=true` означает, что Evidence больше не подтверждает текущее состояние; запись не удаляется и не переписывается.

### 5.4. Claim

`Claim` — атомарное утверждение. Обязательные поля остаются по `archive-schema.md`: `claim_id`, `statement`, `type`, `evidence_ids`, `scope`, `status`, `confidence`, `verification`.

Дополнительно:

| Поле | Значение |
|---|---|
| `origin` | `owner`, `external`, `measurement`, `agent`, `mixed`. |
| `method` | `reported`, `observed`, `measured`, `calculated`, `inferred`, `assumed`, `hypothesized`. |
| `derived_from` | `claim_ids`, `evidence_ids`, `calculation_id`. |
| `origin_mix` | Для `mixed`: вклад сторон и что именно принадлежит владельцу. |
| `materiality` | `decision`, `option`, `context`. |
| `falsifier` | Что опровергнет `HYPOTHESIS`. |
| `stale` | boolean; не заменяет `status`. |
| `as_of` | Дата актуальности. |
| `scope_limitations` | Где утверждение не действует. |

### 5.5. Матрица origin × method

| origin | Допустимые method | Типичный статус |
|---|---|---|
| `owner` | `reported`, `observed` | `FACT`/`OBSERVATION`; статус `ACCEPTED` для собственного факта/наблюдения; требование — `Constraint`/`Criterion`, не Claim. |
| `external` | `reported`, `observed` | `VERIFIED`/`PARTIALLY_VERIFIED` после проверки применимости. |
| `measurement` | `measured` | `VERIFIED` при валидном протоколе; иначе `PARTIALLY_VERIFIED`. |
| `agent` | `calculated`, `inferred`, `assumed`, `hypothesized` | `VERIFIED` только для расчёта; `UNVERIFIED`/`HYPOTHESIS` для остального. |
| `mixed` | `calculated`, `inferred` | По слабейшему существенному входу; `origin_mix` обязателен. |

**Запрещено:** `origin=owner`, `method=assumed`; `origin=agent`, `method=reported`; `origin=measurement`, `method=inferred`; `origin=external`, `method=hypothesized` без явной пометки, что это гипотеза исследователя.

### 5.6. Статусы Claim

| Статус | Значение | Что разрешает |
|---|---|---|
| `VERIFIED` | Проверено для указанной области и условий. | Использовать как факт в расчётах и решениях. |
| `PARTIALLY_VERIFIED` | Проверено частично или с ограничениями. | Использовать с явным ограничением; не для окончательного safety/legal вывода. |
| `UNVERIFIED` | Утверждение есть, проверки нет. | Только как гипотеза/вход для проверки. |
| `CONFLICTED` | Есть существенно противоречащее свидетельство. | Не использовать как основание; показать владельцу при существенности. |
| `REJECTED` | Опровергнуто или неприменимо. | Не использовать; сохранить как историю. |
| `ACCEPTED` | Владелец авторитетно сообщил или наблюдал собственный факт: `origin=owner`, `method=reported|observed`. | Использовать как факт владельца с пометкой «со слов/наблюдение владельца»; не для внешнего мира и не как независимую проверку. |

`ACCEPTED` относится только к собственным фактам/наблюдениям владельца. Это не принятие допущения, не принятие остаточного риска и не подтверждение внешнего утверждения. Принятие остаточного риска — отдельный механизм `risk_acceptance` / Unknown `accepted_risk` / BriefField `risk_accepted`; для безопасности, закона, сертификации и необратимого действия `ACCEPTED` не заменяет доказательство или компетентное подтверждение.

**Разведение типов.** Одинаковое слово `accepted` больше не используется в двух смыслах:

| Объект | Статус/значение | Не означает |
|---|---|---|
| Claim `ACCEPTED` | Собственный факт/наблюдение владельца (`origin=owner`, `method=reported/observed`). | Принятие риска, допущения или внешнего утверждения. |
| BriefField `risk_accepted` | Владелец принял остаточный риск; есть `risk_acceptance` и `resolution=accept_risk`. | Факт, подтверждённое значение или `ACCEPTED` Claim. |
| Unknown `accepted_risk` | Остаточный риск принят владельцем. | Закрытие безопасности/закона или доказательство. |
| BriefField `confirmed` | Значение имеет источник/Claim и не stale. | Одобрение владельцем интерпретации агента; Claim-статус `VERIFIED` — отдельная ось и не выводится из `confirmed`. |

`understanding_check` — отдельное состояние показа понимания; оно не заменяет ни `confirmed`, ни `ACCEPTED`, ни `risk_accepted`.

### 5.7. Отображение в BriefField

- `BriefField.origin/method` описывают происхождение нормализованного значения, а не «истинность».
- `BriefField.status=confirmed` подтверждает наличие источника/Claim и актуальность значения, но не одобрение интерпретации владельцем; для этого существует отдельный `understanding_check`.
- `BriefField.claim_ids` ссылается на Claims; значение поля должно быть совместимо с ними.
- `BriefField.input_ids` обязателен для owner-derived значения.
- `BriefField.source_ids` обязателен для external/measurement.
- `BriefField.verification` описывает, как значение будет принято, а не то, что оно уже принято.
- Если поле и Claim расходятся, это противоречие `U-…`, а не повод молча выбрать одно.

### 5.8. Владелец: факт, требование, предпочтение

| Что сказал владелец | Куда | Как учитывать |
|---|---|---|
| «У меня есть насос 2 м³/ч» | Claim `FACT`, `origin=owner`; статус `ACCEPTED`; при необходимости BriefField | Факт владельца; проверить модель/условия, если важно. |
| «Нужно не дороже 50 000 грн» | `Constraint` `kind=budget` | Требование владельца; не Claim. |
| «Хочу тихо» | `Constraint` `kind=preference`, `mandatory=should` | Предпочтение; не обещание физики. |
| «Наверное, 12 В» | Claim `HYPOTHESIS` или `BriefField.status=open` | Не assumption; владелец не автор допущения агента. |
| «Выбери сам» | `owner_inputs[].delegation` | Делегирование, не факт и не допущение. |
| «Мне всё равно» | `Constraint`/`open` с явной фиксацией | Не solution; если safety/legal — нельзя. |

---

## 6. Неизвестные, решения и риск

### 6.1. Запись `unknowns.jsonl`

| Поле | Тип | Обязательность | Смысл |
|---|---|---|---|
| `unknown_id` | `U-…` | да | Уникальный ID. |
| `question` | string | да | Формулировка пробела; для contradiction — нейтральная формулировка конфликта. |
| `type` | enum | да | `fact`, `preference`, `requirement`, `risk`, `measurement`, `external`, `decision`, `contradiction`. |
| `status` | enum | да | `open`, `in_progress`, `resolved`, `blocked`, `superseded`, `accepted_risk`, `not_applicable`. |
| `priority` | enum | да | `critical`, `high`, `medium`, `low`. |
| `resolution` | enum | да | `research`, `calculate`, `test`, `ask_owner`, `delegate`, `accept_risk`, `competent_confirmation`, `not_applicable`. |
| `decision_right` | enum | да | `agent`, `owner`, `competent_person`. |
| `risk_authority` | enum | да | `none`, `agent`, `owner`, `competent_person`. |
| `impact` | enum | да | `decision`, `option`, `question`, `context`. |
| `blocking` | object/null | да | `{scope: option|question|decision, target_ids, reason}`. |
| `next_action` | object/null | да | `{type, description, target, due_at}`. |
| `test_plan` | object/null | для test | Метод, образец, прибор, критерий, ограничения. |
| `owner_question_id` | `Q-…`/null | при ask_owner | Связанный вопрос. |
| `supporting_evidence_ids` | array | да | Что поддерживает. |
| `contradicting_evidence_ids` | array | да | Что противоречит. |
| `claim_ids` | array | да | Связанные Claims. |
| `affected_ids` | array | да | Поля/опции/решения. |
| `contradiction` | object/null | для type=contradiction | См. §10. |
| `created_at`, `updated_at` | ISO-8601 | да | Время. |
| `resolved_by`, `resolved_at` | string/ISO | при resolved | Кто/когда. |

Поле `what_would_resolve` (текст) сохраняется для совместимости, но `next_action` является нормативным. Если оба есть, они должны быть совместимы.

### 6.2. Классификация

| Тип | Пример | Кто обычно закрывает |
|---|---|---|
| `fact` | Неизвестна фактическая масса существующего узла. | Измерение/документ; владелец — если только он знает. |
| `preference` | Приоритет: тише или дешевле. | Только владелец. |
| `requirement` | Допустимый уровень шума. | Владелец/норма; агент предлагает. |
| `risk` | Приемлем ли остаточный риск. | Владелец; safety — компетентный. |
| `measurement` | Нет данных о вибрации. | Испытание/измерение. |
| `external` | Поставщик не подтвердил срок. | Исследование/запрос. |
| `decision` | Какой вариант выбрать при равных баллах. | По правам решения. |
| `contradiction` | Два несовместимых утверждения. | По классу конфликта. |

### 6.3. Разрешение и полномочия — разные поля

- `resolution` отвечает: **каким способом** закрывается пробел.
- `decision_right` отвечает: **кто вправе выбрать/утвердить**.
- `risk_authority` отвечает: **кто вправе принять остаточный риск**.

Нельзя выводить `decision_right=owner` только из `resolution=ask_owner`: вопрос может быть консультативным, а решение — агентским в рамках делегирования.

### 6.4. Правила `resolution`

| resolution | Условие | Запрет |
|---|---|---|
| `research` | Есть `next_action.type=search/analyze/review`. | Не считать найденное доказанным без Evidence. |
| `calculate` | Есть входные Claims и метод; погрешность указана. | Не выдавать расчёт за измерение. |
| `test` | Есть `test_plan` или next action на его создание. | Не считать план подтверждением. |
| `ask_owner` | Вопрос относится к owner-only или к факту, известному только владельцу. | Не спрашивать то, что можно найти. |
| `delegate` | Есть явное делегирование с границами. | Не делегировать safety/legal/необратимое. |
| `accept_risk` | Есть owner acceptance, residual risk, impact. | Не применять к safety/legal/сертификации. |
| `competent_confirmation` | Требуется компетентное лицо/лаборатория. | Владелец не может заменить его подписью. |
| `not_applicable` | Есть причина. | Не использовать для сокрытия пробела. |

### 6.5. `accept_risk` — только узкий инструмент

`accept_risk` допустим, если одновременно:

1. риск остаточный, а не основной;
2. известны последствия, вероятность/серьёзность и затронутые объекты;
3. владелец явно принял риск в `owner_inputs[]` с `answer_type=answered` и отдельным `risk_acceptance`;
4. нет запрета безопасности, закона, сертификации или обязательного требования;
5. нет необратимого действия, для которого требуется компетентное подтверждение;
6. в `decision.json` остаётся видимая запись `residual_risks[]`.

`accept_risk` **не** является способом закрыть любое неизвестное, заменить испытание, обойти отказ владельца или получить `action_gate=allowed` при safety-риске. Он также не является Claim `ACCEPTED` и не подтверждает понимание задачи: это отдельные `risk_acceptance` (запись владельца), Unknown `accepted_risk` и BriefField `risk_accepted`.

### 6.6. Статусы и переходы

```text
open → in_progress → resolved
open → blocked
open/in_progress → superseded
open/in_progress → accepted_risk (только accept_risk)
open → not_applicable (только с причиной)
blocked → in_progress (после устранения блокера)
```

`resolved` требует `resolved_by`, `resolved_at` и ссылку на решение/Evidence/Claim/вход. `blocked` требует `blocking.reason` и `next_action` либо явного «нет доступного действия».

### 6.7. Blocking

`blocking.scope` сохраняет значения Architecture v1: `option`, `question`, `decision`.

- `option` — блокирует конкретный вариант, но не другие варианты и не исследование.
- `question` — блокирует ответ на исследовательский вопрос/планку, но не все работы.
- `decision` — блокирует окончательное решение/действие, но не сбор данных и не сравнение.

`blocking` не означает «остановить всё». Остановка следует только из §8: если нет ни одного полезного следующего действия, кроме ожидания владельца.

### 6.8. Приоритет

`critical` — safety/legal/необратимость, без него нельзя исключить недопустимый вред. `high` — меняет выбор варианта или окончательное решение. `medium` — влияет на качество/стоимость, но есть обход. `low` — контекст.

`critical` open unknown делает `decision_ready` невозможным и `action_gate` не выше `blocked` или `competent_confirmation_required`; он не обязан блокировать начало исследования.

---

## 7. Вопросы и взаимодействие с владельцем

### 7.1. Каноническая запись `coverage.owner_questions[]`

| Поле | Тип | Обязательность | Смысл |
|---|---|---|---|
| `question_id` | `Q-…` | да | Уникальный ID. |
| `class` | enum | да | `blocking`, `advisory`. |
| `round` | enum | да | `R0`, `R1`, `R2`, `R3`. |
| `batch_id` | `B-…` | да | Пакет, в котором предъявлен вопрос. |
| `status` | enum | да | `draft`, `queued`, `presented`, `waiting`, `answered`, `deferred`, `withdrawn`, `superseded`, `not_needed`. |
| `text` | string | да | Вопрос на языке владельца. |
| `why_now` | string | да | Новое основание: Evidence/тест/противоречие/изменение. |
| `basis_event_ids` | array | да | ID события-основания; пусто только для R0/R1. |
| `linked_unknown_ids` | array | да | Какие Unknown закрывает. |
| `linked_field_ids` | array | да | Какие поля затрагивает. |
| `linked_decision_question_ids` | array | да | Какие Decision Questions. |
| `linked_option_ids` | array | да | Какие варианты. |
| `impact` | enum | да | `high`, `medium`, `low`. |
| `information_value` | object | да | `{uncertainty, impact_weight, irreversibility_weight, score}`. |
| `answer_type` | enum | да | `single_choice`, `multi_choice`, `free_text`, `number`, `boolean`, `delegation`, `refusal`. |
| `options` | array | для choice | `{option_id,label,description,recommended,consequence}`. |
| `default` | object | да | `{kind: recommended|assumption|none, value, rationale}`. |
| `impact_if_unanswered` | string | да | Что будет, если не ответить. |
| `can_continue_meanwhile` | boolean | да | Можно ли продолжать без ответа. |
| `blocking_scope` | enum | да | `none`, `research`, `option`, `decision`, `action`. |
| `blocks_ids` | array | да | Конкретные объекты. |
| `asked_at` | ISO/null | при предъявлении | Когда показан. |
| `needed_since` | ISO/null | при waiting | Когда стал нужен. |
| `answer_input_ids` | array | да | Ответы. |
| `resume_action` | string | да | Что сделать после ответа. |
| `fingerprint` | SHA-256 | да | Защита от повтора. |
| `supersedes` | `Q-…`/null | при замене | Предыдущий вопрос. |
| `created_at` | ISO-8601 | да | Время. |

`blocking_scope=research` означает, что без ответа нельзя выбрать осмысленное следующее исследовательское действие; это редкий случай. `option`/`decision`/`action` блокируют только соответствующий объект.

`default` — не ответ и не согласие. `default.kind=assumption` допустим только для аналитического пробела агента (например, диапазон расхода при отсутствии измерения), но не для предпочтения владельца, бюджета, допустимого риска, безопасности, закона или окончательного действия. Для owner-only пробела используются `none` или `recommended`; `recommended` не применяется автоматически.

### 7.2. `waiting_for_user` — состояние, не хранилище

`manifest.progress.waiting_for_user` имеет вид:

```json
{
  "question_id": "Q-007",
  "batch_id": "B-R2-001",
  "needed_since": "2026-03-04T10:15:00Z",
  "resume_action": "recompute TCO for O-002 and O-003"
}
```

Правила:

1. `question_id` ссылается на существующий `coverage.owner_questions[]`.
2. Текст вопроса, варианты и ответы в `waiting_for_user` не дублируются.
3. `waiting_for_user` не `null` только при статусе вопроса `waiting`.
4. Одновременно **не более одного** вопроса имеет `status=waiting`; если паузы нет, таких вопросов ноль.
5. Остальные вопросы пакета могут быть `presented` или `queued`; они не создают вторую паузу.
6. Если исследование может продолжаться, `waiting_for_user=null`, даже если есть `queued`/`deferred` вопросы.

`pending_questions[]` не хранится. Это вычисляемое представление: `owner_questions[]`, отфильтрованные по `status in {queued, presented, deferred, waiting}`, отсортированные по `information_value.score`.

### 7.3. Раунды и лимиты

| Раунд | Когда | Лимит | Что можно |
|---|---|---|---|
| `R0` | Приём первого входа | 0–1 | Только если без ответа нет ни одного полезного действия. |
| `R1` | После S0/в начале S1, параллельно первому полезному действию | ≤4 | Независимые вопросы, закрывающие старт; не обязательное интервью. |
| `R2` | После появления вариантов, только при реальной развилке | ≤3 | Вопросы, меняющие выбор направления. |
| `R3` | Событийно на S4/S5 | ≤2 за событие | Новое основание: тест, поставщик, противоречие, safety. |

Правила:

1. R1 не является предварительным интервью. Если `research_ready` уже достигнут и есть полезное действие, агент начинает его, а R1-вопросы задаёт параллельно при `can_continue_meanwhile=true`. Ожидание владельца допустимо только при отсутствии другого ценного следующего действия.
2. R2 не обязателен. Если после S2 нет реальной развилки, второй раунд не проводится.
3. R3 не является третьим плановым интервью; это реакция на новое основание.
4. Нельзя повторять вопрос без нового `basis_event_id`; повтор допустим только при новой информации/изменении условий.
5. Если лимит исчерпан, вопросы сверх лимита остаются `queued/deferred` с причиной, а не задаются все сразу.
6. Пакет может содержать несколько независимых вопросов, но активная пауза одна.

### 7.4. Как выбирается вопрос

Кандидат создаётся, если:

- есть Unknown с `resolution=ask_owner`;
- ответ принадлежит владельцу (цель, приоритет, допустимый риск, бюджет/срок, необратимость, закон/безопасность, существенный компромисс);
- исследование/расчёт/тест не могут закрыть пробел;
- ответ меняет вариант, решение или допустимость действия;
- вопрос не дублирует уже данный ответ.

Приоритет:

```text
uncertainty = 1 - confidence_weight
confidence_weight (уверенность): high=0.85, medium=0.55, low=0.25, unknown=0.0
impact_weight: high=3, medium=2, low=1
irreversibility_weight: irreversible=2, reversible=1
score = uncertainty × impact_weight × irreversibility_weight
```

Шкала монотонна: `high` даёт `uncertainty=0.15`, `medium` — `0.45`, `low` — `0.75`, `unknown` — `1.0`. `confidence` — уверенность в значении, а не статус проверки; `VERIFIED` с низкой уверенностью не становится Unknown, но и Unknown не получает меньший вес.

**Инвариант.** При одинаковых `impact_weight` и `irreversibility_weight` уровень `unknown` не может получить меньший `score`, чем любое подтверждённое значение (`high`/`medium`/`low`). Для этого `uncertainty(unknown)=1.0`, а все остальные значения строго меньше 1.0.

Сначала задаются вопросы с большим score и `blocking_scope != none`. Вопрос с `default.kind=recommended` и `can_continue_meanwhile=true` может быть отложен.

### 7.5. Защита от допроса

Перед созданием вопроса агент обязан проверить:

1. Можно ли найти ответ в уже полученных документах/сообщениях?
2. Можно ли измерить/рассчитать/испытать?
3. Можно ли разумно допустить и пометить assumption?
4. Можно ли делегировать выбор агенту в рамках уже данного мандата?
5. Есть ли новый `basis_event_id`?
6. Не является ли вопрос техническим решением, которое агент должен спроектировать сам?

Вопрос не задаётся, если на пункты 1–4 или 6 дан ответ «да». Для R2/R3 вопрос также не задаётся, если пункт 5 — «нет» (нет нового основания).

### 7.6. Пакет и один активный блокирующий вопрос

1. Агент МОЖЕТ сформировать пакет из независимых вопросов одного раунда.
2. Пакет предъявляется одним сообщением; каждый вопрос имеет ID, варианты, рекомендуемый вариант и последствия.
3. Если хост не поддерживает пакет, предъявляется один вопрос; остальные остаются `queued`.
4. Один вопрос получает `status=waiting`; `waiting_for_user` ссылается на него.
5. Остальные вопросы пакета имеют `status=presented`, если видимы, или `queued`, если ещё не показаны.
6. Если ответ на активный вопрос не требуется для следующего полезного действия, он не должен быть `waiting`; исследование продолжается.

### 7.7. Жизненный цикл

```text
draft → queued → presented → waiting → answered
queued → deferred → queued (новое основание)
queued/presented/waiting → withdrawn
queued/presented/waiting → superseded
queued/presented/waiting → not_needed (ответ найден/вопрос снят)
```

| Переход | Условие |
|---|---|
| `draft→queued` | Вопрос валиден, fingerprint уникален, лимит не превышен. |
| `queued→presented` | Пакет показан. |
| `presented→waiting` | Это единственный активный блокирующий вопрос, без которого нет полезного действия. |
| `queued/presented→answered` | Владелец ответил вне активной паузы; ответ всё равно применяется. |
| `waiting→answered` | Получен валидный ответ; `answer_input_ids` непуст. |
| `queued→deferred` | Владелец просил не спрашивать сейчас или вопрос неблокирующий. |
| `любой→withdrawn` | Агент снял вопрос; причина обязательна. |
| `любой→not_needed` | Ответ найден исследованием/документом; ссылка на основание. |

### 7.8. Обработка ответов

| `answer_type` | Что записать | Что нельзя |
|---|---|---|
| `answered` | Новый `IN-…`; нормализованное значение; связанные поля/Claims; impact. | Молча менять несвязанные поля. |
| `partial` | Частичный ответ; какие части закрыты/нет; один follow-up только при новом основании. | Считать весь вопрос закрытым. |
| `unknown` | Unknown остаётся/создаётся; `next_action` research/calculate/test/competent; вопрос `answered`, не повторять. | Выдумать значение или повторять тот же вопрос. |
| `delegate` | `delegation` с границами; `decision_right=agent` в пределах; rationale. | Делегировать safety/legal/необратимое. |
| `refuse` | Отказ, причина, последствия; вопрос `answered`; decision/action не получает согласие. | Превращать отказ в `accept_risk` или молчание. |

Ответ «не знаю» — валидный ответ. Он не является согласием и не делает поле confirmed. Ответ «выбери сам» — делегирование, а не отсутствие ответа. Отказ — не согласие.

### 7.9. Директивы владельца

`directive` в `owner_inputs[]`:

```text
{kind: "no_questions_until"|"no_questions_in_scope"|"ask_only_critical"|"stop",
 scope_ids, trigger, expires_at, reason}
```

Правила:

1. Директива не отменяет safety/legal и не делает недопустимое действие допустимым.
2. Если owner-only вопрос критичен, а директива запрещает спрашивать, агент не выдумывает ответ: он фиксирует `blocked`/`deferred`, продолжает доступное исследование и не выполняет необратимое действие.
3. Директива `ask_only_critical` не запрещает уточнение, без которого можно причинить вред/нарушить закон.
4. Директива имеет срок/триггер; после него вопросы снова допустимы, но без повтора уже отвеченного.

### 7.10. Язык и форма

- Вопросы — на языке владельца; технические термины объясняются.
- Один вопрос — одна развилка; не смешивать независимые решения.
- Варианты имеют последствия и рекомендуемый вариант, если он есть.
- Вопрос не должен содержать скрытого выбора «согласиться с моим техническим решением».
- Если ответ владельца неоднозначен, сначала уточняется смысл, а не подставляется удобная интерпретация.

---

## 8. Достаточность и гейты

### 8.1. Три уровня

| Уровень | Вопрос | Гейт | Что не требуется |
|---|---|---|---|
| **Начать полезное исследование** | Есть ли понятная потребность, граница и полезное следующее действие? | `research_ready` (EH-0) | Бюджет, все параметры, окончательный выбор, полный TCO. |
| **Сравнить варианты и выбрать направление** | Сопоставимы ли варианты по значимым осям? | `compare_ready` (EH-3) | Окончательное подтверждение всех характеристик. |
| **Разрешить окончательное решение/действие** | Доказаны ли решающие утверждения, закрыты ли критичные неизвестные? | `decision_ready` + `action_gate` (EH-6) | Заполнение несущественных полей. |

`ready-with-assumptions` — не четвёртый уровень и не `brief.status`: это метка результата, когда исследование полезно, но часть некритичных сведений заменена видимыми допущениями. Она требует перечисленных assumptions с `origin=agent`/`method=assumed`, явного влияния на вывод и отсутствия допущения, решающего для безопасности, закона или выбора. Это не `decision_ready` и не разрешение действовать; `action_gate` не может быть `allowed`.

### 8.2. `research_ready`

Условия:

1. raw сохранён и хеширован;
2. `need_statement`, `object`, `purpose` есть;
3. `system_boundary` есть или Unknown с валидным `next_action`;
4. есть хотя бы один критерий успеха или Unknown с планом его определения;
5. `risk_class` и `basis` зафиксированы;
6. есть `next_action` типа `search`, `calculate`, `measure`, `test`, `analyze`, `review`;
7. нет start-blocking неизвестного: high/critical Unknown с `blocking.scope` и без валидного research/calculate/test/competent next action, либо owner-only вопрос с `can_continue_meanwhile=false` и без другого полезного действия, либо `accept_risk` без явного acceptance;
8. owner-visible противоречия не скрыты;
9. директива владельца не запрещает данное действие (если запрещает — `blocked`, а не обход).

`research_ready` **не** требует отсутствия всех Unknown. Он требует лишь наличия полезного действия, не нарушающего ограничения. `risk_class` следует Architecture v1 §8: если `L` не установлена или порог `r2_financial` не калиброван, действует минимум R2; бытовой характер задачи сам по себе не даёт R1.

### 8.3. `compare_ready`

Условия:

1. варианты, участвующие в сравнении, имеют одинаковый набор обязательных для решения осей;
2. для каждой оси есть значение, диапазон или явное Unknown с влиянием на сравнение;
3. TCO/стоимость владения сопоставимы по региону, валюте, периоду и допущениям;
4. определены Decision Questions и планки;
5. нет high-impact Unknown, который делает сравнение произвольным, без плана его закрытия;
6. допущения видны и не выдаются за факты;
7. safety/legal ограничения не нарушены.

`compare_ready` может быть достигнут с `PARTIALLY_VERIFIED` по некритичным осям. Он не означает, что окончательный выбор уже сделан.

### 8.4. `decision_ready`

Условия (совместимы с FINAL Architecture v1):

1. решающие Claims `VERIFIED` или `ACCEPTED` как собственный факт/наблюдение владельца (`FACT`/`OBSERVATION`, `origin=owner`, `method=reported|observed`) там, где это допустимо;
2. нет `CONFLICTED`/`REJECTED` среди решающих;
3. нет открытого `critical` Unknown;
4. нет open Unknown с `blocking.scope=decision`; допустим только `accepted_risk` с явным принятием остаточного риска (не safety/legal) или `resolved`; условие не заменяет открытый блокер;
5. `HYPOTHESIS` проверена или явно вынесена в residual risk с ограничением;
6. `ASSUMPTION` не является решающим без проверки/принятия;
7. обязательные требования и ограничения выполнены;
8. safety/legal/сертификация подтверждены компетентным лицом, если применимо;
9. preconditions/epistemic checks выполнены;
10. `action_gate` не `blocked`;
11. отчёт и решение не скрывают residual risks;
12. `brief.status=decision_ready`.

### 8.5. `action_ready`

`action_ready = decision_ready AND action_gate in {allowed, allowed_with_conditions}`.

- `action_gate` — флаг Framework, не официальное разрешение регулятора.
- `allowed_with_conditions` требует перечисленных preconditions и проверки перед действием.
- `blocked`, `competent_confirmation_required`, `requires_owner_decision` не дают `action_ready`.
- `FINAL` исследования не равен `allowed` действия.

### 8.6. Что не блокирует старт

Старт **не** блокируют:

- отсутствие бюджета, если можно исследовать диапазоны и пометить assumption;
- отсутствие точных технических параметров, если есть план измерения/расчёта;
- неполный TCO, если можно собрать его в S3;
- один вариант, заблокированный Unknown, если другие варианты/исследование доступны;
- вопрос, который можно задать неблокирующе (`can_continue_meanwhile=true`);
- `competent_confirmation`, необходимое только для окончательного действия, а не для исследования;
- отсутствие ответа на показ нормализованного понимания (`understanding_check.status=shown`) — показ не гейт и не требует «всё правильно»;
- отсутствие команды «достаточно, выполняй».

### 8.7. Что блокирует

Старт блокирует только совокупность:

1. нет ни одного полезного research/calculate/test/review действия;
2. high/critical Unknown является owner-only и не имеет валидного обхода/допущения;
3. владелец запретил вопросы/действия;
4. продолжение нарушило бы safety/legal/irreversible restriction.

В этом случае `brief.status=blocked`, `waiting_for_user` — один вопрос (если он разрешён), либо `blocked` без вопроса с причиной.

---

## 9. Права решений

### 9.1. Уровни

| Уровень | Кто решает | Что покрывает | Как фиксируется |
|---|---|---|---|
| `D0` | Агент | Исследование, расчёты, обратимые технические выборы внутри ограничений. | `decision_right=agent`, rationale, impact. |
| `D1` | Владелец делегировал | Существенный, но обратимый выбор в заданных границах. | `owner_inputs[].delegation`; `decision_right=agent`; границы. |
| `D2` | Только владелец | Цели/приоритеты, приемлемый риск, бюджет/срок выше порога, необратимость, юридические/существенные коммерческие последствия, окончательное действие. | Явный ответ владельца; `decision_right=owner`. |
| `D3` | Компетентное лицо | Safety, сертификация, регуляторное подтверждение, профессиональная приёмка. | Компетентное подтверждение; `decision_right=competent_person`. |

`D1` не позволяет делегировать `D2`/`D3`. Делегирование «выбери сам» не является согласием на необратимое действие или safety-риск.

### 9.2. Владелец решает только своё

К owner-only относятся:

- цель и приоритеты, включая компромисс «дешевле/быстрее/тише/автономнее»;
- приемлемый остаточный риск и допустимость ограничений;
- бюджет, срок, эксплуатационные и юридические рамки;
- существенно различные стоимость/трудозатраты/автономность/гарантия/скорость;
- разрешение на необратимое действие и окончательную закупку/запуск;
- принятие ограничений или отказ от направления.

Технические решения (схема, материал, алгоритм, конструкция, методика) агент предлагает и обосновывает сам; они не становятся вопросом владельцу только потому, что у агента есть выбор.

### 9.3. Риск: кто принимает

| Ситуация | `risk_authority` |
|---|---|
| Обратимый низкий риск в рамках D0/D1 | `agent` |
| Существенный остаточный риск, не safety/legal | `owner` |
| Safety/legal/сертификация | `competent_person` или `none` |
| Нельзя исключить недопустимый вред | `none`; действие запрещено |

Владелец не может принять риск, который запрещён законом или требует компетентного подтверждения. `accept_risk` не заменяет `competent_confirmation`.

### 9.4. Формат запроса решения

Запрос владельцу на решение содержит:

```text
decision: что именно решается;
why_now: новое основание;
evidence: 2–5 ключевых фактов со ссылками;
options: варианты, включая «не делать»;
recommended: рекомендуемый вариант и почему;
consequences: стоимость/срок/риск/обратимость;
authority: D1/D2/D3 и почему;
deadline: есть ли реальный срок;
if_no_answer: что агент будет делать без ответа (если может).
```

Запрос не маскирует техническое решение под выбор владельца. Если рекомендация очевидна и риск обратим, агент действует и сообщает, а не спрашивает.

### 9.5. `action_gate`

Значения остаются по Architecture v1: `allowed`, `allowed_with_conditions`, `blocked`, `competent_confirmation_required`, `requires_owner_decision`.

| `action_gate` | Условие | `action_ready` |
|---|---|---|
| `allowed` | `decision_ready`, нет residual blocker. | да |
| `allowed_with_conditions` | `decision_ready` + preconditions, проверяемые перед действием. | да, после проверки |
| `requires_owner_decision` | Осталось D2-решение. | нет |
| `competent_confirmation_required` | Нужно D3-подтверждение. | нет |
| `blocked` | Критичное неизвестное/ safety/legal/отказ. | нет |

`action_gate` не является официальным разрешением регулятора и не отменяет обязательные согласования.

### 9.6. Никакого согласования каждого шага

Переходы S1→S2→S3→S4→S5 не требуют отдельного «да» владельца. Вмешательство происходит, когда:

- решение относится к D2/D3;
- появляется существенное противоречие;
- меняется цель/ограничение/бюджет;
- возникает необратимое действие;
- safety/legal требует остановки;
- владелец сам запросил паузу/проверку.

Остальные шаги агент выполняет и отражает в `manifest.progress`/отчёте.

---

## 10. Противоречия

### 10.1. Где хранятся

Противоречие — это `unknowns.jsonl` с `type=contradiction`. Отдельный `contradictions.jsonl` **не вводится**: он дублировал бы ID, статусы, влияние и стал бы пятым реестром.

Если в будущем объём противоречий потребует отдельного файла, это возможно только с отдельным архитектурным решением и обоснованием, а не в этом Spec.

### 10.2. Структура `contradiction`

| Поле | Тип | Смысл |
|---|---|---|
| `class` | enum | Класс конфликта. |
| `a`, `b` | object | Две стороны: `{ref_type, ref_id, statement, conditions, as_of}`. |
| `severity` | enum | `critical`, `high`, `medium`, `low`. |
| `owner_visible` | boolean | Показывать ли владельцу. |
| `resolution_status` | enum | `open`, `normalized`, `clarified`, `resolved`, `accepted_risk`, `blocked`. |
| `resolution_method` | enum | `normalize`, `ask_owner`, `research`, `test`, `competent_confirmation`, `accept_risk`, `block`. |
| `why` | string | Почему это конфликт/почему закрыт. |
| `resolved_by`, `resolved_at` | string/ISO | Кто/когда. |
| `impact_id` | `IMP-…`/null | Влияние. |

`ref_type` — `field`, `constraint`, `criterion`, `claim`, `evidence`, `source`, `input`, `option`. `ref_id` обязателен; `statement` — короткая цитата/нормализация, не замена оригиналу.

### 10.3. Классы

| Класс | Пример | Первый шаг |
|---|---|---|
| `unit_equivalence` | 10 мм и 1 см | Точный пересчёт; не конфликт. |
| `ambiguous_wording` | «тихий» без уровня/расстояния | Уточнить условие/шкалу. |
| `owner_vs_owner` | «бюджет 50k» и «можно 80k» | Показать владельцу; не выбирать последнее. |
| `owner_vs_external` | владелец: 5 А; datasheet: 3 А nominal | Сопоставить условия: continuous/peak, температура, обвязка. |
| `external_vs_external` | два datasheet/поставщика | Проверить модель, редакцию, условия, независимость. |
| `requirement_vs_physical_limit` | требуется масса 5 кг при прочности 10 т | Расчёт/испытание; возможно, переоткрыть требование. |
| `goal_vs_constraint` | «максимально дёшево» и «только премиум-бренд» | Owner-only trade-off с вариантами. |

### 10.4. Нормализация единиц

1. Точный обратимый пересчёт (10 мм = 1 см) — не противоречие, а `unit_equivalence`.
2. Оба исходных значения сохраняются; в BriefField записывается нормализованное значение с `unit` и ссылками на оба входа.
3. Если значение зависит от условий (например, «5 А» при 25 °C и «3 А» при 70 °C), это не эквивалентность и не автоматическое противоречие: фиксируются две применимости. `owner_vs_external` создаётся только тогда, когда обе стороны заявлены для одних и тех же условий.
4. Округление не должно создавать ложное противоречие; допуск/погрешность указываются.
5. Автоматическое «усреднение» двух значений запрещено.

### 10.5. Разбор `owner_vs_external`

1. Сначала определить, что именно утверждает владелец: требование, факт или предположение.
2. Затем сопоставить условия: режим (номинал/пик/непрерывный), температура, обвязка, модель, партия, измерение.
3. Если условия разные — это не противоречие; фиксируются две применимости.
4. Если условия одинаковые и значения несовместимы — создать `U-…` с обеими сторонами и severity.
5. Нельзя автоматически объявлять datasheet истинным, а владельца ошибающимся, или наоборот.
6. Если требование владельца превышает безопасный предел — это не «победа» одной стороны, а блокировка/переоткрытие требования с объяснением.

### 10.6. `owner_visible`

Показывать обязательно, если:

- конфликт влияет на safety/legal/необратимость;
- меняет выбор варианта/бюджет/срок;
- одна из сторон — прямое требование владельца;
- разрешение требует D2/D3;
- владелец ранее просил показывать такие конфликты.

Не показывать можно только полностью нормализованный `unit_equivalence` без материального влияния.

### 10.7. Разрешение

```text
open → normalized (только unit_equivalence)
open → clarified (ответ владельца/контекст)
open → resolved (Evidence/тест/компетентное подтверждение)
open → accepted_risk (только остаточный не-safety риск, owner)
open → blocked (нельзя разрешить/нет доступа)
```

Любой переход, включая `normalized`, требует `resolved_by` и `why`; `normalized` разрешён только для `unit_equivalence` без материального изменения смысла. `accepted_risk` не превращает конфликт в факт и не скрывает его из отчёта.

### 10.8. Отказ владельца и safety

Если владелец отказывается от обязательного safety-действия или требует нарушить закон:

1. это фиксируется как отказ/директива, а не как `accept_risk`;
2. необратимое действие останавливается;
3. создаётся `U-…` `type=risk`/`contradiction` с `owner_visible=true`;
4. отчёт показывает последствия и необходимость компетентного решения;
5. агент не подделывает согласие, не смягчает формулировку и не выдаёт `action_gate=allowed`.

---

## 11. Влияние и версионирование

### 11.1. `ImpactReport`

| Поле | Тип | Смысл |
|---|---|---|
| `impact_id` | `IMP-…` | Уникальный ID. |
| `trigger` | object | `{type: input|evidence|claim|test|source|supplier|decision, id}`. |
| `changed_ids` | array | Что изменилось. |
| `stale_ids` | array | Что потеряло актуальность, но не удалено. |
| `invalidated_ids` | array | Что больше не действительно как основание. |
| `needs_recalculate` | array | Расчёты/TCO. |
| `needs_retest` | array | Испытания/измерения. |
| `needs_review` | array | Claims/Decision Questions. |
| `affected_option_ids` | array | Варианты. |
| `affected_question_ids` | array | Вопросы. |
| `affected_decision_ids` | array | Решения. |
| `affected_report_sections` | array | Разделы отчёта. |
| `action` | enum | `none`, `revalidate`, `recalculate`, `recompare`, `retest`, `reopen_options`, `reopen_decision`, `reopen_brief`. |
| `summary` | string | Что произошло и что делать. |
| `created_at` | ISO-8601 | Время. |

`ImpactReport` — аудит, а не второй источник значений Brief. Он не переопределяет поля; он указывает, что нужно пересмотреть.

### 11.2. Замыкание зависимостей

Агент строит ориентированный граф:

```text
input/evidence/source → claim → field/constraint/criterion → option → decision → report
unknown/question → option/decision
test/measurement → claim → option/decision
```

Изменение затрагивает:

1. прямые объекты, ссылающиеся на trigger;
2. Claims, `derived_from` которых содержит затронутые Claims;
3. Options, `claim_ids`/`evidence_ids` которых затронуты;
4. Decision Questions/Decision, ссылающиеся на затронутые объекты;
5. разделы отчёта, где они использованы.

Незатронутые ветви не пересчитываются.

### 11.3. Правила по событиям

| Событие | Обязательное действие |
|---|---|
| Новый/изменённый вход владельца | Обновить поля/Constraints, проверить противоречия, impact. |
| Новый Evidence/Source | Проверить Claim, stale, применимость. |
| Изменение цены/срока/спецификации поставщика | Обновить оффер, TCO, доступность; stale старых цен; пересравнить. |
| Результат теста | Обновить Claim/Unknown; снять или подтвердить блокировку; impact. |
| Изменение цели/ограничения | Reopen options/Decision Questions; не продолжать старый выбор автоматически. |
| Изменение параметра | Пересчитать только зависимые расчёты. |
| Новое противоречие | Создать Unknown; остановить только затронутое; показать owner-visible. |
| Отказ владельца | Остановить запрещённое действие; сохранить отказ; impact. |

### 11.4. Stale и invalidated

- `stale` — значение/Evidence могли измениться; нужно перепроверить, но история полезна.
- `invalidated` — объект больше не является основанием (отозван, опровергнут, заменён); он остаётся в архиве с `superseded_by`.
- `stale` не удаляется и не перезаписывается.
- `decision_ready` не допускает решающий stale Claim без revalidation.

### 11.5. Транзакция изменения Brief

```text
1. Зафиксировать trigger и impact.
2. Скопировать текущий brief.json в brief/revisions/BRIEF-NNNN.json (immutable).
3. Записать новый IN-… (если trigger — владелец) с raw/hash.
4. Обновить затронутые поля/Claims/Unknowns; старые пометить stale/superseded.
5. Пересчитать затронутые Options/TCO/Decision Questions.
6. Записать IMP-… и ссылки.
7. Поднять brief_version, обновить supersedes/version_history.
8. Обновить manifest.progress.next_action; waiting_for_user — только если нужно.
9. Обновить report.md/decision.json, не скрывая residual risks.
```

Транзакция идемпотентна по `trigger.id`: повторный тот же вход не создаёт новую версию и новый impact.

### 11.6. Границы перезапуска

Не перезапускать всё исследование, если:

- изменился один параметр — пересчитать зависимые расчёты;
- изменился поставщик — пересмотреть оффер/TCO/доступность, но не проблему;
- изменился бюджет — пересмотреть варианты/ограничения, но сохранить Evidence и историю;
- появился новый факт — обновить затронутые Claims;
- изменилась цель — переоткрыть Options/Decision Questions, а не удалять прошлое.

Полный перезапуск допустим только при смене объекта/цели, делающей прежние Evidence неприменимыми; причина фиксируется.

### 11.7. Пример budget change

Владелец: бюджет 200 000 → 50 000 грн.

```text
trigger: IN-012
changed: CON-budget, TCO assumptions
stale: O-001/O-003 purchase prices, delivery estimates
invalidated: O-001 (above budget)
needs_recalculate: TCO O-002/O-004
needs_review: DQ-cost, decision
action: recompare
```

Проблема, требования, safety и уже собранные Evidence не удаляются. Отчёт показывает, что изменилось и какие выводы сохранились.

---

## 12. Пауза и возобновление

### 12.1. Состояние паузы

`manifest.progress` — единственный источник:

```json
{
  "stage": "S3",
  "completed_steps": ["S0", "S1", "S2"],
  "remaining_steps": ["S3", "S4", "S5", "S6"],
  "next_action": {"type": "research", "description": "..."},
  "waiting_for_user": {
    "question_id": "Q-007",
    "batch_id": "B-R2-001",
    "needed_since": "2026-03-04T10:15:00Z",
    "resume_action": "recompare O-002/O-003"
  },
  "last_impact_id": "IMP-004",
  "updated_at": "2026-03-04T10:15:00Z"
}
```

`waiting_for_user` не дублирует текст вопроса; он ссылается на `coverage.owner_questions[]`.

### 12.2. Когда пауза

1. Нет полезного следующего действия, кроме owner-only ответа.
2. Владелец явно попросил паузу/не задавать вопросы.
3. Safety/legal/irreversible restriction требует остановки.
4. Нет доступа к внешнему источнику, без которого нельзя продолжить (фиксируется как blocked, не waiting).

Если есть полезное действие, пауза не создаётся; вопрос остаётся `queued`/`deferred`.

### 12.3. Возобновление

Порядок:

1. Проверить `manifest.json`, `brief.json`, `decision.json`, `report.md` и обязательные файлы.
2. Проверить `brief_version`, `version_history`, SHA снимков.
3. Прочитать `owner_inputs[]` по порядку; применить неприменённые ответы идемпотентно.
4. Восстановить `coverage.owner_questions[]`; проверить, что `waiting` не более одного и, если он есть, совпадает с `waiting_for_user`; если паузы нет — оба отсутствуют.
5. Восстановить `unknowns.jsonl`, `sources/evidence/claims`, options/decision.
6. Проверить stale/freshness; перепроверить только затронутое.
7. Пересчитать затронутые TCO/расчёты/сравнение.
8. Обновить `next_action`; снять `waiting_for_user`, если ответ получен.
9. Продолжить с `next_action`, не повторяя уже сделанное.

### 12.4. Долгая пауза

- `needed_since` не является таймаутом; владелец не обязан отвечать.
- Внешние цены/сроки/спецификации проверяются по `freshness_policy`; устаревшие помечаются stale.
- Уже данный ответ не переспрашивается; новый вопрос требует нового основания.
- Если вопрос устарел, он получает `not_needed`/`withdrawn`, а не удаляется.
- После долгой паузы сначала показывается краткий diff: что изменилось, что stale, что нужно от владельца.

### 12.5. Идемпотентность

- Повторное применение того же `IN-…` не создаёт новую версию.
- Повторный `IMP-…` не дублируется.
- `question.fingerprint` и `basis_event_ids` защищают от повторного вопроса.
- Если ответ пришёл дважды с разными значениями, создаётся противоречие, а не «последний победил».

### 12.6. Повреждение/неполнота

При отсутствии или повреждении файла агент не «ремонтирует» молча:

1. фиксирует `blocked` с причиной;
2. сохраняет доступные данные;
3. не выдумывает отсутствующие ID/ответы;
4. запрашивает восстановление/подтверждение только если это не разрушает архив.

---

## 13. Интеграция S0–S6 и EH-0…EH-6

### 13.1. Карта этапов

| Этап | Протокол | Канонический выход | Гейт | Что может остаться открытым |
|---|---|---|---|---|
| S0 | Приём raw, первичная нормализация, `understanding_check`, `research_ready` | `brief.json` (включая `understanding_check`), `owner_inputs[]`, `manifest` | EH-0 | Бюджет, часть параметров, TCO. |
| S1 | Потребность/граница/риск, первые Decision Questions, R1 параллельно работе | `need_statement`, поля, `DQ-…`, `Q-…` | EH-1 | Детали, не влияющие на старт. |
| S2 | Ландшафт/варианты, R2 только при развилке | `options.json`, `owner_questions[]`, противоречия | EH-2 | Не все характеристики вариантов. |
| S3 | Сравнение/TCO, `compare_ready` | comparison, `DQ-…`, assumptions | EH-3 | Часть данных, если есть план. |
| S4 | Инженерная реализуемость, shortlist, R3 событийно | test plans, `unknowns`, `Q-…` | EH-4 | Испытания, поставщик. |
| S5 | Проверка, H/A, компетентное подтверждение | `claims`, `decision` evidence, reviews | EH-5 | Только некритичные поля. |
| S6 | Решение/действие, `decision_ready` | `decision.json`, `action_gate`, отчёт | EH-6 | Residual risks, условия. |

### 13.2. Правила интеграции

1. `waiting_for_user` может возникнуть на любом этапе; это не отдельный этап.
2. Вопросы R1 относятся к S0/S1 и не являются обязательным интервью перед стартом; R2 — к S2/S3, R3 — к S4/S5/S6 при событии.
3. S2 не обязан порождать R2; отсутствие развилки — норма.
4. S3 compare_ready не требует decision_ready.
5. S4/S5 не требуют нового полного интервью; только event-driven R3.
6. S6 не начинает исследование заново; он использует накопленное и закрывает decision-гейт.
7. Ни один этап не требует «достаточно, выполняй» как обязательную команду.

### 13.3. Соответствие EH

| Гейт | Условие протокола |
|---|---|
| EH-0 | `research_ready`; raw/Brief/next_action; нет start-blocking. |
| EH-1 | Потребность, граница, критерии, риск; owner-only вопросы выявлены. |
| EH-2 | Ландшафт и варианты; противоречия видимы; R2 только при развилке. |
| EH-3 | `compare_ready`; сопоставимость/TCO/планки. |
| EH-4 | Реализуемость shortlist; test plans; R3 при событии. |
| EH-5 | Проверка решающих Claims; H/A; компетентные подтверждения. |
| EH-6 | `decision_ready` + `action_gate`; residual risks видимы. |

### 13.4. Без нового runtime

Протокол реализуется файлами и правилами валидатора. `manifest.progress` остаётся единственным источником текущего состояния; `pipeline` — журнал/проекция. Никакой оркестратор не требуется для MVP.

---

## 14. Инварианты валидатора

Ниже — нормативные проверки будущего валидатора. Текущий `validate_research.py` в этой задаче не изменяется; список фиксирует контракт, который он должен будет реализовать.

### 14.1. Архив и входы

| Код | Инвариант |
|---|---|
| `V-RAW-01` | Каждый `owner_inputs[].raw_path` существует, `raw_sha256` совпадает, файл не изменялся после записи. |
| `V-RAW-02` | `owner_inputs[]` append-only: старые записи не удалены и не переписаны; `supersedes` ссылается на существующий вход. |
| `V-RAW-03` | `IN-…` уникальны; `question_id` ответа ссылается на существующий `Q-…`; `answer_type` допустим. |
| `V-RAW-04` | Для изображения/аудио/документа есть `derived/`-артефакт и `extraction.method`, если значение извлечено, а не введено вручную. |
| `V-RAW-05` | Секреты/токены не найдены в raw/derived; факт редактирования зафиксирован. |

### 14.2. Brief, Claim и версии

| Код | Инвариант |
|---|---|
| `V-BRIEF-01` | `brief_version` — целое ≥1; `supersedes` равен предыдущей версии или `null`; версии не пропускаются. |
| `V-BRIEF-02` | `version_history[]` содержит каждый снимок с путём и SHA-256; файл снимка существует и хеш совпадает. |
| `V-BRIEF-03` | `brief.json` — единственный текущий Brief; нет второго файла с тем же `brief_id` и версией. |
| `V-BRIEF-04` | `fields` ключуется `field_id`; `field_id` уникален; `path` уникален. |
| `V-BRIEF-05` | Количественное поле с `value != null` имеет `unit`; `range/tolerance` имеют ту же размерность. |
| `V-BRIEF-06` | `origin/method` входит в допустимую матрицу §5.5; `origin=owner, method=assumed` запрещён. |
| `V-BRIEF-07` | `status=confirmed` имеет хотя бы один из `source_ids`/`input_ids`/`claim_ids` и `freshness != stale`. |
| `V-BRIEF-08` | `status=assumption` имеет `origin=agent` и `method=inferred|assumed`. |
| `V-BRIEF-09` | `status=risk_accepted` имеет `resolution=accept_risk`, `owner_inputs[]` с `risk_acceptance` и не относится к safety/legal. |
| `V-BRIEF-10` | `status=to_test` имеет `test_plan` или `next_action` на его создание. |
| `V-BRIEF-11` | `not_applicable` имеет причину; `open` имеет `next_action` или вопрос. |
| `V-BRIEF-12` | `brief.status=decision_ready` несовместим с открытым critical Unknown/decision-blocking Unknown/решающим stale Claim. |
| `V-BRIEF-13` | `understanding_check.status` ∈ `not_shown|shown|corrected`; `basis_input_ids`/`correction_input_ids` ссылаются на существующие `IN-…`; `corrected` требует непустой `correction_input_ids`; `shown`/`corrected` имеют `shown_at`. Показ понимания не входит в условия `research_ready`. |
| `V-CLAIM-01` | `ACCEPTED` допустим только для `FACT`/`OBSERVATION` при `origin=owner` и `method=reported|observed`; `ACCEPTED` с `method=inferred|assumed`, внешним `origin` или для `HYPOTHESIS`/`ASSUMPTION` — ошибка. |
| `V-CLAIM-02` | Принятие остаточного риска не кодируется как Claim `ACCEPTED`: используются `owner_inputs[].risk_acceptance`, Unknown `accepted_risk`, BriefField `risk_accepted`; safety/legal не закрываются `ACCEPTED`. |

### 14.3. Вопросы

| Код | Инвариант |
|---|---|
| `V-Q-01` | `question_id` уникален; `batch_id`, `supersedes`, `linked_*` ссылаются на существующие объекты. |
| `V-Q-02` | Не более одного `owner_questions[].status=waiting`; если он есть, `manifest.progress.waiting_for_user` ссылается именно на него; если нет — `waiting_for_user=null`. |
| `V-Q-03` | `waiting_for_user` не содержит текста вопроса/вариантов; текст только в `owner_questions[]`. |
| `V-Q-04` | `waiting_for_user=null`, если нет `waiting`; при `waiting` поле не `null`. |
| `V-Q-05` | Лимиты раундов: R0 ≤1, R1 ≤4, R2 ≤3, R3 ≤2 на событие. |
| `V-Q-06` | Вопрос с непустым `basis_event_ids` имеет существующие события; повтор без нового основания запрещён. |
| `V-Q-07` | `fingerprint` уникален среди активных вопросов; дубликат с тем же fingerprint и без нового basis — ошибка. |
| `V-Q-08` | `status=answered` имеет непустой `answer_input_ids`; `status=waiting` имеет `needed_since`; `status=withdrawn` имеет причину. |
| `V-Q-09` | `can_continue_meanwhile=true` несовместим с `blocking_scope=research` без другого действия; `waiting` не создаётся, если можно продолжать. |
| `V-Q-10` | `pending_questions[]` не хранится как отдельный источник; если он есть как индекс, он полностью выводится из `owner_questions[]`. |

### 14.4. Неизвестные и противоречия

| Код | Инвариант |
|---|---|
| `V-U-01` | `unknown_id` уникален; `status`, `priority`, `resolution`, `decision_right`, `risk_authority`, `impact` допустимы. |
| `V-U-02` | `blocking.scope` ∈ `option|question|decision`; `target_ids` существуют; `blocking` не означает автоматическую остановку всего. |
| `V-U-03` | `resolution=test` имеет `test_plan` или `next_action`; `resolution=ask_owner` имеет `owner_question_id`. |
| `V-U-04` | `resolution=delegate` имеет `IN-…` с `delegation`; `resolution=competent_confirmation` имеет `decision_right=competent_person`. |
| `V-U-05` | `resolution=accept_risk` имеет `owner_inputs[].risk_acceptance`, residual risk и не safety/legal; иначе ошибка. |
| `V-U-06` | `type=contradiction` имеет `contradiction.a`/`b` с существующими `ref_id`; обе стороны сохранены. |
| `V-U-07` | `resolution_status != open` имеет `resolution_method`, `resolved_by`, `why`; `normalized` допускается только для `unit_equivalence`. |
| `V-U-08` | Нет файла `contradictions.jsonl` и иного пятого реестра; противоречия только в `unknowns.jsonl`. |

### 14.5. Влияние и прогресс

| Код | Инвариант |
|---|---|
| `V-IMP-01` | Любое high-impact изменение Brief/Evidence/поставщика имеет `IMP-…`; `trigger.id` существует. |
| `V-IMP-02` | `stale_ids`/`invalidated_ids`/`affected_*` существуют; удаление запрещено, допустим `superseded_by`. |
| `V-IMP-03` | `action` соответствует изменениям: цена/срок → `recalculate/recompare`; цель → `reopen_options`; safety → `block`. |
| `V-IMP-04` | `manifest.progress.last_impact_id` ссылается на существующий отчёт. |
| `V-PROG-01` | `manifest.progress` — единственный источник stage/next_action/waiting; `pipeline` не противоречит. |
| `V-PROG-02` | `stage` ∈ S0…S6; `completed_steps`/`remaining_steps` не пересекаются; `next_action` валиден. |
| `V-PROG-03` | `waiting_for_user` не дублирует вопрос; при возобновлении очищается или заменяется. |

### 14.6. Решение и отчёт

| Код | Инвариант |
|---|---|
| `V-DEC-01` | `decision.json` ссылается на существующие Claims/Options/Unknowns; нет orphan ID. |
| `V-DEC-02` | `FINAL`/`decision_ready` несовместим с open critical Unknown, decision-blocking Unknown, решающим `CONFLICTED`/`REJECTED`. |
| `V-DEC-03` | `action_gate` ∈ допустимых значений; `action_ready` только для `allowed`/`allowed_with_conditions`. |
| `V-DEC-04` | `accept_risk` не повышает `action_gate` при safety/legal; residual risks видимы. |
| `V-DEC-05` | В `decision.json` используются только канонические имена `chosen_option_id`, `leading_option_id`, `no_action_reason`, `outcome`, `status`, `action_gate`, `blocking_unknown_ids`, `claim_ids`, `conditions`; `selected_option_id`, `unresolved_unknown_ids` и другие алиасы — ошибка. |
| `V-REP-01` | `report.md` не содержит утверждений, противоречащих `brief/claims/decision`; ссылки на ID валидны. |
| `V-REP-02` | Отчёт показывает owner-visible противоречия, stale, residual risks и что осталось открытым. |

### 14.7. Запреты

- не добавлять `questions.jsonl`, `contradictions.jsonl`, второй `brief.json` или второй `manifest.progress`;
- не удалять старые версии/ответы/противоречия;
- не заполнять поле вымышленным значением ради прохождения гейта;
- не превращать `accept_risk` в универсальное закрытие;
- не использовать Claim `ACCEPTED` для принятия риска, допущения или внешнего утверждения;
- не выдавать `BriefField.status=confirmed` или `understanding_check.status=shown` за одобрение интерпретации владельцем;
- не считать `FINAL` разрешением на действие;
- не требовать owner-подтверждения каждого этапа.

---

## 15. Примеры входов и результатов

### 15.1. Короткий сырой вход → Brief

Вход: «Нужен насос для дачи, воды мало, ночью тихо. Бюджет пока не знаю».

Сырьё: `raw/inputs/IN-001.md`, SHA-256, `kind=message`, `language=ru`.

Результат (сокращённый фрагмент; обязательные поля, не влияющие на форму, опущены):

```json
{
  "schema_version": "2.0",
  "brief_id": "BRIEF-PUMP-001",
  "brief_version": 1,
  "supersedes": null,
  "status": "draft",
  "language": "ru",
  "region": "UA",
  "story_raw": {"input_id": "IN-001"},
  "need_statement": {
    "field_id": "F-001",
    "path": "requirements.need",
    "group": "requirements",
    "label": "Потребность",
    "value": "Подача воды на даче с низким ночным шумом",
    "unit": null,
    "applicability": "required",
    "origin": "owner",
    "method": "reported",
    "confidence": "high",
    "status": "confirmed",
    "freshness": "fresh",
    "resolution": "research",
    "decision_right": "agent",
    "risk_authority": "none",
    "input_ids": ["IN-001"],
    "owner_visible": true,
    "updated_at": "2026-03-01T10:00:00Z"
  },
  "fields": {
    "F-002": {
      "field_id": "F-002",
      "path": "identity.object",
      "group": "identity",
      "label": "Объект",
      "value": "Бытовой насос для дачи",
      "unit": null,
      "applicability": "required",
      "origin": "owner",
      "method": "reported",
      "confidence": "high",
      "status": "confirmed",
      "freshness": "fresh",
      "resolution": "research",
      "decision_right": "agent",
      "risk_authority": "none",
      "input_ids": ["IN-001"],
      "owner_visible": true,
      "updated_at": "2026-03-01T10:00:00Z"
    },
    "F-003": {
      "field_id": "F-003",
      "path": "requirements.noise",
      "group": "requirements",
      "label": "Ночной шум",
      "value": null,
      "unit": "dB(A)",
      "conditions": "на расстоянии 1 м, ночной режим",
      "applicability": "required",
      "origin": "owner",
      "method": "reported",
      "confidence": "low",
      "status": "open",
      "freshness": "fresh",
      "resolution": "research",
      "decision_right": "agent",
      "risk_authority": "none",
      "input_ids": ["IN-001"],
      "owner_visible": true,
      "updated_at": "2026-03-01T10:00:00Z"
    }
  },
  "constraints": [],
  "success_criteria": [],
  "risk": {"risk_class": "R2", "basis": "L не установлена, r2_financial не калиброван; до расчёта действует пол R2", "evidence_regime": "E2"},
  "thresholds": {"p0_purchase": null, "p1_purchase": null, "r2_financial": null, "r3_financial": null, "currency": "UAH"},
  "freshness_policy": null,
  "version_history": [],
  "impact_reports": [],
  "owner_inputs": [{"input_id": "IN-001", "kind": "message", "raw_path": "raw/inputs/IN-001.md", "raw_sha256": "<sha256>", "received_at": "2026-03-01T10:00:00Z", "language": "ru", "verbatim": true}],
  "understanding_check": {"shown_at": "2026-03-01T10:03:00Z", "basis_input_ids": ["IN-001"], "field_ids": ["F-001", "F-002", "F-003"], "status": "shown", "correction_input_ids": []}
}
```

Это не полный рабочий Brief: `success_criteria` пуст, поэтому статус `draft`, а не `research_ready`. Пример показывает форму; для `research_ready` нужен критерий или Unknown с планом.

`risk_class=R1` здесь был бы недопустим: `L` не установлена, а `r2_financial` не калиброван. Бытовой характер задачи сам по себе не делает риск низким; до количественной оценки действует пол R2 (Architecture v1 §8).

### 15.2. Вопрос, waiting и ответ

```json
{
  "question_id": "Q-001",
  "class": "blocking",
  "round": "R1",
  "batch_id": "B-R1-001",
  "status": "waiting",
  "text": "Какой минимальный напор нужен в точке водоразбора?",
  "why_now": "Без напора нельзя выбрать класс насоса; расход и высота уже известны.",
  "basis_event_ids": [],
  "linked_unknown_ids": ["U-001"],
  "linked_field_ids": ["F-004"],
  "linked_decision_question_ids": ["DQ-001"],
  "linked_option_ids": [],
  "impact": "high",
  "information_value": {"uncertainty": 1.0, "impact_weight": 3, "irreversibility_weight": 1, "score": 3.0},
  "answer_type": "number",
  "options": [],
  "default": {"kind": "none", "value": null, "rationale": "Нельзя безопасно угадать напор для конкретной сети."},
  "impact_if_unanswered": "Сравнение вариантов останется условным; окончательный выбор невозможен.",
  "can_continue_meanwhile": false,
  "blocking_scope": "decision",
  "blocks_ids": ["DQ-001"],
  "asked_at": "2026-03-01T10:05:00Z",
  "needed_since": "2026-03-01T10:05:00Z",
  "answer_input_ids": [],
  "resume_action": "Пересчитать рабочую точку и сравнить O-001/O-002.",
  "fingerprint": "sha256:...",
  "supersedes": null,
  "created_at": "2026-03-01T10:05:00Z"
}
```

`manifest.progress.waiting_for_user` в этот момент:

```json
{"question_id": "Q-001", "batch_id": "B-R1-001", "needed_since": "2026-03-01T10:05:00Z", "resume_action": "Пересчитать рабочую точку"}
```

Текст вопроса здесь не повторяется. `U-001` — Unknown, поэтому `uncertainty=1.0`, а не 0.85; `score=1.0×3×1=3.0`. Значение 2.55 соответствовало бы `uncertainty=0.85`, то есть низкой уверенности, а не Unknown. В этом примере параллельного полезного действия нет, поэтому `can_continue_meanwhile=false`. Если агент может параллельно собрать рынок, `waiting_for_user` должен быть `null`, а вопрос — `queued` с `can_continue_meanwhile=true`.

### 15.3. Противоречие: номинал/пик

Владелец: «Насос должен тянуть 5 А непрерывно». Datasheet: «3 А nominal, 5 А peak, 25 °C».

Это не автоматическое противоречие: разные режимы. Сначала фиксируются две применимости:

```json
{
  "a": {"ref_type": "constraint", "ref_id": "CON-003", "statement": "5 А непрерывно", "conditions": "непрерывный режим"},
  "b": {"ref_type": "evidence", "ref_id": "E-010", "statement": "3 А nominal, 5 А peak", "conditions": "25 °C, datasheet"},
  "class": "owner_vs_external",
  "severity": "high",
  "owner_visible": true,
  "resolution_status": "open",
  "why": "Требование 5 А непрерывно не подтверждено номинальным режимом; пик не равен непрерывному."
}
```

Если бы datasheet говорил «5 А continuous при 25 °C», а измерение давало 3 А при тех же условиях, это было бы фактическое противоречие с испытанием. Если 5 А и 5000 мА — это `unit_equivalence`, не конфликт.

### 15.4. Влияние изменения бюджета

```json
{
  "impact_id": "IMP-003",
  "trigger": {"type": "input", "id": "IN-012"},
  "changed_ids": ["CON-001"],
  "stale_ids": ["E-020", "E-021"],
  "invalidated_ids": ["O-001"],
  "needs_recalculate": ["TCO-O-002", "TCO-O-004"],
  "needs_retest": [],
  "needs_review": ["DQ-COST"],
  "affected_option_ids": ["O-001", "O-002", "O-004"],
  "affected_question_ids": [],
  "affected_decision_ids": ["DEC-001"],
  "affected_report_sections": ["3.2", "5.1"],
  "action": "recompare",
  "summary": "Бюджет снижен с 200 000 до 50 000 грн; O-001 выходит за бюджет, TCO пересчитывается.",
  "created_at": "2026-03-08T12:00:00Z"
}
```

### 15.5. Решение и action gate

Фрагмент `decision.json`; обязательные поля, не влияющие на пример, опущены.

```json
{
  "decision_id": "DEC-001",
  "status": "CONDITIONAL",
  "chosen_option_id": "O-002",
  "action_gate": "allowed_with_conditions",
  "conditions": [
    {"condition_id": "COND-001", "statement": "Проверить наличие у поставщика", "claim_id": "C-010", "unknown_id": null, "trigger": "до оплаты", "effect": "оплата не выполняется без подтверждения", "source_hypothesis_id": null, "assumption_id": null},
    {"condition_id": "COND-002", "statement": "Подтвердить гарантию 12 мес.", "claim_id": "C-011", "unknown_id": null, "trigger": "до оплаты", "effect": "без подтверждения гарантии выбор не финализируется", "source_hypothesis_id": null, "assumption_id": null}
  ],
  "residual_risks": [{"risk": "Шум выше заявленного на 2 дБ(A)", "accepted_by": "owner", "input_id": "IN-020"}],
  "blocking_unknown_ids": [],
  "claim_ids": ["C-010", "C-011"]
}
```

Уровень `decision_ready` достигнут; `CONDITIONAL` здесь — статус исследования, а не официальное разрешение. `allowed_with_conditions` требует выполнения условий до действия; `FINAL` без условий соответствовал бы `allowed`, а не этому примеру. `chosen_option_id` — каноническое имя; `selected_option_id` и иные алиасы недопустимы.

---

## 16. Приёмочные сценарии

Каждый сценарий показывает вход, действия агента, состояние Brief, вопросы, продолжение исследования и ожидаемый результат. Сценарии не являются запущенными тестами; это нормативные примеры поведения.

### H01. Короткая сырая идея

**Вход:** «Нужен насос для дачи, воды мало, ночью тихо. Бюджет не знаю».

**Действия:** сохранить raw; выделить объект, потребность, границу; показать `understanding_check` (цель/результат/ограничения/Unknowns, слова владельца отдельно от интерпретации); отметить отсутствие расхода/напора/бюджета; не задавать десять вопросов; проверить, можно ли начать обзор классов насосов.

**Brief:** `status=research_ready`; `object`, `need_statement`, `system_boundary` — подтверждены владельцем; `flow/head` — `open`/Unknown с `next_action=research`; `budget` — `open`/nonblocking; `noise` — `open` с условием 1 м/ночь; `risk=R2` до расчёта `L` (порог не калиброван; бытовой характер не даёт R1).

**Вопросы:** один вопрос раунда R1 о минимальном напоре/точке водоразбора, если без него нельзя выбрать класс; вопрос о бюджете — `queued`/`advisory`, не блокирует. `waiting_for_user` только если нет параллельного исследования.

**Продолжение:** обзор типов насосов, диапазонов цен, шума; отметить допущения; не выбирать окончательно.

**Результат:** `research_ready`, `ready-with-assumptions`; один активный вопрос максимум; исследование начато без команды «достаточно»; показ понимания не ждёт ответа «всё правильно» и не блокирует старт.

### H02. Подробное первое сообщение

**Вход:** расход 1,2 м³/ч, напор 18 м, высота 4 м, длина 20 м, 220 В, ночной шум ≤45 дБ(A) на 1 м, бюджет 12 000 грн, фото участка, запрет на мокрый пол.

**Действия:** сохранить текст и фото; извлечь поля; показать `understanding_check` (поля/единицы/ограничения; слова владельца отдельно от интерпретации); проверить единицы/условия; проверить противоречия; не переспрашивать уже указанное.

**Brief:** `status=research_ready`; большинство полей `confirmed`, `origin=owner`; `noise` — `to_test`/проверка; `system_boundary` — подтверждена; `risk=R2` до расчёта `L` (бюджет известен, но `L` и `r2_financial` не установлены).

**Вопросы:** ноль вопросов раунда R1; возможен только owner-visible вопрос при реальном противоречии (например, напор несовместим с высотой/потерями), но сначала расчёт.

**Продолжение:** гидравлический расчёт, подбор классов, TCO; при необходимости — test plan.

**Результат:** исследование начинается сразу; вопросы не дублируют вход.

### H03. Готовое ТЗ

**Вход:** PDF/DOCX на 20 страниц с требованиями, интерфейсами, средой, критериями приёмки, бюджетом и сроками.

**Действия:** сохранить файл; извлечь требования; показать `understanding_check` (требования/критерии/пробелы; слова владельца отдельно от интерпретации); сопоставить разделы; найти внутренние противоречия и пробелы; не задавать вопросы по написанному.

**Brief:** `status=research_ready`; требования и критерии `confirmed`; несогласованности — `U-…` `contradiction`; `risk=R2` до расчёта `L`; отсутствующие owner-only решения — только если материальны.

**Вопросы:** 0, если ТЗ полно; 1–2 только по реальным противоречиям/недостающим D2-решениям; без повтора текста ТЗ.

**Продолжение:** проверить осуществимость, нормы, варианты; при противоречии — показать обе стороны.

**Результат:** Brief отражает ТЗ, а не пересказывает его; исследование не останавливается из-за косметических пробелов.

### H04. Нет бюджета и технических параметров

**Вход:** «Хочу сделать автоматический полив на 6 соток, но не знаю, сколько это стоит и какой насос нужен».

**Действия:** принять отсутствие как Unknown; показать `understanding_check` (цель/результат/существенные Unknowns; допущения отдельно от слов владельца); исследовать диапазоны стоимости/классы; сделать явные допущения о площади/расходе; не выдумывать точные цифры.

**Brief:** `research_ready`; `budget=open` (nonblocking); `flow/head=open` с планом расчёта; `assumptions` помечены `origin=agent`, `method=assumed`; `risk=R2` до расчёта `L` (бюджет и порог не установлены).

**Вопросы:** бюджет — `advisory`; источник воды/существующий насос — вопрос раунда R1, если это меняет класс; не более 2–3.

**Продолжение:** market scan, расчёт потребности, варианты с диапазонами; `compare_ready` позже.

**Результат:** исследование начато; нет ложной точности; бюджет не блокирует старт.

### H05. «Не знаю»

**Вход:** на вопрос о требуемом расходе владелец отвечает «Не знаю».

**Действия:** записать `answer_type=unknown`; не повторять вопрос; создать/обновить Unknown; предложить расчёт по площади/норме или измерение; если нужен только owner-факт — зафиксировать.

**Brief:** поле остаётся `open`/`to_test`, не `confirmed`; `resolution=calculate|test`; `next_action` — расчёт/измерение; `question.status=answered`.

**Вопросы:** повтор запрещён без нового основания; можно задать другой вопрос (например, площадь/тип полива), если он не дублирует.

**Продолжение:** расчёт диапазона, допущения, проверка; исследование продолжается.

**Результат:** «не знаю» — валидный ответ; нет выдуманного значения; нет допроса.

### H06. «Выбери сам»

**Вход:** «Выбери сам, какой насос купить, в пределах 15 000 грн, но чтобы не шумел».

**Действия:** записать delegation: бюджет, критерии, обратимость; проверить, что выбор не safety/legal/необратимый; выбрать с rationale; не выдавать это за assumption.

**Brief:** `budget=confirmed`, `noise=confirmed`; выбранное поле/опция `status=delegated`; `decision_right=agent`; `delegation` сохранён; `risk_authority=agent` только для обратимого.

**Вопросы:** 0, если границы достаточны; уточнение только при выходе за бюджет/критерий.

**Продолжение:** сравнение, выбор, проверка наличия; отчёт объясняет выбор.

**Результат:** делегирование выполнено; нет повторного «что выбрать?»; safety/необратимость не делегированы.

### H07. Автономное исследование без команды

**Вход:** подробное описание задачи и фраза «разберись, сравни, но пока не покупай».

**Действия:** сформировать Brief; проверить research_ready; начать исследование; не ждать «достаточно, выполняй»; зафиксировать `action_mode=analysis`/запрет покупки.

**Brief:** `research_ready`; `action_gate=requires_owner_decision` для покупки; `next_action=research`; `waiting_for_user=null`.

**Вопросы:** только если реальный owner-only пробел; иначе 0.

**Продолжение:** S1–S5, отчёт; покупка не выполняется.

**Результат:** автономная работа начата; запрет на действие соблюдён; команда не требуется.

### H08. Блокирующее и неблокирующее неизвестные

**Вход:** известны расход/напор, неизвестен бюджет и допустимый шум; шум влияет на выбор модели, бюджет — на TCO.

**Действия:** создать два Unknown; один `blocking.scope=option` (шум), другой `context/option` (бюджет); проверить, можно ли продолжать.

**Brief:** `research_ready`; `noise` — `open`, `blocking.scope=option`, `target_ids=[O-002]`; `budget` — `open`, `blocking.scope=option`, но `can_continue_meanwhile=true`; `next_action=research`.

**Вопросы:** один вопрос о шуме — `waiting` только если без него нельзя сравнить; бюджет — `queued`; `waiting_for_user` не создаётся, если есть market research.

**Продолжение:** собрать варианты, TCO; заблокированный вариант не выбирать; остальные сравнивать.

**Результат:** блокировка одного варианта не остановила всё исследование.

### H09. Вторая развилка после S2

**Вход:** после обзора рынка выяснилось, что есть готовый комплект с подпиской и локальный набор без подписки; разница в TCO и обслуживании.

**Действия:** зафиксировать реальную развилку; провести R2 ≤3 вопроса о приоритете (сервис/автономность/срок); не проводить R2, если развилки нет.

**Brief:** `status=compare_ready` или близко; Options с сопоставимыми осями; Unknown по TCO/сервису; `decision_right=owner` для выбора направления.

**Вопросы:** 2–3 R2, каждый с последствиями; один `waiting`, остальные `presented/queued`; исследование TCO продолжается.

**Продолжение:** после ответа — пересчёт/пересравнение; без ответа — `ready-with-assumptions` с явными рисками.

**Результат:** второй раунд только по делу, не автоматический.

### H10. Дополнительные вопросы на S4/S5

**Вход:** испытание показало вибрацию выше ожидаемой; поставщик изменил срок; возник вопрос по безопасности крепления.

**Действия:** зафиксировать событие-основание; создать R3-вопросы ≤2 только по новому факту; не устраивать третье плановое интервью; проверить, можно ли закрыть исследованием/тестом.

**Brief:** затронутые Claims `PARTIALLY_VERIFIED`/`CONFLICTED`; Unknown `high`; `blocking.scope=option/decision`; `next_action` — тест/расчёт; `brief.status` остаётся `research_ready`/`compare_ready`; блокируется только затронутое решение, а не весь Brief.

**Вопросы:** 1–2 R3 с `basis_event_ids`; если ответ не нужен для продолжения — `queued`; `waiting_for_user` только при отсутствии полезного действия.

**Продолжение:** тест/расчёт, сравнение; окончательное решение может быть `PENDING`, но не всё исследование.

**Результат:** событийный вопрос, а не третий раунд; блокируется только затронутое.

### H11. Владелец против datasheet

**Вход:** владелец: «Нужно 5 А непрерывно». Datasheet: «3 А nominal, 5 А peak, 25 °C».

**Действия:** не объявлять противоречие автоматически; сравнить условия: continuous/peak, температура, обвязка, модель; проверить, что именно требует владелец; при необходимости — тест/тепловой расчёт.

**Brief:** `requirement=5 А continuous` — `confirmed` как требование; `datasheet` — `PARTIALLY_VERIFIED` для continuous; `U-…` `owner_vs_external` только если условия совпадают; `owner_visible=true`.

**Вопросы:** если требование 5 А непрерывно физически несовместимо с выбранным компонентом — owner-visible выбор: другой компонент/снижение тока/теплоотвод; не «какое значение правильное?».

**Продолжение:** thermal/test plan; оба утверждения сохранены; datasheet не «побеждает» автоматически.

**Результат:** корректная модель условий; нет ложного конфликта; safety/деградация видны.

### H12. Эквивалентные значения в разных единицах

**Вход:** владелец: «зазор 10 мм»; чертёж: «1 см».

**Действия:** точный пересчёт; сохранить оба входа; записать нормализованное значение; не создавать owner-вопрос.

**Brief:** поле `confirmed`, `unit=mm`, `value=10`, `source_ids/input_ids` на оба; `range/tolerance` при наличии; `U-…` `unit_equivalence`, `resolution_status=normalized`.

**Вопросы:** 0.

**Продолжение:** расчёт/проверка допуска; отчёт показывает исходные единицы.

**Результат:** эквивалентность не является противоречием; оба источника сохранены.

### H13. Изменение требования после начала

**Вход:** после S3 владелец снижает бюджет с 200 000 до 50 000 грн.

**Действия:** новый `IN-…`; impact; пометить старые цены stale; исключить вариант выше бюджета; пересчитать TCO; не перезапускать S0–S2.

**Brief:** `CON-budget` обновлён; `brief_version++`; `IMP-…`; Options `invalidated/stale`; `next_action=recompare`; `decision` — `PENDING`.

**Вопросы:** только если новый бюджет делает цель недостижимой или требует смены приоритета; иначе 0.

**Продолжение:** пересчёт/пересравнение; сохранить историю и Evidence.

**Результат:** изменение затронуло зависимое, а не весь проект.

### H14. Продолжение при ожидании необязательного ответа

**Вход:** владелец не ответил на вопрос о желаемом уровне автоматизации, но можно продолжать сравнение по надёжности/цене.

**Действия:** вопрос `queued`/`advisory`, `can_continue_meanwhile=true`; `waiting_for_user=null`; продолжить research; не блокировать решение, если автоматизация не решающая.

**Brief:** `research_ready/compare_ready`; Unknown остаётся `open`; `blocking.scope=none` или `option`; assumptions видимы.

**Вопросы:** один `queued`, без активной паузы; повтор только при новом основании.

**Продолжение:** S3–S5; если ответ придёт — impact и пересравнение.

**Результат:** необязательный вопрос не остановил работу.

### H15. Владелец просит пока не задавать вопросы

**Вход:** «Пока ничего не спрашивай, собери что можешь».

**Действия:** записать directive `no_questions_until`; продолжить исследование; не выдумывать owner-only ответ; если критичный вопрос нужен, зафиксировать `blocked/deferred` и не выполнять необратимое.

**Brief:** `research_ready`; `waiting_for_user=null`; `next_action=research`; вопросы `deferred`; `action_gate=requires_owner_decision` при необходимости.

**Вопросы:** 0 до триггера; после триггера — только critical/owner-only, без повтора.

**Продолжение:** market/engineering research; отчёт показывает, что осталось неподтверждённым.

**Результат:** директива соблюдена; нет ложного согласия/выдуманного ответа.

### H16. Возобновление после долгой паузы

**Вход:** проект закрыт на месяц; владелец возвращается и спрашивает «что дальше?».

**Действия:** восстановить manifest/brief/questions/unknowns/options/decision; проверить SHA/версии; применить неприменённые ответы; проверить freshness цен/сроков; не переспрашивать уже данное.

**Brief:** `brief_version` актуальна; stale внешние Evidence; `waiting_for_user` ссылается на один вопрос; `next_action` восстановлен.

**Вопросы:** только новый/устаревший вопрос с новым основанием; старый — `not_needed`/`withdrawn`.

**Продолжение:** краткий diff, затем research с `next_action`.

**Результат:** состояние восстановлено без дублей и потери истории.

### H17. Мультимодальный вход

**Вход:** фото шильдика, эскиз, голосовое сообщение, datasheet.

**Действия:** сохранить каждый файл; OCR/ASR/vision в `derived/`; указать method/confidence; сопоставить; при низкой уверенности — подтвердить только критичное; не считать распознанное фактом.

**Brief:** поля из фото — `origin=owner/external`, `method=observed/reported`, `confidence`; `extraction` и `artifact_path`; противоречия — `U-…`; `next_action` — проверка/расчёт.

**Вопросы:** один на неоднозначность, влияющую на выбор; не спрашивать то, что читается однозначно.

**Продолжение:** проверить модель/версию, собрать Evidence, сравнить.

**Результат:** модальности сохранены и связаны; распознавание не выдано за факт.

### H18. Изменение у поставщика

**Вход:** поставщик изменил цену, срок поставки и допустимую температуру компонента.

**Действия:** создать новый Source/Evidence/offer; старые пометить stale; проверить применимость; пересчитать TCO/сроки; пересмотреть Options/Decision.

**Brief:** `E-…` старый stale; новый offer; `IMP-…`; `needs_recalculate/recompare`; `decision` — `PENDING`; `action_gate` не `allowed`, пока не проверено.

**Вопросы:** только если изменение делает вариант неприемлемым и нужен выбор владельца; иначе агент пересчитывает и сообщает.

**Продолжение:** recompare, проверка спецификации, возможно retest.

**Результат:** старое сохранено, новое учтено, решение не осталось на устаревших данных.

### 16.19. Исправленные смысловые ошибки prior-art

| Ошибка | Исправление в этом Spec |
|---|---|
| Datasheet «12 В, 3 А» против владельца «5 А» автоматически считался противоречием. | Сначала сопоставляются режимы: nominal/peak/continuous, температура, обвязка, модель. Противоречие создаётся только при одинаковых условиях. |
| «10 мм» и «1 см» считались противоречием. | Это `unit_equivalence`; точный пересчёт, оба источника сохраняются. |
| После двух раундов вопросов исследование автоматически объявлялось `BLOCKED`. | Блокируется только конкретный вариант/решение/действие; при наличии research/test/calculate работа продолжается. |
| Отказ владельца от safety-действия мог превратиться в `accept_risk`/согласие. | Отказ сохраняется как отказ; необратимое действие останавливается; `accept_risk` запрещён для safety/legal. |
| Отсутствие бюджета/техпараметров блокировало старт. | Не блокирует, если есть диапазоны/допущения/план измерения; запрещена ложная точность. |
| «Выбери сам» трактовалось как отсутствующий ответ/assumption. | Это делегирование с границами; `decision_right=agent`; safety/необратимость не делегируются. |
| `ready-with-assumptions` смешивалось с окончательным решением. | Это отдельный исследовательский результат; `decision_ready` требует доказательств/принятия. |
| Планировался обязательный третий раунд интервью. | R3 только событийно; R2 только при реальной развилке; лимиты сохраняются. |
| Противоречия требовали отдельного реестра. | Используется `unknowns.jsonl` `type=contradiction`; пятый реестр не вводится. |
| Требовалась команда «достаточно, выполняй». | Команда не обязательна; старт следует из `research_ready` и полезного `next_action`. |

---

## 17. Трассировка к prior art и Architecture v1

### 17.1. Что взято и что адаптировано

| Источник/механизм | Что взято | Что изменено | Где в Spec |
|---|---|---|---|
| Requivo: типизированные Claims, provenance, information value, readiness, impact | Разделение origin/method/status/confidence; ценность вопроса; влияние; readiness | Привязано к файловому архиву и S0–S6; без runtime | §5–§8, §11 |
| agent-skills: blocking/advisory/spike, пакетные вопросы, `ready-with-assumptions` | Классы вопросов, пакет, предположения | Spike — исследовательское действие, не вопрос владельцу; лимиты раундов | §7, §8 |
| CoAuto: blocking/non-blocking, `can_continue_meanwhile`, один активный вопрос | Один `waiting`, продолжение при неблокирующем | Текст вопроса вынесен в `coverage.owner_questions[]`; `waiting_for_user` — ссылка | §7 |
| HACS: decision rights, decision gates | D0–D3, формат запроса, `action_gate` | Без UI/оркестратора; owner-only и D3 разделены | §9 |
| LangGraph / state machine | Идея явных состояний | Не принят как runtime; состояния файловые | §13 |
| Autopilot: S0–S6, Brief, evidence/claims | Этапы, Brief, провенанс | Raw immutable, Brief versioned; без обязательного подтверждения каждого этапа | §4, §13 |
| Research validity: FINAL vs action | Разделение исследования и действия | Сохранено; `FINAL` не равен `allowed` | §8, §9 |
| Финансовая модель/TCO и safety | TCO, L, R1–R3, E1–E3 | Не изменены; протокол только связывает с решениями | §8, §9, §13 |

### 17.2. Соответствие Architecture v1

| Архитектурный инвариант | Как сохранён |
|---|---|
| Четыре реестра | `sources/evidence/claims/unknowns`; вопросы — в `coverage`, не реестр; противоречия — в `unknowns`. |
| `Source → Evidence → Claim` | §5; BriefField ссылается, не подменяет. |
| Raw не перезаписывается | §3; новый захват — новый `IN-…`. |
| `manifest.progress` — единственный прогресс | §12; `pipeline` — журнал/проекция. |
| `FINAL` ≠ разрешение действия | §8, §9; `action_gate` отдельно. |
| R3/safety нельзя закрыть `accept_risk` | §6, §9, §10. |
| `ASSUMPTION` не от владельца | §4, §5. |
| Без нового runtime для MVP | §13. |
| Один канонический объект в одном месте | §2; `waiting_for_user` — ссылка. |

### 17.3. Что не переисследовалось

Документ использует prior-art как основание и не повторяет обзор рынка/литературы. Новые структуры не вводятся, кроме:

- `coverage.owner_questions[]` как канонического журнала вопросов внутри существующего `coverage.json`;
- `brief.owner_inputs[]` как append-only журнала входов;
- `brief.impact_reports[]` как аудита влияния;
- `unknowns[].type=contradiction` вместо отдельного реестра.

Это структуры внутри существующих файлов, а не новые реестры и не runtime.

---

## 18. Готовность к реализации

### 18.1. Что должно быть реализовано позже

1. Схемы/валидатор Brief v2.0 и `owner_questions[]`.
2. Проверки §14 с кодами ошибок.
3. Идемпотентное применение `owner_inputs[]` и impact.
4. Снимки `brief/revisions/` и проверка SHA.
5. Единый вывод `pending_questions` из `owner_questions[]`.
6. Связь `waiting_for_user` с вопросом без дублирования текста.
7. Тесты сценариев H01–H18 на фикстурах, без реальных закупок.
8. Миграция legacy Brief без потери `story_raw`/`target`/`objective`.

### 18.2. Definition of Done для этого Spec

Spec считается готовым к утверждению, если:

- все обязательные структуры и статусы определены;
- три уровня достаточности не смешаны;
- один активный блокирующий вопрос и продолжение при неблокирующем описаны;
- противоречия не теряются и не разрешаются молча;
- impact не перезапускает всё;
- права решений и принятие риска разделены;
- 18 сценариев покрывают требуемые случаи;
- нет нового runtime/пятого реестра;
- Architecture v1 rev5 ссылается на Spec и не противоречит ему.

### 18.3. Что не входит

- код валидатора/рантайма;
- изменение Autopilot/Skill;
- реальные закупки/испытания;
- юридическая сертификация;
- автоматическое разрешение действий.

---

## 19. Открытые вопросы владельца

Новых обязательных вопросов этот Spec не создаёт. Сохраняются уже зафиксированные в Architecture v1 редакции 4 решения владельца:

1. числовые пороги P0/P1/R2/R3 и валюта/регион по умолчанию;
2. дефолтные сроки свежести для классов источников;
3. домены, где внутреннего компетентного подтверждения достаточно для R3, а где нужен внешний регулятор/лаборатория.

Эти пункты не блокируют утверждение протокола: они влияют на конфигурацию порогов и на конкретные решения, а не на структуру взаимодействия. Spec задаёт правила, при которых такие значения должны быть явно заданы, а не выдуманы агентом.

---

## 20. Краткая формула протокола

```text
Сырьё сохранить → Brief нормализовать → провенанс разделить →
неизвестные классифицировать → доступное исследовать →
owner-only спросить (один активный blocking) →
ответ/отказ/делегирование применить с impact →
три уровня достаточности проверить →
решение и action_gate разделить →
историю сохранить, продолжить с next_action.
```

Протокол не заставляет владельца заполнять анкету и не заставляет агента ждать команду. Он делает взаимодействие управляемым: каждый вопрос имеет основание, каждый ответ — влияние, каждое ограничение — источник, а каждое окончательное действие — отдельный гейт.
