# Engineering-Hanter-Framework — живая дорожная карта и точка передачи

**Версия:** 1.0  
**Статус:** действующий оперативный источник состояния разработки и обязательная точка входа каждого нового кодера/агента.  
**Обновлено:** 30 ноября 2026 года  
**Рабочая ветка:** feature/p2-first-vertical-slice  
**HEAD на входе этой редакции:** `355dc8767199b6d015e3a478f91f6c881a7a94d5`. **Фактический HEAD перед этой docs-правкой:** `a4e498fccb3077491dc0cc38b42e254d43cbf323`; `origin/feature/p2-first-vertical-slice` на 2026-11-30T10:00Z указывал на тот же SHA. Эта docs-правка меняет только HEAD-строку и хеш offline bundle; итоговый HEAD после неё — в Git и финальном отчёте.  
**Состояние worktree на входе:** чистый; далее изменён этой задачей. Перед любой работой всё равно получить актуальные branch/HEAD из Git: SHA этой строки — проверенная входная точка, а не гарантированно текущий HEAD после handoff-коммитов.

**Опорные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) — целевой инструмент; [RESEARCH-BASE.md](RESEARCH-BASE.md) — источники и исследования; [BRIEF-AND-INTERVIEW-SPEC.md](BRIEF-AND-INTERVIEW-SPEC.md) — детальный контракт взаимодействия.

---

## 1. Правила ведения дорожной карты

Это живой журнал состояния, а не календарный прогноз и не список пожеланий. Любой агент, который завершает работу, обязан обновить эту дорожную карту до передачи управления.

Статусы:

- **DONE** — критерий подтверждён конкретным результатом и доступной ссылкой/путём.
- **PARTIAL** — часть результата существует, но доказательства или критерии приёмки не закрыты.
- **IN PROGRESS** — работа реально выполняется сейчас.
- **PENDING** — ещё не начата.
- **BLOCKED** — требуется решение владельца, внешний доступ или условие, которое нельзя обойти.

Запрещено переводить пункт в DONE по одному лишь отчёту кодера, наличию теста, тексту Skill или успешной структурной валидации. Записывать, чем именно подтверждён статус.

Каждая запись о работе разделяет:
1. код/документы, которые реально изменены;
2. тесты, которые реально запускались, с командами и кодами возврата;
3. синтетические проверки;
4. проверку существующего реального архива;
5. живой прогон на реальной задаче;
6. независимую проверку в свежем контексте.

Не объединять эти типы доказательств в один общий PASS.

## 2. Текущая точка проекта

### 2.1. Что уже существует

| Область | Фактическое состояние | Статус |
|---|---|---|
| Общая архитектура | Целевая архитектура v1 собрана в ARCHITECTURE.md. Она описывает универсальный Framework, географию как параметр задачи, независимость от модели, доказательную и decision-модель, а также непрерывный практический цикл развития | DONE как документ; реализация TARGET |
| Implementation Spec | BRIEF-AND-INTERVIEW-SPEC.md, редакция 5: подробный протокол Brief, owner inputs, вопросы, impact, достаточность, пауза/возобновление | PARTIAL относительно реализации |
| Исследовательская база | RESEARCH-BASE.md — единый каталог источников и внутренних исследований; подробные исходные материалы сохранены в отдельных отчётах и пилотных архивах | DONE как начальный индекс; пополняется постоянно |
| Engineer Hunter Skill | На рабочей ветке SKILL.md версии 1.5.0; канонический action/TCO-контракт синхронизирован с валидатором | FACT по файлу; качество поведения требует живых прогонов |
| Валидатор P2 | protocol_v2.py, версия 2.1.0, область поддержки P2_READY_DEVICE_PILOT; усилены exactly-one purchase, bidirectional unknown-cost integrity, active `no_action`, timestamp ordering и запрет invented chronology | Узкий реализованный срез, не универсальная схема |
| Поддерживаемый профиль | Готовое физическое потребительское изделие, P2, R2/E2; без обязательных R3-компетенций, safety/legal и без P0/P1 | Ограничение текущей реализации |
| Тестовый набор | 82 теста: 29 legacy + 40 v2-контрактных + 6 проверок реальных архивов + 7 live-archive; фактический прогон 2026-11-30, exit 0 | DONE для синтетического среза; live fresh-context review выполнен, но качество P2 полностью не подтверждено |
| Первый пилот | pilots/EH-PILOT-001: исторический архив сохранён; pilots/EH-PILOT-001-M2 — миграционная копия с canonical decision/action/TCO; structural PASS, итог PARTIAL, Decision PRELIMINARY | PARTIAL (research) |
| Второй clean-session архив | pilots/EH-CLEAN-E2E: исторический архив сохранён; pilots/EH-CLEAN-E2E-M2 — миграционная копия: 19 Sources, 19 Evidence, 21 Claims, 7 Unknowns, 3 Options; structural PASS, итог PARTIAL, Decision PRELIMINARY, action_gate requires_owner_decision | PARTIAL (research) |
| Независимая свежая проверка второго архива | В архиве зафиксировано, что fresh-context reviewer был недоступен; полный непрерывный транскрипт диалога не сохранён, есть terminal summary и отдельный entry transcript первого пилота | NOT DONE |

### 2.2. Что именно доказывает второй пилот

В EH-CLEAN-E2E сохранены реальные артефакты одного делегированного чистого прогона. В logs/delegated-run-summary.md зафиксирована модель deepseek-v4.1-flash / провайдер deepai-deepseek. Это метаданные только этого прогона, а не общий протокол оценки моделей.

Validation report показывает структурную целостность, но решение осталось предварительным. В архиве не было свежего независимого reviewer-pass; все decision-relevant claims были PARTIALLY_VERIFIED. Это не доказывает окончательную правильность рекомендации или верхнюю границу возможностей Framework.

Не заявлять, что покупка, заказ или оплата выполнялись. Архив содержит рекомендацию и условия, но действие остаётся за владельцем.

## 3. Известные дефекты и несогласованности, которые надо закрыть

Эти пункты обнаружены при проверке пилотных архивов и текущего контракта. Они не являются доказательством полного отказа P2, но влияют на достоверность результата.

1. **Два взаимоисключающих указателя решения.** В пилотных архивах одновременно заполнены chosen_option_id и leading_option_id одной и той же опцией. Для предварительного решения ведущая опция не должна выдаваться за окончательно выбранную; валидатор сейчас пропускает эту семантическую комбинацию.
2. **Ложная тишина do_nothing.** В сравнении do_nothing/manual cleaning использовалось значение 0 dB и формулировка о гарантированной тишине. Отсутствие робота не доказывает тишину ручной уборки; это свойство нельзя выводить без измерения.
3. **TCO не пересобирается из компонентов.** Валидатор проверяет отдельные числовые поля, но не гарантирует, что итог 1y/3y действительно равен сумме применимых компонентов.
4. **Несогласованная структура action.** В двух архивах использованы разные имена/состав полей для стоимости и цели действия. Требуется один канонический контракт.
5. **Неполный стандарт доказательства живого прогона.** Terminal summary и отдельный entry transcript не дают полной трассы диалога; отсутствие fresh-context review должно оставаться явным ограничением.

## 4. Текущий приоритет и следующая точка входа

### DONE — смысловая целостность P2-архивов и валидатора

**Закрыто 2026-11-30 на ветке `feature/p2-first-vertical-slice`.** Это не объявление полной поддержки P2: live-поведение и независимый fresh-context review остаются отдельными, ещё не закрытыми доказательствами.

| Дефект | Что изменено | Проверка |
|---|---|---|
| chosen/leading | Валидатор 2.1.0: `FINAL`/`CONDITIONAL` — только chosen; `PENDING`/`PRELIMINARY` — только leading, `outcome=undecided`, соответствующий `no_action_reason`; оба поля одновременно запрещены; добавлены отрицательные тесты. | `test_chosen_and_leading_cannot_be_the_same_option`, `test_preliminary_decision_cannot_claim_a_chosen_option`, `test_final_decision_records_only_the_chosen_option`, `test_final_requires_a_chosen_option` — OK |
| 0 dB / отсутствие данных | `do_nothing` не может иметь known performance attribute, числовой 0 dB, «guaranteed silence» или числовой TCO без измерения. В миграционных копиях — `attributes.status=unknown`, `tco_1y/3y=null`, `tco_completeness=unknown`, отдельный Unknown. | `test_do_nothing_cannot_claim_known_zero_noise`, `test_do_nothing_numeric_zero_total_is_rejected`; оригинал clean отклоняется по `guaranteed silence` — OK |
| TCO | Компоненты `{name, kind, period, basis, amount|unknown_id}`; `tco_completeness`; детерминированный пересчёт 1y/3y, `price_uah`, `upfront_action_cost`; запрет ручной подмены и `Unknown=0`. | `test_tco_total_must_match_components`, `test_tco_component_change_requires_recalculated_total`, `test_unknown_cost_component_must_be_declared` — OK |
| Action | Один контракт: `{type, option_id, currency, upfront_action_cost, description}`; `target`/`upfront_cost` — отклоняемые алиасы; действие сверяется с выбранным/ведущим вариантом и его cost model. Обновлены Skill, шаблоны, schema reference, architecture. | `test_action_uses_canonical_option_and_cost_fields`, `test_action_option_must_match_the_leading_option`, `test_noncanonical_decision_alias_is_rejected` — OK |
| Историческая миграция | Оригиналы не изменялись. Созданы `EH-PILOT-001-M2` и `EH-CLEAN-E2E-M2` с новыми ID, `MIGRATION.md`, `manifest.migration`, source/migrated SHA-256; рекомендации и первичные captures сохранены. | `test_pilot_migration`: оба оригинала ожидаемо не проходят новый контракт, обе копии — structural PASS/PARTIAL; source and migrated ZIP hashes pinned — OK |
| Exactly-one purchase | Каждый активный вариант обязан иметь ровно один `kind=purchase` с `period=once`; отсутствие, дубль или другой период блокируются. | `test_purchase_component_is_required`, `test_exactly_one_purchase_component_is_required`, `test_purchase_component_period_must_be_once` — OK |
| Unknown-cost integrity | `unknown_cost_ids` и `tco_components[].unknown_id` двусторонни; каждый ID существует в `unknowns.jsonl`; unknown-компонент не имеет суммы и не попадает в known-итог; `do_nothing` требует реальный unknown-компонент. | `test_declared_unknown_must_have_a_component`, `test_component_unknown_must_exist_in_unknown_registry`, `test_unknown_component_is_not_folded_into_known_totals`, `test_do_nothing_requires_an_explicit_unknown_component` — OK |
| Active no_action | `no_action.option_id` должен ссылаться на существующий активный вариант класса `do_nothing`; неактивный отклоняется. | `test_no_action_option_must_be_active` — OK |
| Timestamp integrity | `updated_at` не раньше `created_at`; `progress.updated_at` внутри окна; `captured_at` не противоречит reconnaissance; стадии pipeline валидны, упорядочены и не пересекаются; `time_precision=unknown` требует null-времена. | `test_manifest_updated_at_cannot_precede_created_at`, `test_source_capture_must_fit_reconnaissance`, `test_pipeline_stage_times_must_be_ordered`, `test_pipeline_can_mark_unknown_time_without_inventing_it` — OK |

**Точные проверки (2026-11-30, Python 3.12.8, Windows, repo root):**

```powershell
python -m unittest discover -s skills/engineer-hunter/tests -v
# exit 0; Ran 82 tests; OK

python skills/engineer-hunter/scripts/validate_research.py --output skills/engineer-hunter/tests/.work/EH-PILOT-001-M2-final-validation.json pilots/EH-PILOT-001-M2
# exit 1; final_gate=PARTIAL; structural_status=PASS; decision_status=PRELIMINARY; errors=[]

python skills/engineer-hunter/scripts/validate_research.py --output skills/engineer-hunter/tests/.work/EH-CLEAN-E2E-M2-final-validation.json pilots/EH-CLEAN-E2E-M2
# exit 1; final_gate=PARTIAL; structural_status=PASS; decision_status=PRELIMINARY; errors=[]

python skills/engineer-hunter/scripts/validate_research.py --output skills/engineer-hunter/tests/.work/EH-LIVE-001-final-validation.json pilots/EH-LIVE-001
# exit 1; final_gate=PARTIAL; structural_status=PASS; errors=[]; Decision PRELIMINARY

python skills/engineer-hunter/scripts/validate_research.py --output skills/engineer-hunter/tests/.work/EH-PILOT-001-final-validation.json pilots/EH-PILOT-001
# exit 1; BLOCKED/FAIL; expected: noncanonical TCO/action/decision fields

python skills/engineer-hunter/scripts/validate_research.py --output skills/engineer-hunter/tests/.work/EH-CLEAN-E2E-final-validation.json pilots/EH-CLEAN-E2E
# exit 1; BLOCKED/FAIL; expected: target/upfront_cost aliases and guaranteed silence

python scripts/check_markdown_links.py
# exit 0; checked 47 Markdown files

python scripts/build_offline_bundle.py
# exit 0; dist/engineer-hunter-offline-v1.5.0.zip; 33 payload files
```

**Hashes.** Originals (unchanged, checked by test):
`EH-PILOT-001.zip` = `67df35a667db6db1cb0c0885251c3bb82ef3eb90e95802481258e075dba73bb9`;
`EH-CLEAN-E2E.zip` = `ff4555800de61ac389147ac7266327e0a426a926b1780335593186615eed3592`.
Migrated zips: `EH-PILOT-001-M2.zip` = `c3125f9b207329950b4f88f6923a443de0eece94d2fa17f7dd70c2ba9deaee1c`;
`EH-CLEAN-E2E-M2.zip` = `02e850d03fa33934a9df1b9ab777338b3eae721b92cf05b6c4c853da2b2714ca`.
Index: `pilots/MIGRATIONS.md`. Live zip: `EH-LIVE-001.zip` = `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744`. Offline bundle: `dist/engineer-hunter-offline-v1.5.0.zip` = `b3ba249d4872321ab83edd9e0d3a93258737f4a43ae76315051236a1b46ec204` (33 payload files).

**Коммит реализации:** `594facbbd756321757330ae84c04beb7ef1992c5`; ветка `feature/p2-first-vertical-slice`, финальный docs-коммит этой записи идёт следом и не меняет код/архивы. Push и итоговый HEAD проверяются после docs-коммита.

**Что не доказано этими проверками:** обе миграционные копии остаются research-`PARTIAL` (decision claims `PARTIALLY_VERIFIED`, владелец не подтвердил покупку); fresh-context review именно этих M2-копий не проводился (live-review относится к отдельному `EH-LIVE-001`); полного непрерывного транскрипта clean-прогона нет. Исходные архивы намеренно не проходят новый контракт — это исторические срезы, а не действующие PASS-архивы; миграция не выдаётся за оригинал.

### DONE — post-fix live P2 run and fresh-context review (`EH-LIVE-001`)

**Выполнено 2026-11-30.** Отдельный live-архив: операторский P2-бриф (робот-пылесос для 48 м², ламинат/плитка, длинные волосы, до 12 000 грн), 4 реальных источника, 4 evidence, 8 claims, 4 Unknowns, 2 покупных варианта + `do_nothing`. Это не реальный покупатель и не авторизованная покупка.

| Поле | Значение |
|---|---|
| Архив | `pilots/EH-LIVE-001/`, запись `pilots/EH-LIVE-001.md` |
| ZIP SHA-256 | `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744` |
| Валидация | exit 1; `PARTIAL`; structural `PASS`; errors `[]`; decision `PRELIMINARY`; gate `requires_owner_decision` |
| Модель/провайдер | `deepseek-v4.1-flash` / DeepAI Code, DeepSeek Harness |
| Среда | Windows 11; Python 3.12.8; harness `web_fetch` |
| Review | `deepai/qwen-3.8-flash`, session `01a22bc4-aac5-752b-a94d-579aed37dc09`, `fresh_context`, `internal_reviewer`; артефакты `reviews/C-010.json` … `reviews/C-021.json`, `reviews/README.md`, `reviews/INTEGRATION.md` |

**Результаты review по точным Claim ID:**

| Claim | Решение | Что установлено |
|---|---|---|
| `C-010` | reject | Цена/идентичность Q7 TF+ White 8 499 UAH подтверждены, но Citrus на том же URL в 09:26:26Z отдаёт `schema.org/OutOfStock`; чёрный 1141768 тоже OutOfStock. Claim остаётся `PARTIALLY_VERIFIED`, availability не используется для покупки. |
| `C-011` | confirm | 10 000 Pa, 65 dB, 280 мл, 150 мин и Dual Anti-Tangle подтверждены на Roborock SG; блок общий для Q7 TF/TF+, регион — сингапурская витрина, не гарантия UA. |
| `C-012` | confirm | Enko H40 10 212 UAH, InStock, 70 дБ, 0,4 л, 180 мин воспроизведены в 09:26:28Z; это retail declarations. |
| `C-013` | confirm | Xiaomi H40: 10 000 Pa (turbo, сноска), anti-tangle, mop pad и mop-cleaning dock; на странице Xiaomi нет dB. |
| `C-020` | confirm | Пересчёт 1y/3y: 8 499 / 10 212 UAH lower bound; unknown U-002/U-003 явные, не обнулены; Q7 — цена OutOfStock-листинга. |
| `C-021` | confirm | 10 212 − 8 499 = 1 713 UAH; 65 дБ и 70 дБ несопоставимы, доказанного преимущества Q7 по шуму нет. |

Пять claims переведены в `VERIFIED` с `verification.review_artifact_path`; `C-010` оставлен `PARTIALLY_VERIFIED`. Итоговый gate поэтому честно `PARTIAL`, а не PASS. `O-001` остаётся ведущим только как лид по названной цене: K-002 не выполнено, Q7 сейчас нельзя купить; H40 за 10 212 UAH — единственный проверенный InStock-вариант в бюджете. Покупка не выполнялась, D2 у владельца.

**Timestamp policy.** `created_at=2026-11-30T07:58:34Z` — сохранённое время сборки; `updated_at` — реальное время refresh; `captured_at` всех источников помечен `approximate`; все девять стадий pipeline имеют `time_precision=unknown` и null-времена. Точное время фаз не сохранялось и не выдумывалось; review timestamps лежат в 09:23–09:33Z.

**Ограничения.** Review внутренний, не внешний эксперт и не buyer; `independent_source_ids`/`independent_evidence_ids` пусты (повторное открытие того же URL — repeatability, не независимый источник). Нет checkout, оплаты, бронирования, домашнего замера шума и цен расходников; HTML обрезан на 100 000 символов; Roborock открывался через браузер после curl 429/403. Полный Skill-прогон reviewer не выполнял. Зелёная структурная валидация не равна подтверждённому качеству P2.

### NEXT — split time-sensitive availability from price claims

Закрыть дефект, найденный review: `C-010` смешивает цену/идентичность и наличие, а approximate `captured_at` не даёт якоря для availability.

1. Ввести отдельный availability-фрагмент с точным UTC `retrieved_at`, HTTP-статусом, URL и SHA-256 сырого ответа; не использовать approximate `captured_at` как доказательство наличия.
2. Разделить `C-010` на price/identity claim и availability claim; для каждого — отдельные evidence и review. Добавить отрицательный тест: availability claim без точного timestamp/HTTP-статуса блокируется.
3. Пересобрать `EH-LIVE-001` без изменения результатов review, обновить manifest/ZIP и прогнать validator + свежий review. До подтверждения availability решение остаётся `PRELIMINARY`, Q7 — не purchase-ready.

**Критерий:** availability подтверждена или опровергнута с точным временем и сырым артефактом; composite-claim исчез; gate остаётся `PARTIAL`, пока владелец не подтвердит покупку.

## 5. Следующие направления после NEXT

| Порядок | Направление | Что должно появиться | Статус |
|---:|---|---|---|
| 1 | Живые задачи владельца в узком P2 | Несколько новых задач выбора/покупки; сохранённая полная трасса, модель/провайдер/среда, фактические ограничения и разбор ошибок | PENDING |
| 2 | География и валюты | Обобщённая модель user location / target geography / jurisdiction / source applicability; global, country, multi-country, city/local и not-applicable; сумма + валюта + источник курса/дата | PENDING |
| 3 | Модель-независимая оценка | Единая карточка прогона, сложность задачи, метаданные модели и раздельная оценка модели и Framework | PENDING |
| 4 | Расширение классов задач | Ремонт/диагностика, инженерный расчёт и проектирование, материалы/производство, software/AI, технологические и бизнес-процессы — по мере появления реальных задач | PENDING |
| 5 | Профили и риски | Поддержка профилей за пределами P2; отдельная проверка R3, safety/legal и компетентного подтверждения | PENDING |
| 6 | Стабилизация и выпуск | Установка, offline bundle, CI, документация пользователя, release notes и подтверждённые сценарии | PENDING |

География, международная экономика и модельная оценка уже входят в целевую архитектуру. Их отсутствие в P2-коде не должно маскироваться изменением формулировок документов: это будущие задачи реализации.

## 6. Обязательная точка входа для любого нового агента

Перед изменением чего-либо:

1. Получить актуальные branch и HEAD; убедиться, что работа идёт в ожидаемой ветке и нет чужих незакоммиченных изменений.
2. Прочитать этот ROADMAP.md, затем ARCHITECTURE.md и нужные записи RESEARCH-BASE.md. Не восстанавливать замысел по старой переписке.
3. Проверить текущие файлы, код и ссылки в репозитории. Записи в этой карте — навигация, а не замена проверки актуального состояния.
4. Взять NEXT или согласованную владельцем задачу. Не запускать параллельный архитектурный пересмотр, если на это нет нового доказательства.
5. По окончании обновить эту карту: commit/branch, изменённые пути, реальные тестовые команды и результат, живые проверки отдельно, оставшиеся дефекты, один следующий шаг.

### Минимальный handoff при исчерпании лимита или смене кодера

Передавать следующему исполнителю:

- актуальную ветку и полный HEAD SHA;
- статус рабочей копии и перечень незакоммиченных изменений;
- что сделано и точные пути изменённых файлов;
- точные команды и результаты проверок (не только количество тестов);
- какие проверки были синтетическими, на архиве, живыми или независимыми;
- точные модель, провайдер и среду живого прогона — если такой прогон был;
- обнаруженные проблемы и что не удалось проверить;
- одну следующую задачу и её критерии приёмки.

**Правило непрерывности:** смена кодера, модели, клиента или завершение лимита не является основанием для нового проектирования с нуля. Новый исполнитель продолжает с фактического состояния ветки и этой точки входа.

## 7. Правила обновления карты

- Любой закрытый этап получает ссылку на commit, файл, архив или отчёт, подтверждающий результат.
- Новая информация из реальной задачи сначала фиксируется в её источнике/архиве, затем оценивается: это дефект реализации, пробел архитектуры, ограничение модели, качество источника или ошибка методики.
- Принятое изменение целевого поведения отражается в ARCHITECTURE.md; новая работа по реализации и её статус — здесь; первичные внешние источники и исследовательские выводы — в RESEARCH-BASE.md.
- Не переписывать историю пилотов: новые прогоны получают новые ID и записи.
- Не менять статус на DONE, если проверка была только описана, но не выполнена.

---
