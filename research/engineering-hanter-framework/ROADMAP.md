# Engineering-Hanter-Framework — живая дорожная карта и точка передачи

**Версия:** 2.0
**Статус:** действующий оперативный источник состояния разработки и обязательная точка входа каждого нового кодера/агента.  
**Обновлено:** 5 декабря 2026 года
**Рабочая ветка:** feature/p2-first-vertical-slice  
**Последний принятый кодовый срез:** `5101c89` — merge EH-TASK-003 в рабочую ветку поверх `3c15330`; task commit `46431eb`. Предыдущий принятый срез — `b9cbd310eab1ac78f3a6b8503f707c18276ffd1b` (EH-TASK-002, independent review PASS). `main` остаётся `f8f719256640d9a250055420a005e818dee74a24`.<br>
**Локальное состояние:** GitHub-проверка не раскрывает незакоммиченные изменения локального checkout. Новый исполнитель обязан получить актуальный HEAD и выполнить `git status`; чистота локального worktree здесь не заявляется.

**Опорные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) — целевой инструмент; [ARCHITECTURE-STEWARD.md](ARCHITECTURE-STEWARD.md) — постоянная роль архитектора и внешнее исследование/reuse; [ARCHITECTURE-GAP-REGISTER.md](ARCHITECTURE-GAP-REGISTER.md) — единый учёт пробелов, решений и заданий; [RESEARCH-BASE.md](RESEARCH-BASE.md) — источники и исследования; [BRIEF-AND-INTERVIEW-SPEC.md](BRIEF-AND-INTERVIEW-SPEC.md) — контракт взаимодействия.

---

## 0. Точка входа и текущий handoff (05.12.2026)

**Историческая база до редакции 1.4:** ветка `feature/p2-first-vertical-slice`, checkpoint `7398e480b5df6b9e9ee854d8b8141f14a96bdb71`; implementation тогда находилась в `cb7db4d9682c9970ec307630c2b5bdd1e4da7c9a`. Это историческая отметка, не текущий HEAD. Локальную рабочую копию и git status следующий исполнитель обязан проверить заново.

**Завершено в текущем milestone:**
- Stage 1: целостность `EH-LIVE-001-M2` закрыта без пересборки — 40/40 файлов и ZIP entries, 38 manifest artifacts, 0 mismatches, SHA-256 совпадает с sidecar; original `EH-LIVE-001` и исторические выводы не менялись.
- Stage 2: реализован узкий `P2_ENGINEERING_ANALYSIS` для R2/E2 электроники/радиосвязи. 7 targeted analysis tests и 97 общий suite — результаты запуска зафиксированы в отчёте кодера; action-профиль сохранён.
- Stage 3: `EH-LIVE-002` — первый живой idea-first разбор с 12 sources / 17 evidence / 21 claims / 9 unknowns / 0 options. Исследовательский результат PARTIAL/PRELIMINARY; нет bench/field measurements, текущей цены, teardown/patent search и regulatory determination. Не считается инженерной валидацией физического устройства.

**Обновление по EH-LIVE-004 (03.12.2026, итоговая ревизия Кодера):** первоначальная формулировка `QUALIFIED (bounded)` уточнена самим итоговым отчётом. Ограниченная reference-first способность — визуальная локализация отказа и диагностический маршрут — не означает прохождение Stage 4. Итоговый статус пилота `PARTIAL`; сам Кодер отвечает, что Stage 4 = `NOT_QUALIFIED`, поскольку критические физические unknowns не разрешены, эксперимент не выполнен и независимого fresh-context/external review нет. Архив не присутствует в remote branch и пока не доступен независимому аудитору.

**Отчётный пакет Кодера:** `EH-LIVE-004-review-package-2026-12-03.zip`, заявленный SHA-256 `B85E78D384DEB9095E5F3D6711BF2A7884E204DCEAA63769F08AE98942EEB56B`; заявлены CRC OK, 107 SHA256SUMS entries и 0 mismatches. Baseline payload не сохранён, поэтому `DIFF.patch` — структурированный diff, а не byte-exact patch. До получения самого ZIP все эти checksum/package properties считаются owner-reported, не независимо подтверждёнными.

**Независимый аудит 04.12.2026:** ZIP EH-LIVE-004 получен; SHA-256/CRC/SHA256SUMS/manifest artifacts перепроверены и совпали. Содержательная приёмка выявила несовпадение U-008…U-012 и duplicate U-015, coverage source/evidence mismatch, неверный FPL locator, stale schema metadata и незакрытые вопросы experiment plan. `EH-TASK-001 = REWORK_REQUIRED`; полный scope исправлений находится в task-файле. Это не меняет физические ограничения кейса.

**Повторная архивная проверка 04.12.2026:** исправленный пакет `EH-LIVE-004-review-package-2026-12-04-r2.zip` проверен независимо. `EH-TASK-001 = ACCEPTED` только в части archive correction/integrity: ZIP/checksum/manifest-целостность подтверждены, содержательные дефекты прежней версии исправлены в пределах этой архивной задачи. Это не является содержательной приёмкой инженерного результата, не переводит EH-LIVE-004 в QUALIFIED и не снимает физические unknowns.

**Принято 05.12.2026:** `EH-TASK-002 = ACCEPTED`, независимая архитектурная проверка commit `b9cbd310eab1ac78f3a6b8503f707c18276ffd1b` — PASS, материальных замечаний нет. `EH-GAP-001 = CLOSED_VERIFIED`. Строгий Claim Review действует только для schema 2.2; пять корневых версий 2.0/2.1/2.2 сверяются. Подробные ограничения и типы доказательств зафиксированы в task-файле и реестре.

**Направление, принятое владельцем 05.12.2026:** Framework должен выдавать максимально полную полезную картину уже после первого прохода; найденные сведения не теряются из-за неполной проверки, но получают ясный статус, причину неопределённости и способ дальнейшей проверки. Продукт развивается через реальные задачи: получаем результат → вместе оцениваем полезность и пропуски → исправляем конкретные выявленные проблемы → повторяем живой прогон. Синтетические тесты закрепляют исправления, но не заменяют боевые прогоны.

**Ближайшее задание Кодеру:** [EH-TASK-003 — Traceability Closure](tasks/EH-TASK-003-TRACEABILITY-CLOSURE.md) — **кодовая часть сдана 05.12.2026**: commit `46431eb`, merge `5101c89` в рабочую ветку, push в `origin`. Validator `2.5.0`, Skill `1.8.0`. Валидатор проверяет согласованность связей Q → Claim → Evidence → Source, целостность owner-ссылок и каноническую таблицу Unknowns в отчёте; строгие правила действуют только для schema 2.2, архивы 2.0/2.1 сохраняют прежний путь.

**Сделано в EH-TASK-003:**

- сквозная цепочка с обратной проверкой `source_ids` — Evidence вопроса обязан ссылаться на источник из этого вопроса;
- `ok` и `empty` источник обязаны иметь соответствующее Evidence; `error`/`skipped` остаются записью попытки;
- linked_unknown/decision_question/option/answer_input владельческих вопросов сверяются с каноническими реестрами;
- `report.md` обязан содержать каноническую таблицу Unknowns: каждый `U-*` ровно один раз, вопрос и статус совпадают с `unknowns.jsonl`;
- уникальность `source_ids`/`evidence_ids` внутри вопроса (spec §4.2.1);

- исправлены четыре дефекта, найденные при независимом review: таблица вне раздела Unknowns, таблица без внешних пайпов, столбец `Source ID` перекрывал `Unknown ID`, `null`-коллекции давали исключение вместо BLOCKED.

**Побочная находка, важная для всех архивов:** хэши артефактов в исторических пилотах записаны над CRLF-байтами, а checkout хранит LF, поэтому структурная проверка срабатывала на перенос строк, а не на подмену содержимого. Введён `hash_matches`: он принимает CRLF-вариант того же текста и отклоняет любое изменение содержимого. После правки `EH-LIVE-001`, `EH-LIVE-001-M2`, `EH-LIVE-002`, `EH-LIVE-003` и `EH-AUDIO-001` дают `PARTIAL / PASS / 0 errors`.

**Что осталось открытым:**

1. `EH-PILOT-001-M2` (4 ошибки) и `EH-CLEAN-E2E-M2` (12 ошибок) содержат raw HTML, который **не совпадает** с записанными хэшами — файлы отличаются от момента съёмки на 89–167 и 13–3058 байт. Это не перенос строк; нужно решение архитектора: повторный захват или явное принятие расхождения. Тесты фиксируют ровно этот список ошибок, чтобы дефект не потерялся.
2. Живой архив `EH-AUDIO-002` не создан — владелец ещё не подтвердил объём.

**После кодовой части — обязательный живой результат:** новый архив EH-AUDIO-002, продолжение исследования радиоприёмника и цифрового плеера. Старый EH-AUDIO-001 не переписывать. Первый проход должен показать широкий охват, найденные сведения и их статусы, причины непроверенности и конкретные способы дальнейшей проверки. Владелец оценивает пользу, затем выбираются следующие реальные дефекты.

`EH-GAP-002` и `EH-GAP-007` остаются отдельными отложенными кандидатами; `EH-GAP-005` относится к формальной квалификации Stage 4/5 и не блокирует живые прогоны. Новых веток, PR и Stage 5 не создавать.

**Stage 4:** `NOT_QUALIFIED` по итоговому отчёту Кодера; исправление архива и ограниченная визуальная capability не засчитываются как полноценная квалификация Stage 4. **EH-LIVE-004:** остаётся `PARTIAL / PRELIMINARY / D0 / action_gate=blocked`; `chosen_option_id=null`, ни один option не выбран. **Stage 5:** `PENDING / BLOCKED` для формального синтеза общего ядра и заявления междоменной универсальности до независимой проверки, закрытия обязательных блокеров и отдельного решения владельца. Этот gate **не блокирует** живые задачи на уже поддерживаемых профилях, выдачу частичного полезного результата или исправление конкретных дефектов.

**Граница доказательств:** пакет `EH-LIVE-004-review-package-2026-12-04-r2.zip` независимо проверен на архивную целостность (SHA-256/CRC/SHA256SUMS/manifest artifacts); это не содержательная техническая приёмка. Физические unknowns, корректность инженерных выводов, качество evidence/claims и Stage 4 независимо не подтверждены.

**Решение gate — EH-GAP-005 (06.12.2026):** владелец выбрал **Вариант A** — Stage 4 = демонстрация reference-first capability (визуальная локализация + проверяемый план). Фактическое измерение физического свойства и независимый review — отдельные этапы для R3-случаев. Текущий итог EH-LIVE-004 `NOT_QUALIFIED` сохраняется как заявленный отчётом. Stage 5 остаётся PENDING/BLOCKED до отдельного решения.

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
| Общая архитектура | ARCHITECTURE.md v1.5 описывает универсальную цель, reference-first понимание незнакомых объектов/технологий, раздельный технический prior art и коммерческий рынок, инженерную декомпозицию, контекст портфеля пользователя и ценность шире цены. Это целевое описание, не факт реализации | DONE как целевой документ; новые способности TARGET |
| Implementation Spec | BRIEF-AND-INTERVIEW-SPEC.md, редакция 5: подробный протокол Brief, owner inputs, вопросы, impact, достаточность, пауза/возобновление | PARTIAL относительно реализации |
| Исследовательская база | RESEARCH-BASE.md v1.2 — единый каталог источников и внутренних исследований; подробные исходные материалы сохранены в отдельных отчётах и пилотных архивах | DONE как начальный индекс; пополняется постоянно |
| Engineer Hunter Skill | На рабочей ветке SKILL.md версии 1.8.0; action/TCO-контракт, узкий analysis-контракт, строгий Claim Review 2.2 и сквозная целостность связей 2.2 синхронизированы с валидатором. Owner input provenance различает BCP-47 language, verbatim и extracted context | FACT по файлу; качество поведения требует живых прогонов |
| Валидатор P2 | protocol_v2.py, версия 2.5.0, схема 2.2 с исторической 2.1 и legacy 2.0; строгий Claim Review contract и сквозная цепочка Q → Claim → Evidence → Source — только для 2.2; каноническая таблица Unknowns в отчёте; пять корневых `schema_version` обязаны совпадать с manifest, mixed labels -> BLOCKED; хэши артефактов принимают CRLF-вариант того же текста; action Build/Hybrid/Adapt/Repair требует itemized procurement, reconciliation с aggregate purchase, stock/freshness и staleness checks; budget may remain unknown. Analysis по-прежнему допускает пустые options только с причиной | Узкий реализованный срез, не универсальная схема |
| EH-AUDIO-001 | Реальный P2 action pilot: 21 Sources, 32 Evidence, 33 Claims, 13 Unknowns, 12 Options; сравнение Buy/Build/Hybrid по радио и цифровому плееру, включая два T-Embed hybrid варианта и itemized player BOM. Структурный validator PASS, final gate PARTIAL, decision PENDING, action blocked | Owner target radio-vs-player unresolved; full video/cloud retrieval, independent market review and physical validation remain open |
| Поддерживаемый профиль | Два явных R2/E2-среза: готовое физическое изделие с покупкой и чистый инженерный разбор электроники/радиосвязи; без R3 safety/legal и без P0/P1 | Ограничение текущей реализации; universal engineering не заявлен |
| Тестовый набор | 126 тестов; targeted EH-TASK-002 18/18 exit 0, contract suite 65/65 exit 0; полный suite 126 tests, 3 failures (exit 1) | PARTIAL: Кодер сообщает те же три имени failures на baseline; сырые baseline logs/tracebacks не приложены и независимо не воспроизводились; полный suite не зелёный |
| Первый пилот | pilots/EH-PILOT-001: исторический архив сохранён; pilots/EH-PILOT-001-M2 — миграционная копия с canonical decision/action/TCO; structural PASS, итог PARTIAL, Decision PRELIMINARY | PARTIAL (research) |
| Второй clean-session архив | pilots/EH-CLEAN-E2E: исторический архив сохранён; pilots/EH-CLEAN-E2E-M2 — миграционная копия: 19 Sources, 19 Evidence, 21 Claims, 7 Unknowns, 3 Options; structural PASS, итог PARTIAL, Decision PRELIMINARY, action_gate requires_owner_decision | PARTIAL (research) |
| Availability-aware миграция | `pilots/EH-LIVE-001-M2`: schema 2.1, 7 Sources, 7 Evidence, 12 Claims, 5 Unknowns, 3 Options; Q7 price leader/OutOfStock, H40 preliminary purchase-ready leader/InStock; structural PASS, итог PARTIAL, Decision PRELIMINARY; internal fresh-context review подтверждает новую Decision | PARTIAL (research); M2 ZIP SHA `487c43ec…` (в отчёте кодера 230 615 байт); original legacy ZIP `a9dde040…` и исходный `decision.json`/`C-010 review` сохранены |
| Idea-first engineering case | `pilots/EH-LIVE-002`: schema 2.1, 12 Sources, 17 Evidence, 21 Claims, 9 Unknowns, 0 Options (пустые с причиной); GPS/LoRa/GSM-трекер для кота разобран по архитектурам, подсистемам, потокам и расчётам; structural PASS, итог PARTIAL, Decision PRELIMINARY, `action_gate=blocked`; 53 файла, ZIP SHA `1c3e535b…` | PARTIAL (research); физических измерений, цены и field-проверки нет; internal fresh-context review — PARTIAL, не внешняя экспертиза |
| Независимая свежая проверка исторического `EH-CLEAN-E2E` | В архиве зафиксировано, что fresh-context reviewer был недоступен; полный непрерывный transcript того clean-прогона не сохранён, есть terminal summary и отдельный entry transcript первого пилота. Это ограничение именно старого `EH-CLEAN-E2E`, не review нового `EH-LIVE-002` | NOT DONE |

### 2.2. Что именно доказывает второй пилот

В EH-CLEAN-E2E сохранены реальные артефакты одного делегированного чистого прогона. В logs/delegated-run-summary.md зафиксирована модель deepseek-v4.1-flash / провайдер deepai-deepseek. Это метаданные только этого прогона, а не общий протокол оценки моделей.

Validation report показывает структурную целостность, но решение осталось предварительным. В архиве не было свежего независимого reviewer-pass; все decision-relevant claims были PARTIALLY_VERIFIED. Это не доказывает окончательную правильность рекомендации или верхнюю границу возможностей Framework.

Не заявлять, что покупка, заказ или оплата выполнялись. Архив содержит рекомендацию и условия, но действие остаётся за владельцем.

## 3. Открытые проблемы, ограничения доказательств и целевые пробелы

Раздел отделяет исправленные исторические дефекты от реально открытых задач. Не переносить закрытые проблемы обратно в список текущих дефектов.

### 3.1. Исправленные дефекты P2 (история)

Следующие проблемы были обнаружены в пилотах и закрыты в P2 hardening, зафиксированном в кодовом commit `be4eeb3f678b1922ec8d95dbef540b1fba047223` и описанном в §4:

- смешение `chosen_option_id` и `leading_option_id` в предварительном и окончательном решениях;
- необоснованный числовой ноль/«гарантированная тишина» для `do_nothing`;
- отсутствие детерминированной пересборки TCO из его компонентов;
- расхождения в структуре `action` и неканонические алиасы;
- недостающие проверки обязательного purchase-компонента, двусторонней целостности Unknown-cost, активности no_action и хронологии timestamps.

Это исторические дефекты, не текущий список незакрытой работы. Повторное открытие возможно только при новом воспроизводимом свидетельстве.

### 3.2. Реально открытая целостность архивов и ограничения доказательств

1. **EH-LIVE-001-M2 manifest/ZIP — CLOSED 2026-11-30.** Два review-файла (`reviews/DECISION.json`, `reviews/M2-REVIEW.md`) уже совпадали с manifest; пересборка не потребовалась. Повторно проверены 40 файлов каталога и 40 записей ZIP, 38 manifest artifacts, 0 mismatches; ZIP SHA `487c43ec…`, sidecar совпадает. Исторические решения и original `EH-LIVE-001` не изменялись. Это была ограниченная архивная доводка, не новый этап архитектуры.
2. **Исторические пилоты остаются PARTIAL.** Отсутствие покупки/checkout, физических измерений и отдельных внешних подтверждений не позволяет повысить исследовательские решения до окончательных. Эти ограничения нельзя исправить формулировкой в отчёте.
3. **Полнота трассы прогона ограничена.** Для некоторых старых архивов нет полного непрерывного transcript либо отдельного fresh-context review. Это ограничение доказательства качества поведения, не установленный дефект текущего валидатора.

### 3.3. Целевые способности, ещё не подтверждённые реализацией

ARCHITECTURE.md v1.2 уточняет целевое поведение: начинать с неполных идей и референсов, реконструировать инженерное устройство незнакомого объекта, объяснять принцип и подсистемы, оценивать практическую ценность и проверять связи с доступным портфелем пользователя. Узкий analysis-срез теперь реализован: `P2_ENGINEERING_ANALYSIS`, R2/E2, электроника/радиосвязь, `decision.mode=analysis`, пустые `options.json` только с `comparison_not_applicable_reason`, без обязательной валюты/цены/TCO и без искусственного `do_nothing`; `D0`, `outcome=inform`, `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason=analysis`, `action_gate=blocked`. `PRELIMINARY` допустим без лидера, но не означает project readiness. Это закрывает конкретный разрыв для чистого инженерного разбора, **не** делает Framework универсальным и не ослабляет action-профиль. Idea-first/reference-first понимание незнакомого объекта, мультимодальность и другие инженерные домены остаются целевыми, не подтверждёнными этим срезом.

## 4. Текущий приоритет и следующая точка входа

### DONE — смысловая целостность P2-архивов и валидатора

**Закрыто 2026-11-30 на ветке `feature/p2-first-vertical-slice`.** Это не объявление полной поддержки P2: live-поведение и независимый fresh-context review остаются отдельными, ещё не закрытыми доказательствами.

| Дефект | Что изменено | Проверка |
|---|---|---|
| chosen/leading | Валидатор 2.2.0: `FINAL`/`CONDITIONAL` — только chosen; `PENDING`/`PRELIMINARY` — только leading, `outcome=undecided`, соответствующий `no_action_reason`; оба поля одновременно запрещены; добавлены отрицательные тесты. | `test_chosen_and_leading_cannot_be_the_same_option`, `test_preliminary_decision_cannot_claim_a_chosen_option`, `test_final_decision_records_only_the_chosen_option`, `test_final_requires_a_chosen_option` — OK |
| 0 dB / отсутствие данных | `do_nothing` не может иметь known performance attribute, числовой 0 dB, «guaranteed silence» или числовой TCO без измерения. В миграционных копиях — `attributes.status=unknown`, `tco_1y/3y=null`, `tco_completeness=unknown`, отдельный Unknown. | `test_do_nothing_cannot_claim_known_zero_noise`, `test_do_nothing_numeric_zero_total_is_rejected`; оригинал clean отклоняется по `guaranteed silence` — OK |
| TCO | Компоненты `{name, kind, period, basis, amount|unknown_id}`; `tco_completeness`; детерминированный пересчёт 1y/3y, `price_uah`, `upfront_action_cost`; запрет ручной подмены и `Unknown=0`. | `test_tco_total_must_match_components`, `test_tco_component_change_requires_recalculated_total`, `test_unknown_cost_component_must_be_declared` — OK |
| Action | Один контракт: `{type, option_id, currency, upfront_action_cost, description}`; `target`/`upfront_cost` — отклоняемые алиасы; действие сверяется с выбранным/ведущим вариантом и его cost model. Обновлены Skill, шаблоны, schema reference, architecture. | `test_action_uses_canonical_option_and_cost_fields`, `test_action_option_must_match_the_leading_option`, `test_noncanonical_decision_alias_is_rejected` — OK |
| Историческая миграция | Оригиналы не изменялись. Созданы `EH-PILOT-001-M2` и `EH-CLEAN-E2E-M2` с новыми ID, `MIGRATION.md`, `manifest.migration`, source/migrated SHA-256; рекомендации и первичные captures сохранены. | `test_pilot_migration`: `EH-PILOT-001`/`EH-CLEAN-E2E` оригиналы ожидаемо не проходят новый контракт, обе 2.0-копии — structural PASS/PARTIAL; `EH-LIVE-001` остаётся legacy 2.0, его M2-ревизия проверена отдельно; source/migrated ZIP hashes pinned — OK |
| Exactly-one purchase | Каждый активный вариант обязан иметь ровно один `kind=purchase` с `period=once`; отсутствие, дубль или другой период блокируются. | `test_purchase_component_is_required`, `test_exactly_one_purchase_component_is_required`, `test_purchase_component_period_must_be_once` — OK |
| Unknown-cost integrity | `unknown_cost_ids` и `tco_components[].unknown_id` двусторонни; каждый ID существует в `unknowns.jsonl`; unknown-компонент не имеет суммы и не попадает в known-итог; `do_nothing` требует реальный unknown-компонент. | `test_declared_unknown_must_have_a_component`, `test_component_unknown_must_exist_in_unknown_registry`, `test_unknown_component_is_not_folded_into_known_totals`, `test_do_nothing_requires_an_explicit_unknown_component` — OK |
| Active no_action | `no_action.option_id` должен ссылаться на существующий активный вариант класса `do_nothing`; неактивный отклоняется. | `test_no_action_option_must_be_active` — OK |
| Timestamp integrity | `updated_at` не раньше `created_at`; `progress.updated_at` внутри окна; `captured_at` не противоречит reconnaissance; стадии pipeline валидны, упорядочены и не пересекаются; `time_precision=unknown` требует null-времена. | `test_manifest_updated_at_cannot_precede_created_at`, `test_source_capture_must_fit_reconnaissance`, `test_pipeline_stage_times_must_be_ordered`, `test_pipeline_can_mark_unknown_time_without_inventing_it` — OK |

**Точные проверки (2026-11-30, Python 3.12.8, Windows, repo root):**

```powershell
python -m unittest discover -s skills/engineer-hunter/tests -v
# exit 0; Ran 90 tests; OK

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

python skills/engineer-hunter/scripts/validate_research.py --refresh-manifest --output pilots/EH-LIVE-001-M2/validation-report.json pilots/EH-LIVE-001-M2
# exit 1; PARTIAL; structural PASS; errors []; C-010/C-031 partial; PRELIMINARY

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
Index: `pilots/MIGRATIONS.md`. Live zip: `EH-LIVE-001.zip` = `a9dde040ccb70ffbe3df02042a907b872cfbcda8751c627c06c2436998451744`; migrated revision: `EH-LIVE-001-M2.zip` = `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`. Offline bundle: `dist/engineer-hunter-offline-v1.5.0.zip` = `1f48abf2172b8a3e036848fc016e9517f05c0080ccd60d79c6a3ea5cc52bf91f` (33 payload files).

**История подтверждённой ветки после P2-реализации:** `594facbbd756321757330ae84c04beb7ef1992c5` — реализация P2 hardening; `deec4ff4e8521b234bd0165c66ec64f904ca7763` и `37f6f4d3a12a2994ca2d3699944b64858ddc0a90` — синхронизация handoff/проверенного HEAD в ROADMAP; `6c6b829b94a5ef76f6700c80c07909f63bebeb90` — обновление RUN-003 после fresh-context review и защита от перезаписи `EH-LIVE-001` историческим генератором; `a4e498fccb3077491dc0cc38b42e254d43cbf323` и `4ae15b5e07156ac92bf6c27d38c6fb3c5c49ccc0` — последующие docs-only синхронизации HEAD и offline bundle hash. Следующие commits `d53f070b33201fedf32ebbb886c694f960e669e9`, `3b32286e578c59248cd063893267c36892ced7ae` и текущий ROADMAP sync — docs-only изменения архитектуры/исследовательской базы/точки передачи; code, tests and pilot archives не менялись.

**Что не доказано этими проверками:** `EH-PILOT-001-M2` и `EH-CLEAN-E2E-M2` остаются research-`PARTIAL` (decision claims `PARTIALLY_VERIFIED`, владелец не подтвердил покупку); fresh-context review именно этих двух старых M2-копий не проводился (live-review относится к `EH-LIVE-001`/`EH-LIVE-001-M2`); полного непрерывного транскрипта clean-прогона нет. Исходные `EH-PILOT-001`/`EH-CLEAN-E2E` намеренно не проходят новый контракт; `EH-LIVE-001` сохранён как schema-2.0 legacy-срез и отдельно не переоценивается, его исправленная ревизия — `EH-LIVE-001-M2`. Миграция не выдаётся за оригинал.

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

Пять claims переведены в `VERIFIED` с `verification.review_artifact_path`; `C-010` оставлен `PARTIALLY_VERIFIED`. Итоговый gate поэтому честно `PARTIAL`, а не PASS. `O-001` остаётся ведущим только как лид по названной цене: K-002 не выполнено, Q7 сейчас нельзя купить; H40 за 10 212 UAH — единственный проверенный InStock-вариант в бюджете. Покупка не выполнялась, D2 у владельца. При этом `decision.json` всё ещё содержит `leading_option_id=O-001` и `action.option_id=O-001`; поясняющий текст говорит, что Q7 OutOfStock и не purchase-ready. Это не просто вопрос формулировки: поле лидерства и цель действия семантически расходятся с подтверждённой доступностью. H40 нельзя автоматически объявить общей рекомендацией только потому, что он InStock — его нужно оценить по всем обязательным требованиям и неизвестным.

**Timestamp policy.** `created_at=2026-11-30T07:58:34Z` — сохранённое время сборки; `updated_at` — реальное время refresh; `captured_at` всех источников помечен `approximate`; все девять стадий pipeline имеют `time_precision=unknown` и null-времена. Точное время фаз не сохранялось и не выдумывалось; review timestamps лежат в 09:23–09:33Z.

**Ограничения.** Review внутренний, не внешний эксперт и не buyer; `independent_source_ids`/`independent_evidence_ids` пусты (повторное открытие того же URL — repeatability, не независимый источник). Нет checkout, оплаты, бронирования, домашнего замера шума и цен расходников; HTML обрезан на 100 000 символов; Roborock открывался через браузер после curl 429/403. Полный Skill-прогон reviewer не выполнял. Зелёная структурная валидация не равна подтверждённому качеству P2.

### DONE — availability-aware decision and recommendation (EH-LIVE-001-M2)

**Реализация завершена коммитом `be4eeb3f678b1922ec8d95dbef540b1fba047223` (2026-11-30).** Исходный `EH-LIVE-001`, ZIP и старые review artifacts не изменены; создана отдельная миграционная ревизия `EH-LIVE-001-M2` со schema 2.1.

| Поле | Значение |
|---|---|
| Кодовый commit / remote | `be4eeb3f678b1922ec8d95dbef540b1fba047223`; remote совпадает по GitHub compare |
| Изменения | 55 файлов, `+3927 / -56` (по коммиту) |
| Архив | `pilots/EH-LIVE-001-M2/`, 40 файлов; ZIP SHA-256 `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`; размер 230 615 байт указан в отчёте кодера |
| Валидация | exit 1; `PARTIAL`; structural `PASS`; errors `[]`; 7 sources / 7 evidence / 12 claims / 5 unknowns / 3 options; `PRELIMINARY`; `requires_owner_decision` |
| Decision | `price_leader_option_id=O-001` (Q7, 8 499 UAH, OutOfStock, `purchase_ready=false`); `leading_option_id=O-002` (H40, 10 212 UAH, InStock, `purchase_ready=true`); `action.option_id=O-002`; `chosen_option_id=null`; D2 остаётся у владельца |
| Открытые Unknowns | U-001 noise; U-002 consumables/repair; U-005 H40 Ukraine warranty/service. H40 — предварительный лидер по availability + declared mandatory requirements, не окончательный победитель |
| Review | `reviewer:deepseek-v4.1-flash:m2-fresh-2026-11-30T11:12:35Z`, session `cf1ab972-f776-4bc7-9d63-e79350abfd97`; fresh-context internal reviewer. C-030/C-032/C-033 и DECISION подтверждены; C-031 остаётся historical/PARTIALLY_VERIFIED. Reviewer использовал ту же модель/семейство DeepSeek, что и исследователь; это не внешняя экспертиза и не независимая модельная проверка |
| Проверки | По отчёту кодера: `unittest` → exit 0, 90 tests; `py_compile` → exit 0; Markdown links → exit 0, 47 files / 2 local links; offline bundle → exit 0, 33 files; шесть новых readiness regressions проходят |

**Проверенная логика поведения:**
- Цена и наличие больше не объединены в один текущий Claim: `C-030` identity/price, `C-032` current Q7 OutOfStock, `C-033` current H40 InStock; `C-031` сохранён как историческое наблюдение без raw body/status.
- Валидатор schema 2.1 различает `price_leader_option_id` и `leading_option_id`, проверяет purchase readiness, freshness, обязательные требования и согласованность buy action.
- OutOfStock/unknown/stale/mandatory-fail нельзя использовать как purchase-ready, `leading_option_id`, `chosen_option_id` или buy target; отсутствие purchase-ready варианта требует `INSUFFICIENT`/`no_action`.
- H40 допустим как предварительный вариант только по текущему сохранённому наличию и заявленным обязательным характеристикам. Checkout, сервис, шум и полный TCO не подтверждены; перед реальной покупкой нужна новая проверка и решение владельца.

**Целостность архива — CLOSED 2026-11-30.** В `reviews/M2-REVIEW.md` ранее было зафиксировано, что две review-записи могли быть изменены после генерации `manifest.json`. Повторная проверка показала: оба файла уже совпадают с manifest; пересборка ZIP не потребовалась. Проверены 40/40 файлов каталога и ZIP, 38 manifest artifacts, 0 mismatches; ZIP SHA `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`, sidecar совпадает. Исторические review conclusions не переписаны.

**Историческая schema 2.1 и legacy schema 2.0.** Валидатор сохраняет совместимость с историческими архивами 2.1 и 2.0; оригинал EH-LIVE-001 поэтому даёт structural PASS/PARTIAL, а не искусственный отказ. Это корректно для чтения истории. Новые записи и миграции должны использовать schema 2.2; schema 2.1 читается без миграции и не требует новых обязательных полей/checks 2.2. Не вводить quarantine/strict reject только ради того, чтобы старые архивы падали; strict-mode для 2.2 обсуждать отдельно, если появится реальное использование legacy как актуального решения.

**Контрольная точка EH-TASK-002 (FACT по коду на 05.12.2026):** schema 2.2 — текущая; строгий Claim Review contract (ровно шесть canonical checks, каждое значение JSON boolean `true`, синхронизация Claim ↔ review) применяется только к 2.2. Schema 2.1 сохраняет прежний review-путь; реальные EH-LIVE-002/003 остаются с прежними gate/counts/warnings/partial reasons (отличается `validator_version`). Пять корневых `schema_version` для 2.0/2.1/2.2 обязаны совпадать с manifest; mixed labels блокируются до gate-проверок. Принятый кодовый commit: `b9cbd310eab1ac78f3a6b8503f707c18276ffd1b`. Независимая архитектурная проверка — PASS; `EH-TASK-002 = ACCEPTED`, `EH-GAP-001 = CLOSED_VERIFIED`. Skill 1.7.0, validator 2.4.0. По отчёту Кодера: targeted 18/18, contract suite 65/65, validator tests 30/30, py_compile/Markdown links/diff-check — exit 0. Полный suite не зелёный: 126 tests, 3 failures, exit 1. Кодер сообщает о тех же именах отказов на baseline `ae707a8`, но исходные baseline tracebacks/run artifacts не приложены и в этом review повторно не воспроизводились. Это ограничение тестового доказательства, не причина объявлять весь suite успешным. Stage 5 остаётся заблокирован по отдельным EH-LIVE-004/owner gates.

**Границы доказательства.** `90/90` и прочие команды приведены по отчёту кодера; в этой аудиторской сессии локальное переисполнение не выполнялось. В GitHub подтверждены commit/remote, код, тестовые определения, M2 data и `validation-report.json`; последний фиксирует structural PASS и final PARTIAL. Нет external reviewer, buyer, checkout, оплаты, домашнего замера шума, расходников/ремонта и подтверждённого украинского сервиса H40.

**История выполненного задания:** исходное ТЗ на availability-aware decision передавалось кодеру отдельно. Его результат, ограничения, коммиты и открытая архивная оговорка зафиксированы выше; дублировать полное ТЗ в дорожной карте не требуется. Следующая точка входа — §5.

### PARTIAL — live engineering analysis and narrow analysis profile (`EH-LIVE-002`)

**Выполнено 2026-11-30, implementation commit `cb7db4d9682c9970ec307630c2b5bdd1e4da7c9a`.** Это живой разбор GPS/LoRa/GSM-трекера для кота из README.md §9, а не товарный рейтинг. Архив: `pilots/EH-LIVE-002/`; ZIP: `pilots/EH-LIVE-002.zip`.

| Поле | Значение |
|---|---|
| Реализация | `P2_ENGINEERING_ANALYSIS` (R2/E2, электроника/радиосвязь, без R3 safety/legal); action-профиль `P2_READY_DEVICE_PILOT` не ослаблен |
| Изменённые файлы | `skills/engineer-hunter/scripts/protocol_v2.py`, `scripts/validate_research.py`, `tests/_v2_fixture.py`, `tests/test_v2_contract.py`, `SKILL.md`, `references/archive-schema-v2.md`, `references/p2-first-slice.md`, `references/validation-protocol.md`, `research/engineering-hanter-framework/ARCHITECTURE.md`; новый `pilots/EH-LIVE-002/` |
| Архив | 12 Sources, 17 Evidence, 21 Claims (16 VERIFIED, 3 PARTIALLY_VERIFIED, 2 UNVERIFIED hypotheses), 9 Unknowns, 0 Options (пустые, с `comparison_not_applicable_reason`); 8 PASS / 3 PARTIAL coverage questions |
| Decision | `DEC-EH-LIVE-002`, `PRELIMINARY`, `mode=analysis`, `outcome=inform`, `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason=analysis`, `action_gate=blocked`, `D0`; C-021 частично проверен, U-001 критически открыт |
| Валидация | `python skills/engineer-hunter/scripts/validate_research.py pilots/EH-LIVE-002 --refresh-manifest --output pilots/EH-LIVE-002/validation-report.json` → exit 1; structural `PASS`; gate `PARTIAL`; errors `[]`; warning Q-011 об evidence-level coverage. Это ожидаемый PARTIAL, не PASS |
| Тесты | targeted 7 analysis-регрессий → exit 0, `OK`; полный suite → exit 0, `Ran 97 tests`, `OK` (на 30.11.2026) |
| Целостность | 53 файла каталога / 53 записи ZIP; 51 manifest artifact; 0 missing, 0 extra, 0 hash mismatches; ZIP SHA-256 `1c3e535b316cc20dca42e048e3844283180fa9b3e66c63a206669cce13106fc6`; `.sha256` совпадает; размер 182 020 байт |
| Review | `reviews/ENGINEERING-REVIEW.md` и `reviews/DECISION-REVIEW.json`; reviewer `reviewer.eh-live-002`, `fresh_context`, internal; verdict **PARTIAL/PRELIMINARY**, не внешний аудит |

**Что именно разобрано.** Сравнены семейства: GNSS+cellular, GNSS+LoRa (raw и LoRaWAN), BLE/UWB/Find My, гибрид, store-and-forward и RF-homing. Для каждого показаны сигнальный/данные/энергетический потоки, а не только название. Подсистемы: навигация, MCU/firmware, радио/антенны, cellular/LoRa, питание/батарея, корпус/крепление/масса, сервер/софт. Коммерческие устройства (Tractive, FindMyCat, Apple Find My) использованы как контекст, не вместо инженерного анализа. LoRaWAN TDOA, satellite, RFID/acoustic не оценивались и отмечены как gap, не как скрытый вывод.

**Расчёты — сценарий, не измерение.** FSPL на 868 МГц: 91.22 dB на 1 км, 100.76 dB на 3 км. При +16 dBm EIRP, −148 dBm sensitivity и 13 dB allowance запас 50.24 dB на 3 км; это free-space upper bound, не поле. Энергия при 1000 mAh/3.7 V, 27 mA × 30 s acquisition, 120 mA × 1 s TX, 0.05 mA sleep: 60 s → 2.68 сут, 300 s → 13.25 сут, 3600 s → 135.32 сут до 85% conversion; без измерения реального profile. Цены/TCO не вычислялись: проверенных текущих цен нет.

**Провенанс и границы.** README §9 говорит о коте, уходящем на день, и 1–3 км; Украина и 6000 UAH пришли из второго агента, не являются owner-verbatim и не используются как текущая цена. Старые модели/цены/выводы не перенесены. Портфель проверен read-only: найдены `cat-location-tracker` и `cat-beacon`, но конкретные артефакты не переиспользованы как текущее Evidence; несвязанные/недоступные источники отмечены `unavailable/not_assessed`. Физических измерений, field range, массы, SAR, regulatory determination и цены нет; поэтому PRELIMINARY и blocked.

**Ограниченная архивная задача `EH-LIVE-001-M2`.** Повторно проверена без пересборки: 40/40 файлов и ZIP entries, 38 manifest artifacts, 0 mismatches; ZIP SHA `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`; original `EH-LIVE-001` и historical conclusions сохранены.

**Остаточное ограничение.** Offline bundle `v1.5.0` не пересобирался и не содержит analysis-срез; его обновление — отдельная release-задача, не заменяющая E1/E2 и не входящая в этот срез.

**Отдельная условная ветка физической валидации трекера — не текущая следующая задача Framework.** Она имеет смысл, только если владелец отдельно подтвердит, что хочет продолжать именно этот физический проект. Тогда сначала выполнить E0: уточнить live-поиск или запись маршрута, допустимые массу/объём, крепление и breakaway, целевую географию и применимые радиочастотные ограничения. После E0 можно планировать E1 bench (токовый профиль и GNSS fix yield), затем отдельные conducted/RF-испытания и полевые PDR-тесты. Испытание на животном — отдельный последующий этап с owner/vet acceptance. Не покупать компоненты и не запускать field trial автоматически из этого исследовательского отчёта.

## 5. Следующие направления после P2 correction

| Порядок | Направление | Что должно появиться | Статус |
|---:|---|---|---|
| 1 | Ограниченная финализация EH-LIVE-001-M2 | Проверка manifest/ZIP без переписывания истории | DONE 2026-11-30: 40/40 файлов и ZIP entries, 38 manifest artifacts, 0 mismatches; ZIP SHA `487c43ec…`; пересборка не потребовалась |
| 2 | Второй живой idea-first инженерный прогон | Исследование GPS/LoRa/GSM-трекера без принудительного товарного рейтинга: 12 Sources, 17 Evidence, 21 Claims, 9 Unknowns, 0 Options; анализ архитектур, подсистем, потоков, расчётов и неизвестных | DONE (research, PARTIAL) 2026-11-30: `EH-LIVE-002`; PRELIMINARY, без физических измерений |
| 3 | Узкий analysis-контракт | Поддержать чистый analysis без фальшивых options/currency/TCO и сохранить action-гейты | DONE 2026-11-30, commit `cb7db4d…`: `P2_ENGINEERING_ANALYSIS`, R2/E2 electronics/radio; 7 targeted tests, 97 total tests по отчёту кодера |
| 4 | Третий qualifying cross-domain reference-first кейс — EH-LIVE-004 | Ограниченная reference-first визуальная локализация выполнена по публичному кейсу. Повторная независимая проверка исправленного пакета 04.12.2026: `EH-TASK-001 = ACCEPTED` только для archive correction/integrity; целостность подтверждена. Физические unknowns не разрешены, эксперимент не выполнялся; это не Stage 4 pass | **NOT_QUALIFIED**; архивная correction/integrity `ACCEPTED`, содержательная приёмка и Stage 4 остаются NOT_QUALIFIED; bounded capability не засчитывать как завершение Stage 4
| 5 | Синтез предварительного общего ядра и профильных границ | Сопоставить результаты разных доменов только после квалификации EH-LIVE-004, закрытия содержательных блокеров и отдельного решения владельца. EH-LIVE-003 оставить дополнительной electronics-build трассой. Не объявлять универсальность после трёх кейсов. Этот формальный этап не должен останавливать живые задачи и улучшения уже поддерживаемых профилей | **PENDING / BLOCKED BY EH-LIVE-004 QUALIFICATION + OWNER GATE**
| 6 | Сквозная целостность связей (`EH-TASK-003`) | Строгий контракт Coverage ↔ Claim ↔ Evidence ↔ Source и синхронизация canonical Unknowns ↔ report для schema 2.2; воспроизвести реальные EH-LIVE-004 дефекты регрессией; сохранить прежнее поведение 2.0/2.1 | **CODE_DONE 05.12** — commits `46431eb`, merge `5101c89`; Validator 2.5.0; suite 162 теста OK |
| 7 | Новый пользовательский first-pass прогон (`EH-AUDIO-002`) | После исправления валидатора продолжить исследование радио и цифрового плеера в новом архиве, не переписывая EH-AUDIO-001. Выдать широкий полезный первый отчёт со статусами, причинами непроверенности, покрытием и конкретными способами дальнейшей проверки | NEXT после EH-TASK-003; live result обязателен |
| 8 | Доступ к портфелю и контексту пользователя | На нескольких живых задачах проверить полезность read-only сопоставления с репозиториями/документами/заметками; недоступное фиксировать как `unavailable/not_assessed`; без отдельной большой базы памяти | PENDING |
| 9 | Offline bundle и release Skill 1.8.0 | Пересобрать offline bundle из одного commit, проверить состав, manifest SHA-256 и установку; обновить после принятия нового Skill | PENDING; release не заменяет практические проверки |
| 10 | География, валюты, модель-независимая оценка и новые профили | Расширять после нескольких реальных задач и по подтверждённым требованиям; не переносить P2/UAH/TCO в универсальное ядро | PENDING |

**Следующая точка входа — живой EH-AUDIO-002.** Кодовая часть EH-TASK-003 сдана (`46431eb`, merge `5101c89`); валидатор 2.5.0 работает, результаты старых schema 2.0/2.1 не изменились по существу. Теперь — продолжение двух аудионаправлений с новым архивом и максимально полным первым отчётом. Исходный EH-AUDIO-001 остаётся read-only.

Отдельно архитектору на решение: `EH-PILOT-001-M2` и `EH-CLEAN-E2E-M2` хранят raw HTML, который не совпадает с записанными хэшами (89–167 и 13–3058 байт расхождения). Это не перенос строк, поэтому решать нужно между повторным захватом и явной фиксацией расхождения; валидатор такие архивы корректно блокирует.

`EH-GAP-002` и `EH-GAP-007` пока не превращать в параллельные проекты. `EH-GAP-005` относится к формальной квалификации Stage 4/5 и не блокирует живые прогоны.


Третий qualifying cross-domain кейс теперь EH-LIVE-004. Разрешено брать реальный публично задокументированный случай, если владелец явно выбрал его как задачу для Framework; нельзя притворяться, что это личный объект владельца или что выполнен физический осмотр оригинального предмета. Reference-first означает изучение оригинальных фото/видео/чертежей/измерений, доступных в первоисточнике, с явным отделением наблюдения от интерпретации. Физические свойства, которые нельзя установить по исходному референсу, остаются UNKNOWN; план измерения не считается измерением. Не задавать фиксированное число гипотез или вариантов. «Инженерная фантазия» означает поиск альтернатив по релевантным независимым осям, перенос принципов из соседних доменов, рассмотрение анти-решения и falsifier для критических идей — не свободный брейншторм и не комбинаторный каталог модулей. Stage 5 разрешён только после квалифицированного результата EH-LIVE-004; три пилота не доказывают универсальность для всех доменов. Это ограничение касается формального синтеза общего ядра и заявления универсальности, но не запрещает живые прогоны, выдачу полезных частичных результатов и исправление подтверждённых дефектов на уже поддерживаемых профилях.

## 6. Обязательная точка входа для любого нового агента

Перед изменением чего-либо:

1. Получить актуальные branch и HEAD; убедиться, что работа идёт в ожидаемой ветке и нет чужих незакоммиченных изменений.
2. Прочитать этот ROADMAP.md, затем ARCHITECTURE.md, обязательный [ARCHITECTURE-STEWARD.md](ARCHITECTURE-STEWARD.md), [ARCHITECTURE-GAP-REGISTER.md](ARCHITECTURE-GAP-REGISTER.md), назначенный task-файл и нужные записи RESEARCH-BASE.md. Не восстанавливать замысел по старой переписке.
3. Проверить текущие файлы, код и ссылки в репозитории. Записи в этой карте — навигация, а не замена проверки актуального состояния.
4. В каждом существенном архитектурном ревью действовать не только как проверяющий отчёта Кодера: сверить целевую архитектуру с фактическим продуктом, выявить непроверенные или отсутствующие способности и при необходимости провести внешнее исследование GitHub, документации, стандартов, научных и инженерных сообществ; искать зрелые reuse/adapt решения.
5. Внешние находки оценивать по реальному коду, тестам, версии, поддержке, лицензии, безопасности, совместимости и цене сопровождения. Сохранять точные источники и предлагать минимальную интеграцию; не копировать код с неизвестной лицензией и не раздувать общее ядро доменными функциями.
6. Взять следующее направление из §5 или согласованную владельцем задачу. Не запускать параллельный архитектурный пересмотр без нового доказательства; целевой внешний поиск при подтверждённом пробеле не считается несвязанным scope.
7. По окончании обновить эту карту: commit/branch, изменённые пути, реальные тестовые команды и результат, живые проверки отдельно, оставшиеся дефекты, один следующий шаг.

### Постоянная роль архитектора и внешнее исследование

Независимый архитектор/аудитор отвечает за стратегическую целостность самого Framework, а не только за приёмку работы Кодера. Он обязан искать неочевидные архитектурные пробелы, при необходимости самостоятельно изучать внешние GitHub-проекты, Issues/Discussions, исходный код, тесты, техническую документацию, стандарты, исследования и профильные сообщества. Приоритет — повторно использовать зрелые решения (reuse/adapt/extract), а не создавать собственную инфраструктуру без необходимости. Любая интеграция требует проверки лицензии, версии, безопасности, совместимости, поддержки и пользовательской ценности.

Новый агент обязан прочитать [ARCHITECTURE-STEWARD.md](ARCHITECTURE-STEWARD.md) и продолжать эту роль после смены сессии/модели. Результаты внешнего исследования записывать в RESEARCH-BASE.md или тематическую заметку; принятое целевое правило — в ARCHITECTURE.md; реализационную задачу и статус — в ROADMAP.md. Не объявлять универсальность до междоменной проверки и не смешивать общее ядро с доменными инструментами.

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
- Новая информация из реальной задачи и внешнего исследования сначала фиксируется с происхождением и ограничениями; затем оценивается: это дефект реализации, пробел архитектуры, ограничение модели, качество источника или ошибка методики.
- Первый пользовательский результат не откладывается до закрытия всех Unknowns: релевантные находки сохраняются со статусами, причинами непроверенности, охватом исследования и реальными следующими проверками; достаточность решения/действия остаётся отдельным вопросом.
- Принятое изменение целевого поведения отражается в ARCHITECTURE.md; постоянный процесс архитектурного надзора описан в ARCHITECTURE-STEWARD.md; новая работа по реализации и её статус — здесь; первичные внешние источники и исследовательские выводы — в RESEARCH-BASE.md.
- Каждый существенный пробел, решение и task получает стабильный ID в ARCHITECTURE-GAP-REGISTER.md. Перед заданием Кодеру проверить отсутствие дубля; закрытие требует diff и независимых доказательств.
- Не переписывать историю пилотов: новые прогоны получают новые ID и записи.
- Не менять статус на DONE, если проверка была только описана, но не выполнена.

---
