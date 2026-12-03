# RESEARCH-BASE — база исследований и референсов Engineering-Hanter

**Версия:** 1.3 — единый каталог первичных источников, исследования EH-LIVE-004 и method limits quantitative criteria.  
**Статус:** действующий индекс; пополняется постоянно, исходные отчёты и артефакты не заменяет.  
**Обновлено:** 3 декабря 2026 года.  
**Назначение:** дать любому следующему агенту точку входа во всё, что уже изучалось, какие источники использовались, какие выводы делались и где лежат первичные подтверждения.

**Связанные документы:** [ARCHITECTURE.md](ARCHITECTURE.md) — что строим; [ROADMAP.md](ROADMAP.md) — где находимся и что делать дальше; [BRIEF-AND-INTERVIEW-SPEC.md](BRIEF-AND-INTERVIEW-SPEC.md) — подробный поведенческий контракт.

---

## 1. Правила ведения исследовательской базы

1. **Сначала первоисточник.** Для внешнего проекта или технологии сохранять прямую ссылку на репозиторий, документацию, статью или официальный стандарт. Для GitHub по возможности фиксировать branch/tag, commit SHA и конкретный путь файла, а не только ссылку на изменяемый main.
2. **Сырой материал не подменяется пересказом.** Сохранять исходную ссылку, дату доступа, версию/commit, blob SHA или SHA-256 локального снимка, если он реально получен. Не придумывать хеши и не писать, что содержимое сохранено, если имеется только ссылка.
3. **Факт, интерпретация и рекомендация разделены.** Отдельно записывать, что непосредственно подтверждается источником, что является нашим выводом и что предлагается применить в Engineering-Hanter.
4. **Ограничения обязательны.** Фиксировать, что именно проверено: документация, код, лицензия, тесты, CI, живой запуск, бенчмарк. Наличие теста не означает успешное выполнение; чтение README не означает подтверждение поведения.
5. **Не копировать лишнее.** Не сохранять большие фрагменты чужого кода или текстов без необходимости и прав. Достаточно точных ссылок, метаданных, коротких выдержек, собственных заметок и разрешённых артефактов.
6. **Историю не затирать.** Если источник изменился или мы повторно его исследовали, добавлять новую дату/версию/запись, а не переписывать прежний вывод так, будто он был известен раньше.
7. **Каждое исследование связано с архитектурой или дорожной картой.** Указывать, на какой вопрос оно отвечает, к какому архитектурному разделу относится и какое решение/следующий шаг может изменить.
8. **Исследовательский статус не равен статусу реализации.** Изученный механизм не считается реализованным; архитектурное решение не считается проверенным на живом прогоне.

### Статусы материалов

- **NEW** — источник добавлен, ещё не изучен.
- **IN REVIEW** — идёт чтение/проверка.
- **ANALYZED** — материал прочитан, выводы записаны, но поведение не проверялось.
- **VERIFIED** — ключевое утверждение подтверждено кодом/тестом/запуском с описанным методом.
- **PARTIAL** — проверена только часть или есть существенные ограничения.
- **STALE** — источник/сведения требуют повторной проверки из-за времени или изменений.
- **REJECTED** — механизм изучен, но не подходит; причина остаётся в записи.

## 2. Внутренние исследовательские материалы

| ID | Материал | Что содержит | Статус и ограничения |
|---|---|---|---|
| RB-001 | [README.md — первоначальное исследовательское досье](README.md) | Карта GitHub-аналогов, подробные заметки по проектам, первоначальные принципы, нерешённые вопросы, ссылки и blob SHA, уроки пилотного сравнения маячка | ANALYZED; исторический срез 28–29.11.2026, выводы требуют актуализации перед повторным использованием |
| RB-002 | [AUTOPILOT-ANALYSIS.md](AUTOPILOT-ANALYSIS.md) | Статический анализ Autopilot 2.2.3: reusable-кандидаты, программно-специфичные механизмы, архитектура runtime, trust/finish, расхождения | PARTIAL; статический анализ не равен полному живому аудиту |
| RB-003 | [CONSILIUM-ROUND-01-REVIEW.md](CONSILIUM-ROUND-01-REVIEW.md) | Независимое ревью Architecture v0.1 и анализа Autopilot; факты F1–F8, исправления прежних выводов, тестовый запуск в изолированной копии, минимальная точка адаптации | PARTIAL; выводы и границы описаны в самом отчёте; не является утверждённой архитектурой |
| RB-004 | [SCENARIO-FIT-ROUND-01.md](SCENARIO-FIT-ROUND-01.md) | Проверка архитектуры на классах задач, девять экспериментов с валидатором, ошибки ложного PASS и корректировки | ANALYZED/PARTIAL; девять validator experiments не являются девятью живыми прогонами агента |
| RB-005 | [PRIOR-ART-HUMAN-INTERACTION.md](PRIOR-ART-HUMAN-INTERACTION.md) | Исследование prior art по Brief, human interaction, decision rights, provenance, questions, readiness, change impact, pause/resume | ANALYZED; в документе отмечено, что код/документация читались статически, тесты и бенчмарки не запускались |
| RB-006 | [BRIEF-AND-INTERVIEW-SPEC.md](BRIEF-AND-INTERVIEW-SPEC.md) | Нормативный Implementation Spec редакции 5 для протокола взаимодействия; подробные структуры и сценарии | TARGET / implementation contract; не отчёт об исследовании и не доказательство реализации |
| RB-007 | [ARCHITECTURE-V1-PROPOSAL.md — архивная редакция](ARCHITECTURE-V1-PROPOSAL.md) | Историческая редакция архитектуры v1 до переноса в единый ARCHITECTURE.md | ARCHIVE; использовать только для трассировки истории, не как текущий источник истины |
| RB-008 | [pilots/EH-PILOT-001](../../pilots/EH-PILOT-001/README.md) | Первый вертикальный P2-пилот, артефакты исследования и предварительная рекомендация | PARTIAL; не доказывает универсальность Framework |
| RB-009 | [pilots/EH-CLEAN-E2E](../../pilots/EH-CLEAN-E2E/README.md) | Делегированный clean-session P2-архив: источники, Evidence, Claims, Unknowns, Options, Decision и Validation report | PARTIAL; structural PASS не равен decision-ready; fresh-context review отсутствовал |
| RB-010 | [SKILL.md — текущая реализация Skill](../../skills/engineer-hunter/SKILL.md) | Исполняемые инструкции текущего P2-среза и общие исследовательские правила | FACT только для указанной ветки/версии; поведение подтверждается прогонами отдельно |
| RB-011 | [scripts/protocol_v2.py — валидатор P2](../../skills/engineer-hunter/scripts/protocol_v2.py) | Детерминированные структурные/семантические проверки текущего узкого профиля | FACT по коду на ветке; не является универсальной архитектурной схемой |
| RB-012 | [scripts/owner_input.py](../../skills/engineer-hunter/scripts/owner_input.py) | Запись и применение дополнительных пользовательских входов; поддерживает schema 2.0 и 2.1 | FACT по коду на ветке; ограничения должны сверяться с актуальным кодом |
| RB-013 | [pilots/EH-LIVE-001](../../pilots/EH-LIVE-001/README.md) | Post-fix live P2 run: операторский бриф, 4 реальных источника, lower-bound TCO, PRELIMINARY-решение; внутренний fresh-context review Qwen 3.8 Flash | PARTIAL; не реальный покупатель, нет checkout/измерений; C-010 отклонён по OutOfStock, review не внешний |
| RB-014 | [Разбор EH-LIVE-001: наличие и качество выбора](../../pilots/EH-LIVE-001.md) | Практический разбор расхождения между ценовым лидерством, наличием, purchase readiness и смыслом `leading_option_id`/`action` | ANALYZED; основан на одном операторском P2-прогоне и внутреннем reviewer-pass, не на независимом внешнем аудите; в исходном архиве нет отдельного timestamped raw-response artifact/HTTP header, это исправлено только в M2 |
| RB-015 | [pilots/EH-LIVE-001-M2](../../pilots/EH-LIVE-001-M2/README.md) | Миграционная ревизия EH-LIVE-001: раздельные C-030/C-032 (Q7 identity/price vs OutOfStock), C-033 (H40 InStock), `price_leader_option_id=O-001`, `leading_option_id=O-002`, schema 2.1 `purchase_readiness`; 7 Sources, 7 Evidence, 12 Claims, 5 Unknowns, 3 Options | PARTIAL; structural PASS, errors `[]`, Decision PRELIMINARY. Fresh-context внутренний reviewer подтвердил C-030/C-032/C-033 и DECISION; C-031 остаётся historical/PARTIALLY_VERIFIED; это не внешняя экспертиза, не buyer и не checkout |
| RB-016 | [EH-LIVE-001-M2 execution/review](../../pilots/EH-LIVE-001-M2/reviews/M2-REVIEW.md) и [commit be4eeb3](https://github.com/GullakTim/engineer-hunter/commit/be4eeb3f678b1922ec8d95dbef540b1fba047223) | Реализация schema 2.1: `price_leader_option_id`, `purchase_readiness`, проверки OutOfStock/unknown/stale/mandatory requirements, шесть регрессий; исходные проверки 90/90 тестов, `py_compile`, markdown links и offline bundle указаны в отчёте кодера | PARTIAL / ARCHIVE FINALIZATION CLOSED 2026-11-30: повторно проверены 40/40 файлов каталога и ZIP, 38 manifest artifacts, 0 mismatches; пересборка не потребовалась. ZIP SHA-256 `487c43ec00b88fd94fc0be20f6fddbd1f9cc0863d415a48581da1ce678f316a9`, sidecar совпадает. Исторические conclusion и original `EH-LIVE-001` не менялись. Решение остаётся PRELIMINARY/PARTIAL; fresh-context review внутренний, не внешний эксперт, не покупатель и не checkout |
| RB-017 | [EH-LIVE-002 — инженерный анализ GPS/LoRa/GSM-трекера](../../pilots/EH-LIVE-002/README.md), [report](../../pilots/EH-LIVE-002/report.md), [implementation commit cb7db4d](https://github.com/GullakTim/engineer-hunter/commit/cb7db4d9682c9970ec307630c2b5bdd1e4da7c9a) | Первый чистый idea-first analysis-срез: 12 Sources, 17 Evidence, 21 Claims, 9 Unknowns, 0 Options; архитектуры, подсистемы, signal/data/energy flows, сценарные расчёты и план испытаний. Профиль `P2_ENGINEERING_ANALYSIS`, schema 2.1, Skill 1.6.0, validator 2.3.0 | PARTIAL / PRELIMINARY: structural PASS, gate PARTIAL, 8 PASS / 3 PARTIAL; internal fresh-context review. Нет физических измерений, цены, teardown/patent search, field test и country-specific regulatory determination. ZIP SHA-256 `1c3e535b316cc20dca42e048e3844283180fa9b3e66c63a206669cce13106fc6`; старые модели/цены не перенесены как текущие факты |
| RB-018 | [EH-AUDIO-001 — radio receiver vs digital audio player](../../pilots/EH-AUDIO-001/README.md), [report](../../pilots/EH-AUDIO-001/report.md) | Первый live action-mode pilot с двумя параллельными целями, 21 Sources, 32 Evidence, 33 Claims, 13 Unknowns, 12 Options; Buy/Build/Hybrid, itemized digital-player BOM and Ukrainian-market price snapshots. Skill 1.6.1, validator 2.3.1 | PARTIAL / PENDING: structural PASS, decision PENDING, action blocked; owner has not answered radio-vs-player fork. Full video/cloud retrieval, formal claim review and physical prototype tests remain incomplete |
| RB-018 | [PRIOR-ART-HUMAN-INTERACTION.md §10 — точечная повторная сверка 30.11.2026](PRIOR-ART-HUMAN-INTERACTION.md) | Актуальные GitHub README/architecture/model/roadmap Requivo; decision-rights/coordination/evaluation HACS; README CoAutoResearch, AgentFEM, RDA, System2 и Agentic Engineering Framework; официальные checkpoint/interrupt docs LangGraph | ANALYZED / STATIC: уточнено, какие механизмы уже существуют и что можно повторно использовать. Клоны, тесты, CI и бенчмарки не запускались; это не интеграция и не доказательство поведения EH. Requivo — сильный референс typed state/provenance/readiness/impact; HACS — decision rights/evaluation; CoAutoResearch — long-running research interaction; AgentFEM — domain-specific deterministic tools; LangGraph — optional runtime |

## 3. Внешние проекты и технические референсы

Ссылки ниже — точки возврата к первичным внешним материалам. Подробные проверенные пути, blob SHA, наблюдения и ограничения по части источников уже записаны в README.md §2–3, §8 и PRIOR-ART-HUMAN-INTERACTION.md. Ссылки на main/master изменяемы; перед реализацией нужно проверить текущую версию и зафиксировать новый commit/tag.

### 3.1. Оркестрация, инженерные workflow и доказательный контроль

| ID | Источник | Что исследовали |
|---|---|---|
| REF-001 | [Agentic Engineering Framework](https://github.com/davidYichengWei/agentic-engineering-framework) | Уточнение требований, переход от свободного запроса к spec, последовательные workflow и накопление артефактов |
| REF-002 | [System2](https://github.com/DeliberateCode/System2) | Quality gates, отдельные документы контекста/требований/дизайна/задач |
| REF-003 | [AgEnFK](https://github.com/cglab-public/agenfk) | Приём обычного запроса, классификация масштаба и workflow AI coding agents |
| REF-004 | [RDA Framework](https://github.com/abda-dc/rda-framework) | Evidence governance, coverage, machine-checkable citations, unknown register и adversarial verification |
| REF-005 | [Investigate Codebase](https://github.com/Data-System-School/agent-skills/tree/main/investigate-codebase) | Проверяемые исследовательские вопросы, evidence ledger, поиск опровержений и progressive disclosure |
| REF-006 | [AgentFEM](https://github.com/haoming-luo/agentfem) | Предметная инженерная модель для FEM-анализа, материалов, нагрузок и воспроизводимости |
| REF-007 | [Awesome AI Engineering Agents](https://github.com/whut09/Awesome-AI-Engineering-Agents) | Каталог инструментов физической инженерии: CAD/CAE/EDA, PCB, оптика, конструкционный анализ, FPGA |
| REF-008 | [Awesome Agent Engineering](https://github.com/Lxcardoza993/AAE) | Вспомогательная карта evaluation, harness, memory, observability и tooling; подробный анализ в первичном досье не завершён |

### 3.2. Brief, требования, взаимодействие человека и агента

| ID | Источник | Что исследовали |
|---|---|---|
| REF-009 | [Requivo](https://github.com/jbkkz/requivo) | Типизированные требования, provenance, readiness, ценность вопроса, зависимости и impact |
| REF-010 | [OntoAgent](https://github.com/jdm4pku/OntoAgent) | Агентное извлечение и организация требований |
| REF-011 | [ReqElicitBench](https://github.com/jdm4pku/ReqElicitBench) | Среда и оценка elicitation требований |
| REF-012 | [HACS Framework](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework) | Совместная работа человека и агента, decision rights, gate requests |
| REF-013 | [agent-skills interview](https://github.com/mthines/agent-skills/tree/main/skills/analysis/interview) | Классификация blocking/advisory/spike и ограничение интервью |
| REF-014 | [CoAutoResearch](https://github.com/YihongT/CoAutoResearch) | Blocking/non-blocking human tasks, продолжение работы и intervention protocol |
| REF-015 | [LangGraph](https://github.com/langchain-ai/langgraph) | Состояние, пауза, возобновление и прерывания; не принято автоматически как runtime |
| REF-016 | [AutoGen](https://github.com/microsoft/autogen) | Human-in-the-loop и proxy-agent patterns |
| REF-017 | [ClarifyCodeBench](https://github.com/fangz-cs/ClarifyCodeBench) | Таксономия и метрики уточнения неоднозначных запросов |
| REF-018 | [AREAs-Lab](https://github.com/cpengshan/AREAs-Lab) | Исследовательские механизмы уточнения и оценки |
| REF-019 | [ReqSeq](https://github.com/ThomasBirkmaier/ReqSeq) | Структурирование последовательных требований и рабочих инструкций |
| REF-020 | [SAGE](https://github.com/Sumanharapanahalli/SAGE) | Change control и хранение предложений |
| REF-021 | [ReqBrain](https://github.com/kasrahabib/ReqBrain) | Альтернативный подход к requirements knowledge |
| REF-022 | [ClarifyGPT](https://github.com/ClarifyGPT/ClarifyGPT) | Уточнение и нормализация исходного запроса |

### 3.3. Стандарты и методики требований

| ID | Источник | Применение |
|---|---|---|
| REF-023 | [ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html) | Инженерия требований и спецификация требований к системам и ПО |
| REF-024 | [INCOSE Guide to Writing Requirements](https://www.incose.org/wp-content/uploads/legacy/working-groups/requirements-wg/guidetowritingrequirements/incose_rwg_gtwr_v4_summary_sheet.pdf) | Формулировка проверяемых требований |
| REF-025 | [EARS](https://alistairmavin.com/ears/) | Шаблоны формулирования требований |
| REF-026 | [Volere Requirements Specification Template](https://www.volere.org/templates/volere-requirements-specification-template/) | Структура требований и specification |
| REF-027 | [OMG ReqIF 1.2](https://www.omg.org/spec/ReqIF/1.2/) | Обмен структурированными требованиями |

### 3.4. Материалы, screw withdrawal и мебельные петли — EH-LIVE-004

| ID | Источник | Что подтверждено при чтении | Ограничения и статус |
|---|---|---|---|
| REF-028 | [Sydor et al., Comparative analysis of screw withdrawal resistance in Scots pine and particleboard subjected to cyclic assembly and disassembly (2026)](https://link.springer.com/article/10.1007/s00107-026-02515-0) | Полный текст Springer открыт 03.12.2026. 180 образцов, факторный дизайн 2×2×3, 12 серий, n=15/группу; сосна и P2 particleboard номинально 18 мм; Confirmat 7 мм в 5 мм pilot hole с 40 мм engagement и универсальный винт 3 мм без pilot hole с 27 мм engagement; 0/1/5 циклов; вытягивание 5 мм/мин, preload 5 N. Установка выполнялась с ограничителем момента 5 N·m. Для сосны крепёж ставился параллельно волокнам; для ДСП — в узкую кромку. Результаты деградации зависели от материала и типа винта; для испытанной P2 ДСП статистически значимого падения SWR до 5 циклов не обнаружено | ANALYZED / PARTIAL для EH-LIVE-004. Это не тест на мебельной петле, не испытание восстановленных отверстий и не лицевое крепление монтажной пластины; силы нельзя переносить как design values. Не путать preload 5 N с монтажным моментом 5 N·m |
| REF-029 | [DIN EN 320:2011 — DIN Media](https://www.dinmedia.de/en/standard/din-en-320/140892028) | Официальная карточка стандарта указывает осевое вырывание заданного винта из пласти/кромки; кромочный тест предусмотрен для плит толщиной от 15 мм. Карточка указывает стандарт как CURRENT на момент доступа | PARTIAL: официальная карточка/область проверена, полный текст стандарта не получен. Метод испытания не является несущей способностью отремонтированного мебельного соединения |
| REF-030 | [SS-EN 15570:2008 — Swedish Institute for Standards](https://www.sis.se/en/produkter/construction-materials-and-building/building-accessories/ssen155702008/) | SIS указывает статус Valid. Область включает вертикально-осевые мебельные петли и детали крепления, включая монтажные пластины и винты; испытания ведутся в заданной раме; результат служит guide для мебели и применим к испытанной модели/репрезентативной конструкции | PARTIAL: scope и ограничения прочитаны; полный Annex B (loads and cycles) не получен. Не заявлять compliance по сокращённому эксперименту EH-LIVE-004 |
| REF-031 | [AMK Technical Bulletin 003, Edition 09/2022](https://www.amk.de/wp-content/uploads/2024/09/AMK-Technical-Bulletin-003_2022-09-EN.pdf) | Полный 4-страничный бюллетень открыт. Раздел 1 прямо ограничивает SWR-показатели проверкой качества новых плит в состоянии поставки; значения не используются для расчёта несущей способности соединений/креплений. Для P2/MDF приведены отдельные surface и narrow-surface пороги; тест DIN EN 320, отдельные новые винты для каждой вытяжки | ANALYZED. Отраслевой добровольный bulletin, не норма для ремонта петли и не design capacity старого повреждённого соединения |
| REF-032 | [PanelGuide Version 4.1 (2018), §4.5.4, Table 4.7](https://wpif.org.uk/uploads/panelguide-v4_1/PanelGuide_2018_press.pdf) | Проверен оригинальный PDF. Table 4.7 явно относится к fixings in panel face. Перед таблицей сказано следовать рекомендациям изготовителя; значения зависят от типа крепежа и толщины панели; если значение таблицы меньше 3d, применять 3d | ANALYZED / PARTIAL. Это руководство по креплению в пласть панели в строительном/панельном контексте, не универсальный критерий ремонта мебельной петли и не правило для edge fixing |
| REF-033 | [European Panel Federation — MDF screwing guidance](https://mdf-info.eu/using-mdf/fixing/screwing) | Для MDF описаны зависимость положения винта от толщины панели и размера винта; общие face distances 12 мм от края/25 мм от угла; edge screws — не ближе 70 мм к углам; pilot hole — 85–95% core diameter и не менее 1 мм глубже ожидаемой глубины заделки | ANALYZED / PARTIAL. Общая рекомендация по MDF, не универсальная ремонтная норма и не применима к неизвестному материалу на фото |
| REF-034 | [iFixit Guide 147528 PDF](https://ifixit-guide-pdfs.s3.amazonaws.com/pdf/ifixit/guide_147528_en.pdf) | Исходный публичный reference EH-LIVE-004 с фотографиями последовательности отказа/ремонта мебельной петли | Использован в пилоте; не является измерительным тестом и не доказывает ресурс анкеров. Архив пилота ожидает независимой проверки |

**Методический вывод для EH-LIVE-004:** исследование REF-028 полезно как prior art о влиянии материала, геометрии винта и повторных сборок на axial withdrawal resistance. Но оно испытывает pine parallel-to-grain и particleboard edge fixing; это не эквивалент лицевого крепления монтажной пластины к боковой панели и не эксперимент на повреждённых/восстановленных отверстиях. Параметры 5 мм/мин и preload 5 N можно обсуждать только как заимствованные параметры одной конкретной установки; 5 N·m — отдельный момент завинчивания, не сила предварительной нагрузки. Полный Annex B EN 15570 остаётся недоступным в этой сессии.

## 4. Исходная база Autopilot и локальная реализация

- [Autopilot 2.2.3 — исходный репозиторий](https://github.com/GullakTim/Autopilot-2.2.3). В AUTOPILOT-ANALYSIS.md зафиксирован анализ среза main, commit a79003bbfbf7f49258c70b27ee816c9df4f8e773 от 27.11.2026. Это статический/частичный аудит с отдельными последующими проверками в Consilium; не считать его автоматическим подтверждением пригодности Autopilot как готового универсального ядра.
- [GullakTim/engineer-hunter](https://github.com/GullakTim/engineer-hunter) — текущий Framework/Skill repository. Для фактов реализации брать ветку и HEAD из ROADMAP.md и проверять актуальное состояние перед изменениями.

## 5. Практические архивы и их доказательная роль

| ID | Артефакт | Что доказывает | Чего не доказывает |
|---|---|---|---|
| RUN-001 | EH-PILOT-001 | Наличие первого P2 вертикального архива и предварительной рекомендации с ограничениями | Не доказывает универсальность, свежую независимую проверку или окончательную корректность решения |
| RUN-002 | EH-CLEAN-E2E | Наличие делегированного чистого прогона с 19 источниками, 19 Evidence, 21 Claims, 6 Unknowns и тремя Options; структурный валидатор завершился PASS | Итоговый gate PARTIAL; решение PRELIMINARY; fresh-context review и полный transcript отсутствуют; качество не является общей оценкой модели или Framework |
| RUN-003 | EH-LIVE-001 | Post-fix live P2 run с реальными страницами Citrus/Roborock/Enko/Xiaomi, 4 sources, 4 Evidence, 8 Claims, 4 Unknowns, 3 Options; structural PASS, gate PARTIAL, Decision PRELIMINARY. Fresh-context review Qwen 3.8 Flash: C-011/C-012/C-013/C-020/C-021 confirmed, C-010 rejected (Citrus OutOfStock) | Операторский бриф, не реальный покупатель; review внутренний, не внешний; нет checkout, измерения шума и цен расходников; Q7 сейчас OutOfStock, рекомендация не доказана окончательно |
| RUN-004 | EH-LIVE-001-M2 | Миграционная ревизия того же run: 7 Sources, 7 Evidence, 12 Claims, 5 Unknowns, 3 Options; Q7 разделён на identity/price (C-030) и current OutOfStock (C-032), H40 current InStock (C-033); `price_leader_option_id=O-001`, `leading_option_id=O-002`, `action.option_id=O-002`; structural PASS, gate PARTIAL, Decision PRELIMINARY; fresh-context internal review DeepSeek V4.1 Flash подтвердил C-030/C-032/C-033 и DECISION, C-031 оставлен historical/partial | Не новый живой прогон, не реальный buyer, нет checkout/бронирования, домашнего шума, расходников, ремонта и проверки украинского сервиса H40 (U-005); Q7 нельзя купить в этом снимке; H40 не объявлен окончательным победителем. Исходный EH-LIVE-001 не переписан; его schema 2.0 остаётся legacy-срезом, а не доказательством исправленного поведения |
| RUN-005 | EH-LIVE-004 — reference-first mechanical hinge repair case | По сводке Кодера от 03.12.2026: 9 Sources, 31 Evidence, 35 Claims, 14 Unknowns, 8 Options, 26 review files; structural PASS, final PARTIAL, Decision PRELIMINARY, action blocked, D0, no chosen option. Итоговый отчёт заявляет 0 VERIFIED, 40 PARTIALLY_VERIFIED, 3 UNVERIFIED; same-agent adversarial second pass не является независимым review. Заявленный ZIP SHA-256 `B85E78D384DEB9095E5F3D6711BF2A7884E204DCEAA63769F08AE98942EEB56B`, CRC OK, 107 SHA256SUMS entries, 0 mismatches | OWNER/CODER-REPORTED; пакет не был предоставлен для byte-level проверки в этой сессии. Baseline payload отсутствует, DIFF.patch — структурированный SHA/content diff, не byte-exact. Stage 4 заявлен как NOT_QUALIFIED: физические unknowns не разрешены, физического эксперимента и fresh-context/external review нет. Бounded reference-first visual localization не доказывает прочность/ресурс и не закрывает Stage 4 |

Для каждого нового живого прогона создавать отдельный архив/ID. Внутри сохранять raw user input, полный ход действий, первичные источники, метаданные модели/провайдера, инструменты и ограничения среды, ошибки, результат валидации и финальную оценку. Не переписывать старые архивы новым результатом.

## 6. Формат добавления нового референса или исследования

Каждая новая запись должна содержать минимум:

| Поле | Что записывать |
|---|---|
| ID | Уникальный REF/RB/RUN ID; никогда не переиспользовать |
| Название и тип | Проект, библиотека, стандарт, статья, отчёт, live run, кодовый модуль |
| Первичный locator | Прямая ссылка и конкретный файл/раздел; для локального материала — путь |
| Версия | Commit/tag/release или дата среза; если неизвестно — так и указать |
| Дата доступа/прогона | Реальная дата, не дата публикации |
| Метод | Документация, статическое чтение кода, запуск теста, live run, измерение, независимый review |
| Наблюдение | Что действительно увидели/получили |
| Вывод | Что это может дать Engineering-Hanter и почему |
| Ограничения | Что не проверено, контекст и границы применимости |
| Статус | NEW / IN REVIEW / ANALYZED / VERIFIED / PARTIAL / STALE / REJECTED |
| Связи | Раздел ARCHITECTURE.md, пункт ROADMAP.md, связанное исследование/пилот |

Не добавлять источник в список «проверенных» только потому, что открыли его README. Не менять статус ANALYZED на VERIFIED без описанной проверки.

## 7. Что делать следующему агенту с этой базой

1. Сначала открыть этот файл и выбрать связанные с текущей задачей материалы.
2. Проверить, не устарели ли ссылки, commit/tag, цена, лицензия или документация.
3. Открыть первоисточник и подтвердить, что он действительно поддерживает нужное утверждение.
4. Прочитать ограничения в связанном исследовательском отчёте.
5. Если найден новый механизм, сохранить источник и анализ здесь, затем предложить архитектурное изменение только при наличии практической пользы.
6. Если реальный прогон опроверг прежний вывод, не удалять старую запись: добавить новый факт и обновить текущий статус с датой.

---

**Главное правило:** RESEARCH-BASE хранит, откуда мы взяли идею и что именно исследовали; ARCHITECTURE фиксирует, каким мы решили строить Framework; ROADMAP показывает, что действительно реализовано и откуда следующий агент продолжает работу.
