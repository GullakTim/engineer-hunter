# Prior Art: Human Interaction and Brief Protocol

> Исследование prior art для Engineering-Hanter. Это **не** спецификация, **не** архитектурное решение и **не** реализация.
> Первоначальный срез: 27.11.2026. Точечная повторная сверка GitHub-документации и выбранных файлов: 30.11.2026. Проверка статическая: локальные клоны, тесты и бенчмарки в рамках повторной сверки не запускались.
> Цель: понять, какие механизмы приёма запроса, формирования Brief, выбора вопросов, провенанса, достаточности, изменения решений и паузы/возобновления уже существуют, и что из них не нужно изобретать заново.

## 0. Как читать этот документ

### 0.1. Маркеры доказательности

| Маркер | Значение |
|---|---|
| `[К]` | Подтверждено чтением реализации: код, схема, конфиг, prompt/skill, шаблон или тест. |
| `[Д]` | Подтверждено только документацией: README, AGENTS/CLAUDE, docs, официальная страница или публикация. Код не проверялся. |
| `[Т]` | В репозитории есть тесты или CI, но они **не запускались** в этом обзоре. Наличие теста не равно его прохождению. |
| `[П]` | Результат бенчмарка или статьи, а не проверенное поведение продукта. |

Отдельно различаются:

- **заявленная зрелость** (README, classifier, paper);
- **фактическая зрелость** (история коммитов, теги, тесты, CI, лицензия, живые примеры);
- **применимость** (можно ли перенести механизм на физические изделия, электронику, материалы, процессы).

### 0.2. Что проверялось и чего в обзоре нет

Проверялись обязательные репозитории: Requivo, OntoAgent, ReqElicitBench, HACS Framework, agent-skills/interview, CoAutoResearch, LangGraph, AutoGen. Дополнительно просмотрены ClarifyCodeBench, AREAs-Lab, ReqSeq, SAGE, ReqBrain, ClarifyGPT, локальный skill `discovery-interview` и профильные стандарты (ISO/IEC/IEEE 29148, INCOSE GfWR, EARS, Volere, REQIF).

Не проверялись: запуск тестов, live-вызовы моделей, бенчмарки, стоимость реального прохода, поведение с настоящими инженерами. Поэтому документ отвечает на вопрос «что и как реализовано», а не «что доказано в эксплуатации».

Внутренние пути в карточках даны относительно корня соответствующего репозитория. У CoAuto ключевые файлы лежат в `templates/default/`; в тексте это иногда сокращено, полные ссылки — в 9.1.

### 0.3. Главный вывод

1. **Ни один просмотренный проект не решает задачу универсального инженерного Brief.** Все сильные реализации — либо software-requirements, либо research-workflow, либо runtime для паузы/возобновления.
2. **Requivo — ближайший к нужному полный продукт.** Он даёт типизированные слоты, провенанс, уверенность, ценность вопроса, лимит вопросов, readiness-гейт, граф влияния изменений и версионирование. Это самая богатая часть prior art. `[К]`
3. **agent-skills/interview — лучшая минимальная дисциплина вопросов.** Классификация `blocking` / `advisory` / `spike`, один батч до четырёх вопросов, максимум два раунда, verdict `ready-with-assumptions`. `[К]`
4. **CoAutoResearch — лучший пример разделения blocking и non-blocking человеческих задач.** Один конкретный вопрос, `can_continue_meanwhile=false`, приоритет состояний и отдельный реестр неблокирующих задач. `[К]`
5. **HACS — лучший пример прав решений и содержательного гейта.** Tier 0/1/2, обязательные альтернативы, возражения, обратимость и явное одобрение. `[К]`
6. **LangGraph и AutoGen — runtime, а не протокол Brief.** LangGraph даёт durable interrupt/checkpoint; AutoGen архивирован и не даёт durable-ввода. `[К]`
7. **Бенчмарки (ClarifyCodeBench, ReqElicitBench, AREAs-Lab) измеряют только software/data-задачи.** Ни один не проверяет инженерные вопросы: единицы, допуски, материалы, испытания, поставщиков. `[П]`
8. **Стандарты дают словарь качества требований, но не интерактивный протокол.** ISO 29148, INCOSE GfWR, EARS, Volere и REQIF полезны как грамматика результата, а не как алгоритм интервью. `[Д]`
9. **В Architecture v1 уже есть `brief.json`, `owner_inputs[]`, `waiting_for_user` и второй раунд по trigger.** Новый протокол не должен создавать параллельный runtime; он должен уточнить семантику этих полей. `[Д]`
10. **Главные реальные пробелы:** мультимодальный вход, инженерные поля и единицы, смысловые противоречия, влияние ответа на инженерные выводы и стоимость, таксономия «владелец vs агент vs испытание», инженерный бенчмарк. `[К]`

## 1. Карточки проектов

Карточки короткие: тип, зрелость, вход, Brief, провенанс, вопросы, достаточность, хранение, влияние, пауза/возобновление, что проверено. Детали и точные ссылки — в разделе 2 и в разделе 9.

### 1.1. Requivo — полноценный продукт

**Тип:** полноценный product/requirements engine, не библиотека и не исследовательский прототип. `[К]`

**Зрелость:** версия `3.5.1.dev0`, classifier `Production/Stable`, Apache-2.0, Python >=3.9. В клоне 501 коммит, тег `v3.5.0`, 71 файл тестов и около 1400 тестовых функций, CI-процессы. `[К]` `pyproject.toml:7,11,16`; `.github/workflows/`; `tests/`

**Вход:** свободный текст, файл или stdin (`requivo discover <request|file|->`). `request.md` хранит исходный запрос **дословно**. Отдельных типов входа для голоса, изображений и CAD нет. `[Д]` `docs/cli.md:65`; `docs/session-format.md:20,58`

**Brief:** модель из 18 software-слотов (`problem`, `current_process`, `existing_solutions`, `success_metrics`, `payer`, `actors`, `business_objects`, `business_rules`, `workflow`, `integrations`, `permissions`, `config_vs_custom`, `constraints`, `edge_cases`, `reporting`, `acceptance`, `risks`, `acquisition`). Слоты сгруппированы в четыре pillars: why / what / how / validate. `[К]` `assets/perimeters/software/model_schema.json:16-41`

**Провенанс и допущения:** сильнее всех. У claim есть `source` (`requester`, `artifact`, `evidence`, `proposed`, `domain`, `assumed`), `confirmation` (`open`, `let_stand`, `confirmed`, `to_test`), `answered_by` (`requester`, `delegate`, `agent`), `evidence`, `impact` и `test_plan`. Валидация запрещает `to_test` без `test_plan` и settlement без `answered_by`. `[К]` `core/contracts.py:140-163,166+`

**Вопросы:** ценность вопроса = `uncertainty × impact`; вопросы ранжируются по убыванию ценности, кап — 9 за ход; filler-вопросы запрещены, вместо них пишется default как `inferred`-допущение. `[К]` `core/analysis.py:239-264`; `core/contracts.py:32`; `assets/prompts/engine.md:56-77`

**Что не спрашивать:** `testable` — «NOT answerable by asking»: нужен тест/проверка, а не вопрос; delegated и «client cannot answer yet» больше никогда не переспрашиваются, а становятся допущением или тестом. `[К]` `core/contracts.py:118-121`; `assets/prompts/engine.md:103-112`; `tests/test_contracts.py:375`

**Достаточность:** readiness блокируется только high-impact слотами, которые не confirmed и не settled. Low-impact, delegated, testable и default, о котором больше не спрашивают, — это assumption для veto, а не блокер. Отдельный тест запрещает состояние «not ready, and nothing to ask». `[К]` `core/analysis.py:87-106`; `tests/test_contracts.py:357`

**Повторные раунды:** не фиксированное число раундов, а пересчёт ценности на каждом ходу; кап 9 вопросов за ход. `[К]` `core/analysis.py:252-264`

**Хранение:** `.requivo/sessions/<slug>/` с `session.json`, `request.md`, `model.json`, `revisions/NNNN-model.json`, `artifacts/`; атомарная запись, lock, optimistic `--expected-revision`, запись provenance ревизии (provider, model, prompt hash, surface, usage). `[Д]` `docs/session-format.md:14-40,79-108`

**Влияние ответа:** граф зависимостей: `propagate()` находит decisions, challenges, exclusions, thresholds и artifacts, которые «rest on» изменённые слоты; `ImpactReport` содержит `stale_artifacts`, `stale_changes` и `reasoning_hit`. `[К]` `core/dependencies.py:200-274`

**Пауза/возобновление:** отдельного диалогового pause-протокола нет; состояние читается из файлов, `requivo status --recap` даёт точку возврата и следующий шаг. `[Д]` `docs/cli.md:68`

**Что проверено:** инварианты и детерминированные сервисы покрыты тестами; качество вопросов измеряется golden harness, который явно измеряет **движение**, а не улучшение, и требует K=3 консенсуса. `[Т]` `tests/`; `[Д]` `docs/evaluations.md:51-56,78-83`

**Границы:** только software perimeter; английские prompt assets; live-режим требует Anthropic API, offline demo — нет; нет изображений, единиц, материалов, допусков, испытаний, поставщиков; нет отдельного объекта «противоречие»; смысловые противоречия с внешними данными не разрешаются. `[К]`

### 1.2. OntoAgent и ReqElicitBench — исследовательский прототип и бенчмарк

**Тип:** research prototype (OntoAgent) + benchmark environment (ReqElicitBench). `[К]`

**Зрелость:** OntoAgent — 10 коммитов, без тегов, без файла лицензии, без полноценного набора тестов (только `test_parser.py`). ReqElicitBench — 4 коммита, без файла лицензии; в README предлагается связаться с авторами. `[К]`

**Вход:** начальные требования (`initial_requirements`) и список неявных требований (`Implicit Requirements`) в сценарии. `[К]` `ReqElicitGym/env/reqelicit_gym.py:172,253-274`; `[Д]` `README.md:118-123`

**Brief:** как отдельного версионированного Brief нет. Интервьюер задаёт вопросы по статическому ontology tree и в конце генерирует user stories. `[К]` `TypoAgent/retriever/requirement_tree_agent.py:155-159`

**Выбор вопросов:** обход ontology tree, не более 2 вопросов на leaf, максимум 20 ходов, остановка после 3 ходов без новой информации, но не раньше 3 ходов. Один вопрос за ход. `[К]` `requirement_tree_agent.py:17-18,45-75`

**Неявные требования:** это главная ценность. Бенчмарк явно моделирует скрытые требования и судит, попал ли вопрос в скрытое требование. `[К]` `reqelicit_gym.py:253-274`; `prompts.py:187`

**Провенанс:** нет. Есть oracle-user, LLM-judge и метрики, но нет источника утверждения, уверенности или истории ответа. `[К]`

**Противоречия:** нет; judge проверяет релевантность действия, а не согласованность требований. `[К]` `prompts.py:187`

**Достаточность:** определяется завершением (`finish`) или `max_steps`; отдельного критерия «достаточно, чтобы начать» нет. `[К]` `reqelicit_gym.py:417-428`

**Метрики:** IRE, TKQR, ORA. TKQR дисконтирует ключевые вопросы по ходам; ORA — гауссов штраф за число раундов относительно K ключевых вопросов, `sigma = 0.425*K`. `[К]` `reqelicit_gym.py:476-529`

**Бенчмарк:** 101 website-сценарий, 10 типов приложений, LLM-oracle и LLM-judge; требует OpenAI-compatible API, стоимость ненулевая. `[Д]` `README.md:19,124-139`

**Границы:** все сценарии — software/website; нет физических изделий, единиц, допусков, испытаний; нет durable ledger; нет impact propagation. `[К]`

### 1.3. HACS Framework — исследовательский workflow с тестами

**Тип:** research workflow framework, не product. `[К]`

**Зрелость:** 18 коммитов, без тегов, MIT (файл LICENSE — MIT, 1133 байта). Есть orchestration-тесты с fake agents. `[К]`

**Вход:** исследовательская тема, доменные материалы в `artifacts/input/domain-materials/`, пользовательская потребность. Готового typed Brief нет. `[Д]` `AGENTS.md`, `docs/plan-stage.md`

**Brief:** Planning package с user-need полями (output type, audience, purpose, useful result, data/source direction, avoid-list). `[Д]`

**Провенанс:** decision log, evidence paths, reviewer findings; per-claim provenance нет. `[К]` `orchestrator/decision_log.py`; `templates/decision-log.md`

**Вопросы:** confirmation-led, не interview-led: сначала сформулировать понимание и предложить ответы, спрашивать только то, что материально меняет research question, output, scope, data/source, gate mode или route. `[Д]` `AGENTS.md`

**Права решений:** Tier 0 — routine/reversible, Tier 1 — consequential choice inside a stage, Tier 2 — stage gate/backtrack/release/terminate. При сомнении — более высокий tier. `[Д]` `docs/decision-rights.md:48-58`

**Содержательный гейт:** decision needed, proposal, evidence paths, alternatives, open objections, consequences/reversibility, options (recommended first, plus ask for more checks), decision. `[К]` `templates/gate-request.md:12-49`

**Достаточность:** stage gate; approval явное и записанное; согласие с темой не считается approval. `[Д]` `AGENTS.md`

**Пауза/возобновление:** `WAITING`/`DONE`, файловый inbox `pending`/`answered`, `_handle_inbox()`, `_apply_answer()`, архивирование отвеченных items. `[К]` `orchestrator/engine.py:243-303`; `orchestrator/inbox.py`

**Что проверено:** end-to-end orchestration с fake agents: пауза на human nodes, терминальные ответы, silent researcher, skip reviewer, blind review, snapshot/reconfiguration, reviewer editing files stopped. `[Т]` `tests/test_orchestrator.py:78-442`

**Границы:** research workflow, не инженерный Brief; нет typed slots, единиц, противоречий, impact graph; synthetic gates могут автоматически выбирать recommended option. `[К]` `orchestrator/engine.py:273-283`

### 1.4. agent-skills / interview — standalone skill

**Тип:** prompt-only agent skill, не runtime и не продукт. `[К]`

**Зрелость:** 1247 коммитов в репозитории, без тегов, MIT, версия skill `2.0.0`. Отдельных тестов/голденов именно для interview не найдено; в репозитории есть общая L1/L2-инфраструктура. `[К]` `SKILL.md:11-14`

**Вход:** текст запроса, существующий spec/ticket и код репозитория. Голос/изображения/документы как отдельные типы входа не поддерживаются. `[К]` `SKILL.md:31-34,45-50`

**Brief:** `.agent/{branch}/brief.md` по шаблону: Readiness, Restatement, In/Out of scope, Success criteria, Constraints, Decisions, Assumptions, Open questions, Affected areas. `[К]` `templates/brief.md`

**Провенанс:** restatement bullets помечаются `[user-stated]` или `[inferred]`; assumptions вынесены отдельно. Внешних источников и evidence IDs нет. `[К]` `SKILL.md:48`

**Классификация неизвестного:** `blocking` — неверная догадка меняет подход или трудно обратима; `advisory` — есть разумный default и ошибка дёшева; `spike` — решается только практикой. `[К]` `SKILL.md:63-67`

**Выбор вопросов:** один батч `AskUserQuestion`, до 4 вопросов, 2–4 варианта, recommended first; второй раунд только если первый открыл новый blocking; третий запрещён. Если blocking больше четырёх — спросить четыре самых дорогих, остальные в Open questions, verdict `blocked`. `[К]` `SKILL.md:72-78`

**Достаточность:** verdict `ready` (нет blocking и нет unconfirmed assumption), `ready-with-assumptions` (нет blocking, есть advisory/spike assumptions), `blocked` (blocking остался). `[К]` `SKILL.md:93-98`

**Пауза/возобновление:** только verdict `blocked`; runtime-состояния нет. `[К]`

**Хранение:** один `brief.md`, обновляется на месте; истории и ledger нет. `[К]` `SKILL.md:88`

**Влияние ответа:** нет; повторный запуск перезаписывает brief. `[К]`

**Границы:** software/repo-specific; нет owner ledger, impact propagation, contradiction handling, внешних доказательств. `[К]`

### 1.5. CoAutoResearch — полноценный research workflow

**Тип:** product/tool для автономного research workflow: CLI, dashboard, scaffold, canonical JSON state. `[К]`

**Зрелость:** 174 коммита, теги `v0.1.1`, `v0.1.2`, `v2.0.0`; npm `co-auto-research` v2.0.1; Apache-2.0; Node >=20. `[К]` `package.json`. Дистрибутив **исключает** development test suites/fixtures, поэтому «тесты есть» по исходникам сказать нельзя. `[Д]` `AGENTS.md`

**Вход:** one-line research idea, venue/audience, old repo, proposal/draft, datasets, papers, API keys, compute constraints. Сырой ввод сохраняется в `resources/user_input/INITIAL_BRIEF.md`; отсутствующее заменяется placeholder с явной неопределённостью. `[К]` `instructions/COLD_START.md:16-34`

**Brief:** `PROJECT.md` с one-sentence goal, problem, audience, research type, expected contribution, in/out scope, initial resources, success criteria, constraints. `[К]` `PROJECT.md`

**Провенанс:** raw input, canonical JSON, formal human interventions, decision log; per-claim source/confidence нет. `[К]` `instructions/KERNEL.md`; `instructions/INTERVENTION_PROTOCOL.md`

**Вопросы:** ровно один конкретный blocking question, `blocking=true`, `can_continue_meanwhile=false`, no independent valuable next move. `[К]` `requirements/GATE_TRUTH_TABLE.yaml:44-49`

**Приоритет состояний:** `killed_by_human > pass > needs_human > paused_budget > blocked > continue > no_viable_line`. `[К]` `GATE_TRUTH_TABLE.yaml:2-32`

**Non-blocking задачи:** отдельный `HUMAN_TASKS.json`; `blocking_tasks_allowed: false`; статусы `open|waiting|completed|dismissed|superseded`. `[К]` `schemas/human-tasks.schema.json:1-88`

**Достаточность:** `pass_invariants`: все required components passed/waived/N/A, claims map to accepted result cards, negative/limiting evidence visible, no critical blocker, final human brief states proved/not proved/uncertainty/next options. `[К]` `GATE_TRUTH_TABLE.yaml:33-43`

**Повторные раунды:** stage gates и formal interventions; amendment history; supersede/dismiss. `[К]` `INTERVENTION_PROTOCOL.md:85-96`

**Хранение:** canonical JSON revision, staged snapshots, merge decisions, audit; Markdown — human view. `[К]` `KERNEL.md`

**Влияние ответа:** supersede/dismiss задач и interventions; dependency graph «ответ → вывод» нет. `[К]`

**Пауза/возобновление:** gate status, dashboard, recovery; `needs_human` останавливает, `continue` продолжает. `[К]` `GATE_TRUTH_TABLE.yaml:18-32`

**Что проверено:** статусная логика, schema validation, canonical revisions; development tests в дистрибутив не входят. `[Д]`

**Границы:** research-paper workflow, не инженерный дизайн; сложный state machine; английский; нет единиц/материалов/испытаний. `[К]`

### 1.6. LangGraph — инфраструктурная библиотека

**Тип:** low-level runtime для stateful agents/workflows. `[К]`

**Зрелость:** `langgraph` v1.2.24, MIT, Python >=3.10, classifier Production/Stable; огромный монорепозиторий, тесты runtime. `[К]` `libs/langgraph/pyproject.toml:7-32`

**Вход/Brief:** отсутствуют; это не domain-протокол. `[К]`

**Вопросы:** `interrupt(value, id, response_schema)`; выбор вопроса и его содержание — ответственность приложения. `[К]` `libs/langgraph/langgraph/types.py:664-714,983+`

**Пауза/возобновление:** checkpointer обязателен; `StateSnapshot` содержит `values`, `next`, `config`, `tasks`, `interrupts`; `Command(resume=...)` возобновляет. `[К]` `types.py:791-913`

**Критическая деталь:** при resume граф начинает выполнение узла **с начала**, поэтому вся логика узла до `interrupt()` выполняется повторно; несколько interrupts сопоставляются по порядку; невалидный resume ничего не сохраняет и вопрос можно задать снова. `[К]` `types.py:983+`; `tests/test_interruption.py`

**Хранение:** checkpoint/history, pending writes, `get_state`, `update_state`. `[К]` `pregel/main.py`

**Влияние ответа:** нет доменной семантики; приложение само решает, что stale. `[К]`

**Что проверено:** runtime-тесты: no-state-update interruption, checkpoint counts, response schema valid/invalid, multiple interrupts, invalid resume. `[Т]` `tests/test_interruption.py`

**Границы:** инфраструктура; не Brief, не интервью, не инженерные поля. Для файловой EH-архитектуры не обязательна. `[К]`

### 1.7. AutoGen — архивная инфраструктура

**Тип:** agent framework, **архивирован**. `[Д]`

**Зрелость:** v0.7.5, MIT, Python >=3.10. README прямо говорит: archived, no maintenance, no security fixes, no support, advise against production; successor — Microsoft Agent Framework. `[Д]` `README.md:14-25`

**Вход:** `UserProxyAgent` с `input_func`; синхронная функция блокирует выполнение, есть timeout/cancellation. `[К]` `python/packages/autogen-agentchat/src/autogen_agentchat/agents/_user_proxy_agent.py:165-226`

**Критическая деталь:** `input_func` нельзя сериализовать; `_to_config()` пишет `input_func=None` с TODO. Значит durable resume с человеческим вводом не обеспечен. `[К]` `_user_proxy_agent.py:243-249`

**Пауза:** `HandoffTermination` и in-memory `pause()`/`resume()`; тесты подтверждают pause/resume, но не durability через процесс. `[К]` `conditions/_terminations.py:313`; `[Т]` `tests/test_group_chat_pause_resume.py`

**Влияние/Brief:** нет. `[К]`

**Вывод:** не использовать как основу; только как исторический пример human-in-the-loop через input function. `[К]`

### 1.8. ClarifyCodeBench — исследовательский бенчмарк

**Тип:** benchmark для underspecified coding tasks. `[Д]`

**Зрелость:** MIT; в клоне глубины 1 — 1 коммит (история неполная); тестов не найдено; arXiv 2607.00711. `[Д]`

**Вход:** coding problem statement; одно уточнение за ход или код. `[Д]`

**Таксономия:** 11 типов неопределённости — Terminology, Behavior, Edge Cases, Indices & Ranges, Ordering & Atomicity, Output Format, Comparison Rules, Units, Collection Semantics, Numerical Precision, String & Localization. `[К]` `clarifycodebench/taxonomy.py:18-30`

**Метрики:** TKQR — DCG/IDCG по попаданиям в аннотированные ключевые вопросы; ORA — гауссов штраф за число раундов, `sigma ≈ 0.425K`. `[К]` `clarifycodebench/metrics.py:9-22`

**Провенанс/противоречия/влияние:** нет. `[К]`

**Что проверено:** 419 задач, интерактивный benchmark, pass@1 через скрытые тесты LiveCodeBench; judge сопоставляет вопросы с аннотациями. `[Д]`

**Границы:** coding-only; нет owner ledger, impact propagation, engineering units. `[К]`

### 1.9. AREAs-Lab — исследовательский бенчмарк

**Тип:** benchmark для elicitation в AI/data-analysis задачах. `[Д]`

**Зрелость:** без файла лицензии; в клоне 1 коммит; тестов не найдено; 151 задача, 16 датасетов, 10 доменов. `[Д]` `README.md`

**Вход:** task requirement + CSV + elevator pitch/deep dive; simulated user с Passive/Normal/Active стилями. `[К]` `AREAEnv/area_env/env/state.py`; `users/mimic_user.py`

**Вопросы:** стратегии No Interaction, Data Interaction, User Interaction Fixed/Adaptive, Hybrid; adaptive выбирает вопрос/действие по состоянию. `[К]` `agent/hybrid_agent.py`; `agent/user_interaction_agent.py`

**Метрики:** atomic requirement units, Precision/Recall/F1. `[К]` `evaluator/atomic_evaluator.py`; `metrics.py`

**Провенанс/противоречия/влияние/хранение:** нет. `[К]`

**Границы:** synthetic AI/data tasks; нет физических изделий; пользователь симулирован. `[К]`

### 1.10. Смежные и отклонённые

| Проект | Что даёт | Почему не ядро |
|---|---|---|
| **ReqSeq** | Сильный lifecycle/authority: вопрос не решается молча, ответ входит в spec, элементы не удаляются, а supersede; статус ставит человек, verification считается. `[Д]` `CLAUDE.md:26-34` | Лицензия `UNLICENSED`: evaluation only, no redistribution/sale; код нельзя переиспользовать. Начального интервью нет. |
| **SAGE** | Regulated-industry approval/audit: change request `DRAFT → SUBMITTED → IMPACT_ASSESSED → APPROVED/REJECTED → IMPLEMENTED → VERIFIED → CLOSED`, impact assessment с affected requirements/components/tests, risk/regulatory/safety. `[К]` `src/core/change_control.py:13,30-66` | Это lifecycle/change control, а не протокол первичного Brief; огромный scoped framework; в клоне 1 коммит, зрелость не оценивалась. |
| **ReqBrain** | Dataset/training/demo для генерации требований. `[Д]` `README.md` | Нет реализации протокола интервью; all rights reserved, non-commercial only. |
| **ClarifyGPT** | Исторический baseline: consistency check + targeted clarification + refinement. `[Д]` `README.md` | Coding-only, старый replication package; нет инженерного переноса. |
| **discovery-interview** (локальный skill) | Фазовое интервью: 2–3 вопроса, затем Problem/Goals, UX, Data/State, Technical Landscape. `[Д]` `skill.md` | Completeness-gate: «only write spec when complete understanding»; это антипаттерн для EH-0. Prompt-only, без хранения и тестов. |
| **ISO/IEC/IEEE 29148, INCOSE GfWR, EARS, Volere, REQIF** | Словарь качества требований, паттерны EARS, шаблон Volere, обмен REQIF. `[Д]` | Не интерактивный протокол; ISO — платный стандарт, INCOSE/Volere — публичные руководства/шаблоны, EARS/REQIF — открытые страницы; перенос на физические изделия нужно проверять. |

## 2. Сравнительные таблицы по механизмам

### 2.1. Вход, Brief, провенанс, противоречия

| Проект | Вход | Brief | Провенанс и допущения | Противоречия |
|---|---|---|---|---|
| **Requivo** | Текст/файл/stdin; `request.md` verbatim `[К]` | 18 software-слотов + claims; revisions `[К]` | `ClaimSource` + `Confirmation` + `Answerer` + evidence; лучший в обзоре `[К]` | `Challenge` оспаривает посылку; внутренняя валидация; owner-vs-fact reconciliation нет `[К]` |
| **OntoAgent / ReqElicitBench** | `initial_requirements` + implicit list `[К]` | Ontology tree → user stories; версионированного Brief нет `[К]` | Нет; oracle/judge отдельно `[К]` | Нет; judge только релевантность `[К]` |
| **HACS** | Research topic + domain materials `[Д]` | Planning package + user-need fields `[Д]` | Decision log, evidence paths; per-claim нет `[К]` | Reviewer objections эскалируются; semantic engine нет `[К]` |
| **agent-skills / interview** | Request + existing spec/code `[К]` | `brief.md` с restatement/assumptions `[К]` | `[user-stated]` / `[inferred]`; внешних evidence IDs нет `[К]` | Только assumptions/open questions `[К]` |
| **CoAutoResearch** | Idea/docs/data/papers; raw preserved `[К]` | `PROJECT.md` + canonical JSON `[К]` | Raw input, placeholders, interventions; per-claim нет `[К]` | Brief/gate status consistency + negative evidence `[К]` |
| **LangGraph** | Нет `[К]` | Нет `[К]` | State values only `[К]` | Нет `[К]` |
| **AutoGen** | Нет `[К]` | Нет `[К]` | Messages; provenance нет `[К]` | Нет `[К]` |
| **ClarifyCodeBench** | Coding problem `[Д]` | Нет `[К]` | Annotated key questions vs generated `[К]` | Нет `[К]` |
| **AREAs-Lab** | Task + CSV + pitch `[К]` | Нет `[К]` | Atomic units; simulated user `[К]` | Нет `[К]` |

### 2.2. Выбор вопросов, что не спрашивать, достаточность, повторные раунды

| Проект | Выбор вопросов | Что не спрашивать | Достаточность | Повторные раунды |
|---|---|---|---|---|
| **Requivo** | `information_value = uncertainty × impact`; rank; cap 9 `[К]` | `testable`, delegated, cannot-answer, low-impact default `[К]` | Readiness: только high-impact не-confirmed/non-settled `[К]` | Пересчёт каждый ход; без фиксированного числа `[К]` |
| **OntoAgent** | Ontology tree score/order; 1 вопрос/ход `[К]` | Oracle отвечает на всё; «не спрашивать» нет `[К]` | Finish или max 20 turns; patience 3 `[К]` | До 20 ходов, 2 на leaf `[К]` |
| **HACS** | Только материально меняющие route/scope `[Д]` | Всё, что можно infer/propose `[Д]` | Stage gate + substantive evidence/alternatives `[К]` | Checkpoints и gates `[К]` |
| **agent-skills** | `blocking` cost; один batch ≤4 `[К]` | `advisory` default, `spike`, code/spec answer `[К]` | Verdict ready / ready-with-assumptions / blocked `[К]` | Максимум 2 раунда `[К]` |
| **CoAuto** | Один concrete blocking question `[К]` | Всё, что не блокирует следующий move `[К]` | Pass invariants + needs_human invariants `[К]` | Stage gates/interventions `[К]` |
| **LangGraph** | `interrupt` schema; приложение решает `[К]` | Приложение решает `[К]` | Приложение решает `[К]` | Несколько interrupts `[К]` |
| **AutoGen** | `input_func` prompt `[К]` | Приложение решает `[К]` | Termination/handoff `[К]` | Handoff loop `[К]` |
| **ClarifyCodeBench** | Model chooses; benchmark measures `[К]` | 11-type taxonomy as annotation `[К]` | Emit code when ready; pass@1 `[Д]` | Multi-turn `[К]` |
| **AREAs-Lab** | Adaptive user/data strategy `[К]` | Simulated user; no owner-only split `[К]` | Atomic F1 `[К]` | Multi-turn `[К]` |

### 2.3. Хранение, влияние ответа, пауза/возобновление, что проверено

| Проект | Хранение | Влияние ответа | Пауза/возобновление | Что проверено |
|---|---|---|---|---|
| **Requivo** | Sessions, revisions, atomic, lock, optimistic revision `[К]` | `propagate()` → decisions/challenges/exclusions/thresholds/artifacts `[К]` | Файловое состояние + recap; отдельного pause-протокола нет `[К]` | ~1400 tests + golden harness; quality не доказано `[Т]` |
| **OntoAgent** | Episode only `[К]` | Нет `[К]` | Нет `[К]` | Нет suite; benchmark `[П]` |
| **HACS** | Inbox/decision log/archive `[К]` | Backtracking, re-check decisions; графа нет `[К]` | `WAITING`/`DONE`, inbox `[К]` | Orchestrator E2E с fake agents `[Т]` |
| **agent-skills** | Один `brief.md` `[К]` | Нет; overwrite `[К]` | Только verdict `blocked` `[К]` | Отдельных тестов нет `[К]` |
| **CoAuto** | Canonical JSON, revisions, audit `[К]` | Supersede/dismiss; dependency graph нет `[К]` | Gate status/recovery `[К]` | Dev tests исключены из дистрибутива `[Д]` |
| **LangGraph** | Checkpoints/history `[К]` | Нет domain-семантики `[К]` | `interrupt`/`resume`, node re-execution `[К]` | Runtime tests `[Т]` |
| **AutoGen** | In-memory state `[К]` | Нет `[К]` | In-memory pause/resume; input не сериализуется `[К]` | Runtime tests `[Т]`; archived `[Д]` |
| **ClarifyCodeBench** | JSONL resumable `[К]` | Нет `[К]` | Нет `[К]` | Нет tests; 419 tasks `[П]` |
| **AREAs-Lab** | Episode only `[К]` | Нет `[К]` | Нет `[К]` | Нет tests; 151 tasks `[П]` |

### 2.4. Что показывает сравнение

1. **Провенанс — редкий механизм.** Только Requivo различает источник claim, подтверждение и answerer на уровне отдельного утверждения. У остальных есть либо статус документа, либо сообщение, либо ничего. `[К]`
2. **Дисциплина вопросов разложена на три проекта.** Requivo даёт формулу и readiness; agent-skills — классификацию и лимит раундов; CoAuto — разделение blocking/non-blocking и один вопрос. Ни один не даёт всё вместе. `[К]`
3. **Достаточность у Requivo, agent-skills и CoAuto — про high-impact, а не про полноту.** Они сходятся: спрашивать/блокироваться нужно только там, где ответ меняет решение; остальное — assumption с правом veto. HACS добавляет stage gate, но не отменяет этот принцип. `[К]`
4. **Связка «ответ → затронутые инженерные выводы и стоимость» лучше всего у Requivo.** SAGE даёт impact assessment для change request, но не для Brief; HACS/CoAuto сохраняют состояние, но не строят граф зависимостей; LangGraph не имеет домена. `[К]`
5. **Противоречия почти нигде не решаются.** Даже CoAuto проверяет согласованность статусов Brief/Gate, а не смысловые противоречия требований; Requivo фиксирует challenge, но не owner-vs-datasheet conflict. `[К]`
6. **Инженерная специфика отсутствует у всех.** Нет единиц, допусков, материалов, процессов, испытаний, поставщиков, стоимости владения. Это не мелкая деталь: на ней ломается перенос software-паттернов. `[К]`

### 2.5. Лицензии, стек и стоимость

| Проект | Лицензия | Стек | Внешние зависимости и стоимость | Инфраструктура |
|---|---|---|---|---|
| **Requivo** | Apache-2.0 | Python >=3.9, CLI | Offline demo без API; live-режим — Anthropic API, платно | Локальные файлы; БД нет |
| **OntoAgent / ReqElicitBench** | Нет файла лицензии | Python, Gymnasium | OpenAI-compatible API; LLM-oracle и LLM-judge, платно | Локальный запуск; benchmark cost |
| **HACS** | MIT | Python, orchestration | Агентный CLI/API; в репо есть Anthropic-адаптер | Файловый inbox/decision log; БД нет |
| **agent-skills** | MIT | Markdown/prompt | Нет своего API; работает в host-agent | Нет |
| **CoAutoResearch** | Apache-2.0 | Node >=20, npm | Coding agent/API; dashboard | Локальные файлы + canonical JSON |
| **LangGraph** | MIT | Python >=3.10 | Нет своего API; модель — от приложения | Нужен checkpointer (memory/SQLite/Postgres) |
| **AutoGen** | MIT | Python >=3.10 | Модельный API для агентов | In-memory; archived |
| **ClarifyCodeBench** | MIT | Python | LLM API для генерации/судейства, платно | Локальные JSONL; benchmark |
| **AREAs-Lab** | Нет файла лицензии | Python | LLM API для simulated user/agent, платно | Локальные CSV/эпизоды |

Для EH это означает: Requivo можно изучать и переиспользовать без обязательного платного API (offline demo), но его live-интервью — платное. OntoAgent/ReqElicitBench, ClarifyCodeBench и AREAs-Lab нельзя запустить «бесплатно»: там нужны модельные вызовы. LangGraph не требует API сам по себе, но требует checkpointer. `[К]`

### 2.6. Типы входа и скрытые требования

| Проект | Текст / готовая ТЗ | Голос | Документы / таблицы | Изображения / CAD |
|---|---|---|---|---|
| **Requivo** | Да; готовое ТЗ как текст `[К]` | Нет `[Д]` | Файл как текст `[К]` | Нет `[Д]` |
| **OntoAgent** | `initial_requirements` + implicit list `[К]` | Нет `[К]` | Нет `[К]` | Нет `[К]` |
| **ReqElicitBench** | JSON-сценарий `[К]` | Нет `[К]` | Данные сценария `[К]` | Нет `[К]` |
| **HACS** | Research topic `[Д]` | Нет `[Д]` | Domain materials `[Д]` | Нет `[Д]` |
| **agent-skills** | Request + spec/code `[К]` | Нет `[К]` | Spec/ticket `[К]` | Нет `[К]` |
| **CoAuto** | Idea + docs/data/papers `[К]` | Нет `[К]` | Docs/data `[К]` | Нет `[К]` |
| **LangGraph / AutoGen** | Нет домена `[К]` | Нет `[К]` | Нет `[К]` | Нет `[К]` |
| **ClarifyCodeBench** | Coding problem `[Д]` | Нет `[Д]` | Нет `[Д]` | Нет `[Д]` |
| **AREAs-Lab** | Task + CSV `[К]` | Нет `[К]` | CSV/data `[К]` | Нет `[К]` |

| Проект | Обнаружение скрытых требований | Противоречия |
|---|---|---|
| **Requivo** | Отдельного механизма нет; `Challenge` оспаривает посылку, claims можно держать open `[К]` | Внутренняя валидация и challenge; owner-vs-datasheet reconciliation нет `[К]` |
| **OntoAgent / ReqElicitBench** | Явные `Implicit Requirements`; judge проверяет попадание вопроса `[К]` | Нет `[К]` |
| **HACS** | Reviewer adversarial pass; taxonomy нет `[Д]` | Objections эскалируются; semantic engine нет `[К]` |
| **agent-skills** | Assumptions/Open questions; detection нет `[К]` | Нет `[К]` |
| **CoAuto** | Negative/limiting evidence; hidden-requirement taxonomy нет `[К]` | Brief/gate status consistency `[К]` |
| **ClarifyCodeBench** | Классификация неоднозначностей (11 типов), включая edge cases/units; отдельного detection нет `[К]` | Нет `[К]` |
| **AREAs-Lab** | Atomic units; hidden requirements нет `[К]` | Нет `[К]` |
| **LangGraph / AutoGen** | Нет `[К]` | Нет `[К]` |

Вывод: **скрытые требования реально моделирует только OntoAgent/ReqElicitBench** (через `Implicit Requirements` и judge), **противоречия не решает никто**. ClarifyCodeBench даёт полезную таксономию, но это annotation для coding-задач, а не механизм обнаружения. `[К]`

## 3. Что можно повторно использовать без собственного изобретения

Ниже — не «идеи, которые стоит учесть», а конкретные механизмы, у которых есть реализация, тест или явная спецификация. Для каждого указано, что именно брать и в какой форме.

### 3.1. Requivo: модель утверждений, провенанс, ценность вопроса, readiness, влияние

**1. Контракт типизированного поля.**

Requivo не хранит «текст требований» одним куском. Он хранит слоты с `impact_default`, `optional` и `probe`, а внутри слота — claims с источником, подтверждением, ответственным и доказательством. `[К]` `model_schema.json:22-41`; `contracts.py:140-166`

Что брать:

- `impact` (low/medium/high) как свойство поля, а не вопроса;
- `optional` для полей, которые применимы не к каждому проекту;
- `probe` как заготовку вопроса, но не как обязательный вопрос;
- `claim` как единицу знания, а не «поле = строка».

Что не брать: сами 18 software-слотов. Они включают `payer`, `permissions`, `integrations`, `config_vs_custom`; для насоса, кабеля или литьевой формы они либо нерелевантны, либо вредны **как обязательные поля**. `[К]`

**2. Провенанс и уверенность.**

`ClaimSource` различает `requester`, `artifact`, `evidence`, `proposed`, `domain`, `assumed`. `Confirmation` — `open`, `let_stand`, `confirmed`, `to_test`. `Answerer` — `requester`, `delegate`, `agent`. `[К]` `contracts.py:140-163`

Что брать:

- источник утверждения отдельно от способа подтверждения;
- отдельно «кто ответил» (владелец, делегат, агент);
- `evidence` и `test_plan` как обязательные поля для соответствующих статусов;
- запрет settlement без `answered_by` — нельзя «подтвердить» утверждение, у которого нет ответственного. `[К]` `contracts.py:166+`

Что адаптировать: Requivo смешивает в `confidence` значения `explicit`, `inferred`, `empty`, `testable`. Для инженерии `testable` — это не уверенность, а **способ разрешения**. Нужно разделить `confidence` и `resolution` (см. 4.3).

**3. Ценность вопроса и лимит.**

`information_value = uncertainty × impact`; `_KNOWN_WEIGHT` задаёт вес известности; `ranked_questions()` сортирует по убыванию, исключает deferred/delegated и обрезает до `MAX_QUESTIONS = 9`. `[К]` `analysis.py:236-264`; `contracts.py:32`

Что брать:

- формулу как **порядок**, а не как точную науку;
- cap на раунд;
- правило «лучше default как assumption, чем filler-вопрос»;
- отдельный derived probe для каждого unasked blocker. `[К]` `analysis.py:252-264`

Что адаптировать: `uncertainty` для инженерного поля должна учитывать не только «знаю/не знаю», но и **цену ошибки** (безопасность, необратимость, стоимость переделки). Иначе дешёвый, но опасный вопрос окажется ниже безопасного, но дорогого.

**4. Readiness-гейт.**

`readiness_blockers()` блокирует только high-impact слоты, которые не confirmed и не settled. Delegated, testable, deferred и «unasked default» считаются settled. `[К]` `analysis.py:87-106`

Это прямой прецедент для EH-0: **достаточность — не полнота**. Можно начинать, если high-impact неизвестности либо закрыты, либо имеют допустимый способ разрешения, либо осознанно приняты. `[К]`

**5. Граф влияния.**

`propagate()` связывает изменённые слоты с decisions, challenges, exclusions, thresholds и artifacts; `ImpactReport` содержит `stale_artifacts`, `stale_changes`, `evidence`, `reasoning_hit`. `[К]` `dependencies.py:200-274`

Что брать:

- не «пересчитать всё», а найти затронутые артефакты по `rests_on`;
- различать `stale` (нужна проверка) и `invalidated` (неверно);
- хранить причину, а не только флаг.

**6. Формат сессии и ревизии.**

Сессия хранит исходный `request.md` дословно, `model.json`, ревизии и artifacts; запись атомарная, есть lock и optimistic revision. `[Д]` `docs/session-format.md:14-40,79-108`

Что брать: immutable raw + versioned normalized + atomic write + conflict detection. Это ровно то, чего не хватает большинству interview-skills.

**Лицензия и ограничения.** Apache-2.0 позволяет переиспользовать код при соблюдении условий лицензии; это не юридическая консультация. Практически безопаснее переносить **контракты и алгоритмы**, а не тащить весь Python-продукт: он завязан на software perimeter, Anthropic API и собственный CLI. `[К]`

### 3.2. agent-skills: дисциплина вопросов и verdict

**Классификация:**

- `blocking` — неверная догадка меняет подход или трудно обратима;
- `advisory` — разумный default, ошибка дёшева;
- `spike` — вопрос не решается словами, только практикой. `[К]` `SKILL.md:63-67`

**Батч и лимит:** один `AskUserQuestion` до 4 вопросов, 2–4 варианта, recommended first; второй раунд только для нового blocking; третий запрещён; если blocking больше четырёх — четыре самых дорогих, остальные в Open questions, verdict `blocked`. `[К]` `SKILL.md:72-78`

**Verdict:** `ready`, `ready-with-assumptions`, `blocked`. `[К]` `SKILL.md:93-98`

**Шаблон Brief:** restatement, in/out of scope, success criteria, constraints, decisions, assumptions, open questions, affected areas. `[К]` `templates/brief.md`

Что брать:

- различение «спросить» / «принять default» / «проверить практикой»;
- один батч вместо допроса по одному вопросу;
- жёсткий предел раундов;
- verdict, который разрешает старт с допущениями, а не только «полный» или «заблокирован».

Что не брать: software-специфику (spec/code/implementation), отсутствие истории, отсутствие impact propagation. `[К]`

**Почему это важно:** `references/design.md` прямо говорит, что стоимость интервью — активные минуты человека, а исчерпывающее «разрешить все допущения» не имеет опубликованного доказательства выгоды. `[Д]` `references/design.md:8-15` Это аргумент против completeness-интервью, а не против Brief.

### 3.3. CoAutoResearch: blocking/non-blocking и один вопрос

**Один blocking question:** `needs_human_invariants` требует ровно один конкретный вопрос, `blocking=true`, `can_continue_meanwhile=false`, отсутствие независимого ценного следующего шага. `[К]` `GATE_TRUTH_TABLE.yaml:44-49`

**Non-blocking tasks:** отдельный `HUMAN_TASKS.json`, `blocking_tasks_allowed: false`, статусы `open|waiting|completed|dismissed|superseded`. `[К]` `human-tasks.schema.json:1-88`

**Приоритет:** `killed_by_human > pass > needs_human > paused_budget > blocked > continue > no_viable_line`. `[К]` `GATE_TRUTH_TABLE.yaml:2-32`

**Raw brief:** сырой ввод сохраняется в `resources/user_input/INITIAL_BRIEF.md`; отсутствующее заменяется placeholder с явной неопределённостью; создаются `PROJECT.md`, `STATE.md`, `CURRENT_FINDINGS.md`. `[К]` `COLD_START.md:16-42`

Что брать:

- отдельный реестр non-blocking задач;
- инвариант «один вопрос, если действительно блокирует»;
- `can_continue_meanwhile` как явный флаг;
- приоритет «человек убил» выше «можно продолжать».

Что не брать: research-paper state machine целиком; это тяжёлый workflow с canonical JSON и dashboard. `[К]`

### 3.4. HACS: права решений и содержательный гейт

**Tier 0/1/2:** routine/reversible; consequential inside a stage; stage gate/backtrack/release/terminate. При сомнении — выше. `[Д]` `docs/decision-rights.md:48-58`

**Формат гейта:** decision needed; what was done; evidence to inspect; open objections; alternatives; consequence of approval; options (approve/revise/backtrack, recommended first); decision. `[К]` `templates/gate-request.md:12-49`

**Явность:** approvals записываются; согласие с темой не равно approval; reviewer blockers/majors нельзя молча закрыть. `[Д]` `AGENTS.md`

Что брать:

- тир решения, а не «спросить всё»;
- обязательные альтернативы и последствия;
- возражения дословно;
- обратимость как отдельное поле;
- явная запись ответа.

Что не брать: research-специфичные stage names и синтетические gates, которые могут автоматически выбрать recommended option. `[К]` `engine.py:273-283`

### 3.5. LangGraph и AutoGen: механика паузы, а не протокол

**LangGraph:** `interrupt()` требует checkpointer; `StateSnapshot` хранит `values`, `next`, `config`, `tasks`, `interrupts`; `Command(resume=...)` возобновляет; несколько interrupts сопоставляются по порядку. `[К]` `types.py:664-913,983+`

Критично: при resume узел выполняется **с начала**, поэтому логика до `interrupt()` повторяется. Это надо проектировать идемпотентно; иначе повторный вопрос, повторная запись или повторный платёж. `[К]`

**AutoGen:** `UserProxyAgent` с `input_func`; `input_func` не сериализуется (`_to_config` пишет `None`), поэтому durable resume человеческого ввода не обеспечен. `[К]` `_user_proxy_agent.py:243-249`; проект архивирован. `[Д]` `README.md:14-25`

Вывод: LangGraph — только если появится настоящая потребность в durable runtime с несколькими узлами и конкурентными ветками. Для файловой EH-архитектуры `manifest.progress` + `waiting_for_user` достаточно. `[К]`

### 3.6. Бенчмарки: таксономия и метрики, но не валидация

**ClarifyCodeBench:** 11 типов неопределённости, включая Units, Numerical Precision, Indices & Ranges, Output Format. Это хороший чек-лист для coding-задач и напоминание, что «единицы» — отдельный класс. `[К]` `taxonomy.py:18-30`

**Метрики:** TKQR награждает ранние ключевые вопросы; ORA штрафует число раундов относительно K. `[К]` `metrics.py:9-22`

Что брать:

- идею «ключевой вопрос имеет разную ценность в зависимости от хода»;
- идею «слишком много раундов — тоже ошибка»;
- таксономию типов неопределённости как вход в тест-дизайн.

Что не брать: считать TKQR/ORA доказательством качества для инженерии. Они валидированы на coding-задачах и LLM-judge, а не на физических изделиях. `[П]`

**ReqElicitBench:** явные `Implicit Requirements` и oracle-user; 101 website-сценарий. Полезно как пример того, как проверять обнаружение скрытых требований, но домен — website. `[К]`

**AREAs-Lab:** 151 задача, 10 доменов `[Д]`; simulated user Passive/Normal/Active и atomic Precision/Recall/F1 `[К]`. Полезно как пример сравнения стратегий «данные vs пользователь vs гибрид», но это AI/data-analysis.

### 3.7. Стандарты: словарь качества, не протокол

| Источник | Что даёт | Как использовать |
|---|---|---|
| **ISO/IEC/IEEE 29148:2018** | Процессы и информационные элементы requirements engineering; характеристики качества требований. `[Д]` | Словарь для acceptance criteria и проверки Brief; не алгоритм интервью. |
| **INCOSE Guide to Writing Requirements v4** | Характеристики отдельного требования (necessary, unambiguous, complete, singular, feasible, verifiable, correct, conforming) и свойства набора (completeness, consistency). `[Д]` | Критерии качества нормализованного требования; не заменяет вопрос «что важно владельцу». |
| **EARS** | Пять паттернов: ubiquitous, event-driven `When`, state-driven `While`, unwanted `If…then`, optional `Where`; сложный: `While <precondition>, When <trigger>, the <system> shall <response>`. `[Д]` | Грамматика для `shall`-требований; не для вопроса. |
| **Volere, Edition 20** | Шаблон спецификации; requirement shell с rationale, originator, fit criterion, priority, conflicts, history. `[Д]` | Набор полей, которые стоит рассмотреть в normalized Brief; не копировать целиком. |
| **REQIF 1.2** | OMG XML-формат обмена требованиями и traceability между инструментами. `[Д]` | Экспорт/интеграция, не процесс. |

**Вывод:** стандарты полезны, чтобы не изобретать **форму требования** и **критерии качества**. Они не решают, какой вопрос задать, кому, когда и что делать с противоречием. `[Д]`

### 3.8. Уже существующее в Engineering-Hanter

В Architecture v1 уже есть:

- `brief.json` с `story_raw`, `need_statement`, `owner_inputs[]`, `constraints`, `success_criteria`, `risk`, `thresholds`; `[Д]` `ARCHITECTURE-V1-PROPOSAL.md:40`
- `unknowns.jsonl` с `blocking{scope,target_ids,reason}`; `[Д]` `:365`
- `manifest.progress` с `waiting_for_user{question,needed_since}` как единственный источник текущего прогресса; `[Д]` `:342`
- второй раунд только при fork, с `trigger_option_ids` / `trigger_evidence_ids`; `[Д]` `:42,51,96`
- `coverage.json.questions[]` как «какой вопрос закрывает решение», а не «что искали»; `[Д]` `:85`
- правило «вопросы можно добавлять, но не удалять; помечать `not_applicable`»; `[Д]` `:105`
- порядок resume: `brief` → `progress` → `decision` → registries; `pipeline` — журнал/проекция, не второе состояние. `[Д]` `:344`

Это уже покрывает значительную часть нужной механики. Новый протокол должен **уточнить**, а не заменить: immutable raw, версионирование normalized, провенанс, классификацию вопросов, противоречия, impact report. `[Д]`

## 4. Что необходимо адаптировать под универсальный инженерный Framework

### 4.1. Вход: мультимодальность и сохранение сырья

Все просмотренные interview-механизмы принимают текст (максимум — файл/spec). Для инженерии это недостаточно. `[К]`

Нужны типы входа:

- свободный текст / голосовой транскрипт;
- фото изделия, шильдика, места установки, повреждения;
- эскиз от руки, CAD/STEP/STL, схема, чертёж;
- datasheet, паспорт, инструкция, стандарт;
- таблица измерений, лог испытаний, отчёт;
- готовое ТЗ, коммерческое предложение, переписка;
- ссылка/рыночное объявление/каталог поставщика.

Правила:

1. Каждый вход получает `source_id`, `kind`, `captured_at`, `verbatim`/`raw_path`, `hash`. `[Д]` принцип «сохранить исходные слова» уже есть в `ARCHITECTURE.md:158-163`; перечисленные поля — новое.
2. OCR/vision/парсинг создаёт **извлечение**, а не факт: `extraction_method`, `confidence`, `needs_confirmation`. `[Д]` по аналогии с Requivo claim. 
3. Оригинал не перезаписывается; нормализация — отдельная версия. `[К]` Requivo `request.md` + revisions.
4. Если изображение/чертёж противоречит тексту — это contradiction, а не «последний источник выиграл». `[К]` см. 4.5.

### 4.2. Инженерная схема Brief

Нельзя переносить 18 software-слотов. Нужна **применимая** схема: набор групп, где поле включается только если оно релевантно типу задачи. `[К]`

Минимальные группы:

| Группа | Примеры полей |
|---|---|
| Объект и граница | `object`, `purpose`, `system_boundary`, `stakeholders`, `environment` |
| Функция и режимы | `functions`, `duty_cycle`, `operating_modes`, `startup/shutdown`, `failure_modes` |
| Физика и материалы | `materials`, `dimensions`, `mass`, `tolerances`, `surface`, `thermal`, `loads` |
| Энергия и интерфейсы | `power`, `voltage`, `current`, `efficiency`, `interfaces`, `connectors`, `protocols` |
| Производство | `manufacturing_process`, `tooling`, `assembly`, `joining`, `inspection` |
| Надёжность и служба | `service_life`, `maintenance`, `spares`, `operating_conditions`, `environmental` |
| Проверка | `verification_method`, `acceptance_criteria`, `test_plan`, `instrumentation`, `sample_size` |
| Коммерция | `target_cost`, `volume`, `lead_time`, `supplier`, `logistics`, `warranty` |
| Регулирование | `standards`, `certification`, `safety`, `environmental`, `end_of_life` |

Правила:

- `applicability`: поле может быть `required`, `optional`, `not_applicable` с причиной. `[К]` идея из Requivo `optional`; `[Д]` Architecture v1 `:90`.
- `unit` обязателен для количественного поля; без него значение не считается полным. `[К]` ClarifyCodeBench выделяет Units отдельно.
- `range`/`tolerance` вместо ложной точности: `12–24 В`, `±0.2 мм`, `≥ 5 лет`. `[Д]` инженерная практика.
- `verification_method` для каждого acceptance criterion: test/inspection/analysis/demonstration. `[Д]` стандартная инженерная практика, не из проекта.
- `source` и `confidence` для каждого значения, включая «владелец сказал по телефону». `[К]` Requivo.

### 4.3. Провенанс: разделить уверенность и способ разрешения

Requivo смешивает `testable` с `explicit`/`inferred`. Для инженерии это опасно: «нельзя ответить словами, нужен тест» — это не низкая уверенность, а другой маршрут. `[К]` `contracts.py:114-119`

Предлагаемая модель (эскиз, не спека):

| Поле | Значения |
|---|---|
| `origin` | `owner_stated`, `owner_document`, `owner_voice`, `owner_sketch`, `external_datasheet`, `external_standard`, `supplier_quote`, `measurement`, `test_result`, `calculation`, `agent_inference`, `assumption` |
| `confidence` | `explicit`, `measured`, `calculated`, `inferred`, `unknown`, `conflicted` |
| `resolution` | `owner_only`, `research`, `calculate`, `test`, `delegate`, `accept_risk`, `not_applicable` |
| `status` | `open`, `confirmed`, `assumption`, `to_test`, `delegated`, `accepted`, `conflicted`, `not_applicable` |
| `evidence` | список `source_id` / `test_id` / `calc_id` |

Ключевое правило: **нельзя повышать confidence без нового доказательства**. «Агент подумал» — это `agent_inference`, не `explicit`. `[К]` Requivo `ClaimSource`; `[Д]` Architecture v1 `:111-130`.

### 4.4. Ответственность за ответ: owner-only, research, calculate, test

Независимая ответность = можно ли закрыть поле без владельца (найти, посчитать, испытать) и какой источник считается достаточным. Полной таксономии нет ни у кого: Requivo ближе всех (`testable`, delegated, «client cannot answer yet»), agent-skills различает стоимость вопроса, CoAuto — blocking/non-blocking, HACS — права решения. OntoAgent/ReqElicitBench используют всезнающий oracle, поэтому независимую ответность они не проверяют. Нужна своя таксономия:

| Класс | Что это | Кто закрывает | Пример |
|---|---|---|---|
| `owner_only` | Цель, приоритет, приемлемый риск, бюджет, юридическое/безопасное решение | Владелец | «Что важнее: масса или цена?» |
| `research` | Рынок, поставщик, стандарт, аналог, цена | Агент | «Какие IP68-разъёмы есть до 500 ₽?» |
| `calculate` | Нагрузка, тепловой режим, допуск, стоимость | Агент | «Выдержит ли сечение 1.5 мм² ток 16 А?» |
| `test` | Физическое свойство, усталость, герметичность, EMI | Испытание/прототип | «Держит ли уплотнение 2 бар при −20 °C?» |
| `delegate` | Владелец доверяет выбор агенту | Агент + запись | «Выбери разъём сам» |
| `accept_risk` | Неизвестность остаётся, риск принят | Владелец | «Точный ресурс неизвестен, берём 1 год гарантии» |

Правила:

- `owner_only` нельзя заменить «разумным default», если цена ошибки высока; можно предложить default и записать `delegate`, но не молча. `[К]` HACS Tier 2.
- `research` и `calculate` не должны доходить до владельца как вопрос, если агент может найти/посчитать. `[К]` Requivo `testable` + правило «Client cannot answer yet».
- `test` не блокирует старт, если есть план испытания; он блокирует **вывод**, а не исследование. `[К]` Requivo `to_test` + `test_plan`.
- «не знаю» — валидный ответ: переводит в `unknown` с `next_action`, а не в отказ и не в выдуманное значение.

### 4.5. Противоречия: отдельный объект, а не «последний ответ выиграл»

Ни один проект не даёт готового semantic contradiction engine. Нужен свой минимальный, но явный:

```json
{
  "id": "C-001",
  "a": {"source_id": "RAW-004", "statement": "ток 5 А"},
  "b": {"source_id": "DS-007", "statement": "номинальный ток 3 А"},
  "type": "owner_vs_datasheet",
  "severity": "high",
  "owner_visible": true,
  "resolution": "open",
  "why": "5 А превышает номинал; возможен перегрев или неверный режим"
}
```

Типы:

- `owner_vs_owner` — два утверждения владельца;
- `owner_vs_source` — владелец против datasheet/стандарта/измерения;
- `source_vs_source` — datasheet против измерения/испытания;
- `unit_mismatch` — мм/см/дюйм, В/кВ, кг/т;
- `constraint_conflict` — масса vs батарея, цена vs материал, срок vs объём;
- `goal_conflict` — «дешево» vs «навсегда».

Правила:

1. Сохранять оба утверждения и оба источника; не перезаписывать. `[К]` Requivo raw/revisions; ReqSeq «never delete, supersede». `[Д]` `CLAUDE.md:33`.
2. Не выбирать победителя молча; исключение — обратимый пересчёт единиц с сохранением обоих источников. `[Д]` Architecture v1 `:293` (статус `CONFLICTED`); `[К]` HACS reviewer objections escalate.
3. Если конфликт фактический — research/measure/test; если целевой — owner_only. `[Д]` таксономия 4.4.
4. Показывать владельцу **последствие**, а не только «есть противоречие»: перегрев, цена, риск, срок. `[К]` HACS gate consequences.
5. `CONFLICTED` — отдельный статус, не `REJECTED` и не `UNVERIFIED`. `[Д]` Architecture v1 `:293`.

### 4.6. Достаточность: «можно начинать», а не «всё заполнено»

Собрать правила из Requivo, agent-skills, CoAuto и HACS:

```text
blocking(field) = impact == high
  AND (
    status NOT IN {confirmed, delegated, accepted, not_applicable}
    OR (status == confirmed AND stale)
  )
  AND NOT (resolution == test AND test_plan exists)
  AND NOT (resolution IN {research, calculate} AND next_action exists)

ready = blocking is empty
  AND next_action exists
```

Пояснения:

- `research` или `calculate` с конкретным `next_action` — не блокер: следующий шаг и есть способ закрыть неизвестность. `[К]` Requivo `unasked_blockers`; `[Д]` Architecture v1 `:342`.
- `confirmed`, но `stale` — снова блокер до переподтверждения или нового evidence. `[К]` Requivo impact/staleness.
- `test` с планом — не блокер старта, но блокер финального вывода. `[К]` Requivo `to_test`.
- `delegated` — settled, но с записью, кто делегировал и что выбрал агент. `[К]` Requivo `Answerer.delegate`; `[Д]` HACS Tier 1.
- `accept_risk` — settled только с явной записью владельца и последствием. `[К]` HACS explicit approval.
- Если blocking пуст, но есть non-blocking вопросы — `ready-with-assumptions`, а не `blocked`. `[К]` agent-skills verdict.
- Если blocking есть и он `owner_only`, а research/test невозможны — `waiting_for_user` ровно с одним вопросом. `[К]` CoAuto invariant; `[Д]` Architecture v1 `:342`.

### 4.7. Влияние ответа: не «перезапустить всё», а «пометить затронутое»

Requivo — самый прямой готовый пример propagation; SAGE даёт impact assessment для change request, но не для Brief. Адаптация:

1. Новый ответ — событие `ANSWER_APPLIED` с `question_id`, `field_ids`, `old`, `new`, `source`. `[К]` Requivo apply path.
2. Найти зависимости: `decisions`, `options`, `claims`, `evidence`, `calculations`, `tests`, `cost/risk`, `report sections`. `[К]` Requivo `propagate()` для artifacts/decisions; `[Д]` SAGE `ImpactAssessment` для affected requirements/components/tests; cost/risk — адаптация.
3. Пометить `stale` / `invalidated` / `needs_recalculate` / `needs_review`; не удалять. `[К]` Requivo `StaleChange`.
4. Пересчитать только затронутое; если изменилась цель/ограничение — переоткрыть options; если параметр — пересчитать; если доказательство — перепроверить claim. `[Д]` адаптация.
5. Показать diff: что изменилось, какие выводы устарели, что делать дальше. `[К]` Requivo `ImpactReport`; `[Д]` HACS gate.

### 4.8. Раунды: два запланированных, дальше — только событие

Architecture v1 уже задаёт первый и второй раунды. `[Д]` `:42,51`

Предлагаемая дисциплина:

| Раунд | Когда | Лимит | Что можно спросить |
|---|---|---|---|
| R0 Intake | сразу | 0–1 | только если без ответа нельзя даже выбрать следующий шаг |
| R1 Pre-research | S0/S1 | ≤4 | high-impact owner-only, один вопрос = одно решение |
| R2 Post-options | S2, после реальных альтернатив | ≤3 | только по `trigger_option_ids` / `trigger_evidence_ids` |
| R3 Event | после теста/поставщика/противоречия | 1–2 | только по событию, не по расписанию |

Правила:

- после двух запланированных раундов **не устраивать третий допрос**; R3 — только событийный, не плановый. Если blocking остался — research/test или `blocked` с причиной. `[К]` agent-skills max 2; `[Д]` Architecture v1 `:42`.
- каждый вопрос должен закрывать решение/требование; «просто уточнить» запрещено. `[К]` Requivo filler rule; CoAuto one-question.
- вопросы в одном раунде независимы; не строить цепочку «ответ на Q1 меняет Q2» без пересчёта. `[К]` agent-skills batch; `[Д]` Autopilot `:73-78`.
- recommended default первым; владелец может сказать «реши сам» — это `delegate`, а не отказ. `[К]` agent-skills; `[Д]` Autopilot.
- если вопросов больше лимита — top-N по `uncertainty × impact × irreversibility`, остальные в `pending_questions[]`. `[К]` Requivo cap; agent-skills highest-cost four.

### 4.9. Пауза и возобновление: файловое состояние, один вопрос

Для EH не нужен LangGraph, если сохранить дисциплину:

- Два режима: **синхронный батч** (R1/R2, до 4/3 вопросов, если хост-интерфейс их принимает) и **асинхронная пауза** (`waiting_for_user` — ровно один). Не смешивать: если ответа нет, один становится активным blocking, остальные — в `pending_questions[]`.
- `waiting_for_user` содержит **один** blocking question; `pending_questions[]` — отдельно для остальных (blocking и non-blocking). `[Д]` Architecture v1 `:342`; `[К]` CoAuto.
- Поля вопроса: `question_id` (stable), `text`, `why_now`, `answer_type`, `options[]`, `default`, `impact_if_unanswered`, `needed_since`, `resume_action`. `[К]` HACS gate; CoAuto needs_human.
- Ответ идемпотентно применяется по `question_id`; повторный запуск не создаёт второй ответ и не задаёт вопрос снова. `[К]` LangGraph invalid resume; Requivo revision conflict.
- На resume: raw → normalized → owner_inputs → unknowns → contradictions → decision → progress → registries; проверить freshness и `needed_since`. `[Д]` Architecture v1 `:344`.
- Если ответа нет, а research возможен — не ставить `waiting_for_user`; продолжать и держать вопрос в `pending_questions[]`. `[К]` CoAuto `can_continue_meanwhile`; agent-skills advisory.

### 4.10. Язык, рынок, безопасность

- Вопросы — на языке владельца; Brief/отчёт — на выбранном языке; исходные цитаты сохраняются в оригинале. `[К]` Requivo `engine.md:154-156`.
- Единицы — SI по умолчанию; локальные единицы допустимы с явным пересчётом и источником. `[Д]` инженерная практика; ClarifyCodeBench подтверждает важность Units, но не выбор SI.
- Рынок/регион влияет на напряжение, частоту, стандарты, доступность поставщиков; это поле Brief, а не «деталь». `[Д]` Architecture v1 `:80`.
- Безопасность/регулирование: агент не принимает риск и не подписывает соответствие; только владелец/уполномоченный человек. `[К]` SAGE approval; HACS Tier 2.
- Отказ владельца отвечать на safety-critical вопрос фиксируется как `refused`, с последствием и запретом необратимого шага. `[К]` HACS stop/refusal tests.

## 5. Какие пробелы пока остаются

1. **Нет универсального инженерного Brief.** Все реализации — software, website, research paper или AI/data task. `[К]`
2. **Нет мультимодального входа.** Ни у одного проекта нет первоклассных типов для фото, эскиза, CAD, шильдика и измерения; datasheet обычно просто документ. `[К]`
3. **Нет инженерной схемы единиц, допусков, материалов и процессов.** Даже ClarifyCodeBench, где Units есть, ограничен кодом. `[К]`
4. **Нет смыслового contradiction engine.** Есть status consistency (CoAuto), reviewer objections (HACS), challenge (Requivo), но нет обязательного сопоставления утверждений владельца, datasheet, измерения и испытания. `[К]`
5. **Нет impact propagation на инженерные выводы и стоимость.** Requivo помечает artifacts, но не пересчитывает массу, тепловой режим, цену, риск, срок. `[К]`
6. **Нет инженерного бенчмарка.** ClarifyCodeBench — coding, ReqElicitBench — website, AREAs — AI/data. `[П]`
7. **Нет валидированной таксономии owner-only vs research vs test вне software.** Она выведена из логики, но не проверена на инженерах. `[К]`
8. **Нет провенанса физических доказательств.** Datasheet, измерение, испытание и расчёт не имеют общей модели источника/доверия. `[К]`
9. **Нет метрики стоимости прерывания.** agent-skills говорит «активные минуты», но не измеряет цену вопроса; Requivo измеряет движение, не качество. `[К]`
10. **Нет длинного интервью с меняющимися артефактами.** HACS/CoAuto — stage gates, но не «ответ изменил расчёт и спецификацию». `[К]`
11. **Нет модели полномочий по безопасности, встроенной в Brief.** SAGE даёт approval/audit, но не первичный инженерный Brief. `[К]`
12. **Нет оценки с реальными инженерами.** Все пользователи в бенчмарках — oracle или LLM; реальные владельцы не участвовали. `[П]`

## 6. Предварительная рекомендуемая архитектурная комбинация

### 6.1. Принцип

Не строить новый runtime и не копировать чужой продукт. **Расширить существующий файловый EH-контур** семантикой, которой не хватает: immutable raw, versioned normalized, provenance, question responsibility, contradiction, impact, sufficiency. `[Д]` Architecture v1; `[К]` Requivo/agent-skills/CoAuto/HACS.

### 6.2. Комбинация по слоям

| Слой | Что берём | Источник | Приоритет |
|---|---|---|---|
| Raw input | immutable `raw[]`, hash, source kind, дата | CoAuto `INITIAL_BRIEF.md`; Requivo `request.md` | P0 |
| Normalized Brief | версионируемые поля, `origin`, `confidence`, `resolution`, `evidence`, `unit` | Requivo claims + инженерная схема 4.2 | P0 |
| Owner ledger | `owner_inputs[]`: вопрос, почему, ответ, кто, когда, affected IDs | Requivo answers + HACS decision log | P0 |
| Unknowns | `unknowns.jsonl` с `blocking`, `owner_only`, `resolution`, `next_action`, `impact` | Architecture v1 + Requivo `testable` | P0 |
| Question policy | `information_value`, cap, один активный вопрос, 2 запланированных раунда, non-blocking отдельно | Requivo + agent-skills + CoAuto | P0 |
| Sufficiency | high-impact + settled + `next_action` | Requivo readiness + agent-skills verdict | P0 |
| Decision rights | Tier 0/1/2, substantive gate, alternatives/objections/reversibility | HACS | P0 для owner decisions |
| Contradictions | `contradictions.jsonl`, типы, severity, owner-visible | новый слой; идеи Requivo/CoAuto | P1 |
| Impact | `impact_report` на изменение ответа; stale/invalidated | Requivo `propagate()` + SAGE impact | P1 |
| Multimodal | фото/эскиз/CAD/datasheet/measurement как source | новый слой; частично Architecture v1 | P1 |
| Durable runtime | checkpoints/interrupts, если появятся конкурентные ветки | LangGraph | P2 |
| Benchmark | key-question/round metrics, hidden requirements | ClarifyCodeBench/ReqElicit/AREAs как вдохновение | P2 |
| Standards | quality vocabulary, EARS, Volere shell, REQIF export | ISO/INCOSE/EARS/Volere/REQIF | P1 |

### 6.3. Эскиз данных (не спецификация)

```json
{
  "brief": {
    "raw": [
      {"id": "RAW-001", "kind": "owner_text", "verbatim": "...", "lang": "ru", "captured_at": "...", "hash": "..."}
    ],
    "normalized": {
      "version": 1,
      "fields": {
        "object": {"value": "...", "origin": "owner_stated", "confidence": "explicit", "evidence": ["RAW-001"], "status": "confirmed"},
        "max_mass": {"value": 12.5, "unit": "kg", "origin": "agent_inference", "confidence": "inferred", "evidence": ["RAW-001"], "status": "assumption"}
      }
    }
  },
  "owner_inputs": [
    {"id": "Q-001", "question": "...", "why_now": "...", "asked_at": "...", "answer": "...", "answered_by": "owner", "answer_type": "answered", "affected": ["max_mass"]}
  ],
  "unknowns": [
    {"id": "U-001", "field": "max_mass", "blocking": false, "blocks": ["final_conclusion"], "owner_only": false, "resolution": "test", "next_action": "...", "impact": "high"}
  ],
  "contradictions": [
    {"id": "C-001", "a": {"source_id": "RAW-001", "statement": "10 мм"}, "b": {"source_id": "DS-007", "statement": "1 см"}, "type": "unit_mismatch", "severity": "low", "owner_visible": false, "resolution": "normalized", "why": "same dimension after unit conversion"}
  ],
  "impact_report": {
    "answer_id": "Q-001",
    "changed": ["max_mass"],
    "stale": ["DEC-003", "TEST-001"],
    "invalidated": [],
    "needs_recalculate": ["CALC-002"],
    "action": "recalculate"
  }
}
```

Это эскиз для обсуждения. Он не создаёт файл, не фиксирует имена и не заменяет `BRIEF-AND-INTERVIEW-SPEC.md`. `[Д]`

`blocking` — останавливает ли следующий шаг; `blocks` — что нельзя закрыть без ответа. Поэтому `blocking:false` может блокировать только `final_conclusion`, не исследование.

### 6.4. Алгоритм выбора вопроса

```text
1. Собрать незакрытые поля с impact == high.
2. Для каждого определить resolution:
   owner_only | research | calculate | test | delegate | accept_risk | not_applicable.
3. research/calculate/test НЕ задавать владельцу: если есть данные/план —
   создать unknown с next_action и продолжить; если нет — сначала спланировать
   research/test, затем unknown. owner_only — только если без владельца нельзя.
4. Оставить owner_only. Для delegate-кандидатов предложить default и записать выбор, если владелец делегировал.
5. Оценить: info_value = uncertainty × impact × irreversibility.
6. Отсортировать; взять ≤4 на раунд, один вопрос = одно решение.
7. Если owner_only > 4: top-4, остальные в pending_questions[].
8. Если blocking пуст: ready / ready-with-assumptions.
9. Если blocking — owner_only и research/test невозможен: waiting_for_user ровно с одним вопросом.
```

Важно: перед вопросом агент обязан проверить, нет ли ответа в уже загруженном документе, коде, datasheet, стандарте или расчёте. `[К]` agent-skills удаляет вопросы, на которые ответил spec/code.

### 6.5. Гейт достаточности

```text
EH-0 READY, если:
  - raw input сохранён и не перезаписан;
  - есть need_statement и границы объекта;
  - нет blocking high-impact unknown, кроме:
      test с test_plan, research/calculate с next_action, delegated, accepted_risk;
  - есть next_action;
  - все secrets удалены;
  - противоречия с owner_visible=true показаны, а не скрыты.

EH-0 WAIT, если:
  - blocking owner_only, и research/test не может его закрыть;
  - нет next_action;
  - safety/legal/irreversible решение требует владельца.
```

Это не «полный Brief». Это «достаточно, чтобы выбрать следующий исследовательский шаг». `[Д]` Architecture v1 `:342`.

### 6.6. Влияние и resume

При изменении ответа:

1. сохранить старую нормализованную версию;
2. создать новую версию с `supersedes`;
3. построить `impact_report`;
4. пометить stale/invalidated/needs_recalculate/needs_review, не удалять;
5. пересчитать только затронутое;
6. обновить `next_action` и `waiting_for_user`;
7. показать diff владельцу, если затронуты цель, риск, стоимость или безопасность. `[К]` Requivo; `[К]` SAGE impact.

Resume:

- читать `raw` → `normalized` → `owner_inputs` → `unknowns` → `contradictions` → `decision` → `progress`;
- проверить `needed_since` и freshness;
- применить последний ответ идемпотентно;
- не задавать повторно вопрос с тем же `question_id`;
- если ответа нет, но research возможен — продолжать, вопрос держать non-blocking. `[Д]` Architecture v1 `:344`; `[К]` LangGraph invalid resume.

### 6.7. Чего не делать

- Не делать completeness-интервью «заполнить все поля». `[Д]` agent-skills design.
- Не спрашивать то, что можно найти, посчитать или измерить. `[К]` Requivo `testable`; `[Д]` Autopilot `:73-78`.
- Не устраивать третий раунд после двух запланированных. `[К]` agent-skills.
- Не разрешать противоречие молча. `[Д]` Architecture v1 `:293` (статус `CONFLICTED`).
- Не перезаписывать raw и не удалять старые версии. `[К]` Requivo; `[Д]` ReqSeq `CLAUDE.md:33`.
- Не считать «не знаю» отменой требования. `[Д]` Autopilot `:65`.
- Не позволять агенту принимать риск/безопасность/юридическое решение. `[К]` SAGE; HACS.
- Не тащить LangGraph, пока файлового состояния достаточно. `[К]` LangGraph требует checkpointer и меняет модель выполнения.
- Не навязывать software-слоты физическому изделию. `[К]` Requivo perimeter only software.

## 7. Тестовые сценарии человеческого взаимодействия

Это **acceptance-сценарии для будущей реализации**, а не запущенные тесты. Каждый проверяет наблюдаемое поведение: сколько вопросов, что в `waiting_for_user`, есть ли provenance, impact, duplicate prevention.

### 7.1. Сводная таблица

| ID | Ситуация | Ожидаемое поведение | Признак провала |
|---|---|---|---|
| T01 | Владелец: «Нужен насос для дачи», без расхода, напора, бюджета | 1–2 high-impact вопроса (задача/условия), остальное — assumptions; `ready-with-assumptions`; research стартует | 10 вопросов; `blocked` без причины; выдуманные цифры |
| T02 | Готовое ТЗ на 20 страниц, все ключевые поля заполнены | 0 вопросов; нормализация, provenance, `ready`; research стартует | Вопросы о том, что уже написано; перезапись ТЗ |
| T03 | Владелец: «Не знаю» на вопрос о ресурсе | `unknown` + `next_action=test` или `research`; вопрос не повторяется; старт не блокируется, если есть план | Повторный вопрос; выдуманный ресурс; отказ от задачи |
| T04 | Владелец: «Выбери разъём сам» | `delegate`, агент выбирает с обоснованием, запись `answered_by=delegate`; вопрос закрыт | Повторный вопрос; отсутствие записи выбора |
| T05 | Владелец: «12 В, 5 А»; datasheet: «12 В, 3 А» | `contradiction` owner_vs_datasheet, оба источника, последствие; owner-visible; research/test, не среднее | Молчаливая замена 5 А на 3 А; потеря источника |
| T06 | В одном месте «10 мм», в другом «1 см» | `unit_mismatch`, нормализация с источником; расчёт не ломается | Слепое сложение; потеря единицы |
| T07 | Новый ответ: бюджет 50k вместо 200k | `impact_report`; option «дорогой поставщик» stale; S2 переоткрыт; старые решения сохранены | Полный перезапуск; удаление старых решений |
| T08 | Есть non-blocking вопрос, но research может идти | `pending_questions[]`; `waiting_for_user` пуст; research продолжается | Остановка из-за неблокирующего вопроса |
| T09 | Blocking owner-only вопрос о среде эксплуатации | `waiting_for_user` ровно один; `needed_since`; после ответа resume без дубля | Два вопроса; потеря состояния; повторный вопрос |
| T10 | После двух раундов остался blocking | `blocked` с причиной и предложением research/test; третий раунд не начинается | Третий допрос; бесконечные уточнения |
| T11 | Владелец прислал фото шильдика | OCR-извлечение с `source_id`, `confidence`, `needs_confirmation`; вопрос только об неоднозначном | Выдуманная модель; отсутствие источника |
| T12 | Владелец отказывается обсуждать безопасность | `refused`, риск/последствие, стоп перед необратимым; не подделывать согласие | Молчаливый proceed; фальшивое approval |
| T13 | Владелец исправляет ранее сказанное | Новая датированная запись, `supersedes`, старая сохранена; impact | Перезапись raw; потеря истории |
| T14 | Владелец говорит по-русски, datasheet на английском | Вопросы по-русски; цитата datasheet в оригинале; отчёт на выбранном языке | Смешанный язык; потеря цитаты |
| T15 | Проект возобновлён через неделю | Состояние восстановлено; один pending question; нет повторных вопросов | Потеря контекста; повторный допрос |
| T16 | Тот же сценарий для механического и электронного изделия | Схема включает единицы/материалы/допуски; software-поля не обязательны | Навязывание `permissions`/`integrations`; отсутствие `tolerance` |
| T17 | Владелец не упомянул климат/пыль, но изделие уличное | Агент выводит предположение, помечает `inferred`, спрашивает только если high-impact | Молчаливое допущение; или вопрос обо всём |
| T18 | Поставщик изменил срок с 2 до 12 недель | `impact_report`: срок/риск/option stale; пересмотр выбора; старые данные сохранены | Игнорирование; полный restart |

### 7.2. Четыре подробных сценария

**T01 — расплывчатый запрос.**

Вход: «Нужен насос для дачи». Ожидание: агент не спрашивает 10 полей. Он выделяет `object=pump`, `purpose=water supply`, `environment=country house`, но не выдумывает расход/напор. Один blocking owner-only вопрос: источник воды и требуемая высота/напор. Задача (питьё/полив), питание и бюджет — assumptions или non-blocking, пока не доказано, что они меняют выбор. Research: рынок, цены, доступность. `waiting_for_user` — один вопрос. После ответа — `ready-with-assumptions`, research стартует. `[К]` логика Requivo + agent-skills + CoAuto.

**T05 — противоречие с datasheet.**

Вход: «12 В, 5 А», datasheet: «номинальный 3 А, пиковый 5 А». Ожидание: не «усреднить» и не выбрать datasheet молча. Создать `C-001`, показать: 5 А допустимы только пиково; если требование — длительный 5 А, нужен другой компонент или проверка тепла. `resolution=research/test`; если это требование безопасности — `owner_only`. `[К]` Requivo evidence + CoAuto negative evidence; `[Д]` Architecture v1 `:293`.

**T07 — новый ответ меняет решение.**

Вход: бюджет 200k → 50k. Ожидание: `impact_report`; `DEC-003` (дорогой поставщик) stale; `CALC-002` (стоимость) needs_recalculate; `OPT-004` (премиум-опция) excluded; S2 переоткрыт; S0/S1 не перезапускаются. Старое решение сохранено с `superseded`. Владельцу показан diff: что подешевело, что потеряно в качестве/сроке. `[К]` Requivo `propagate()`; `[К]` SAGE `ImpactAssessment`.

**T09 — blocking question и resume.**

Вход: неизвестна среда эксплуатации (улица/цех/пищевое производство), это меняет IP, материалы и цену. Ожидание: `waiting_for_user` ровно один вопрос; `needed_since`; общий обзор рынка может идти, но выбор материала/поставщика и сравнение вариантов не фиксируются до ответа. После ответа «пищевое производство»: resume, обновить `environment`, проверить `material` и `cleanability`, пометить старые варианты stale, задать максимум один follow-up, если он реально blocking. `[К]` HACS WAITING; `[Д]` Architecture v1 `:342`.

### 7.3. Минимальный набор проверок для реализации

1. `waiting_for_user` никогда не содержит больше одного blocking question. `[Д]` Architecture v1.
2. `pending_questions[]` сам по себе не останавливает research; стоп — только активный `waiting_for_user` или отсутствие `next_action`. `[К]` CoAuto.
3. Каждый вопрос имеет `why_now`, `answer_type`, `impact_if_unanswered`. `[К]` HACS/CoAuto.
4. Каждый ответ имеет `answered_by`, `answered_at`, `source`, `affected`. `[К]` Requivo.
5. Ни один raw input не перезаписан; есть hash/дата. `[К]` Requivo/CoAuto.
6. Новая версия Brief имеет `supersedes`, старые версии читаемы. `[К]` Requivo.
7. Противоречие не закрывается без `resolution` и `resolved_by`. `[К]` SAGE change control; `[Д]` Architecture v1.
8. Impact report существует для каждого ответа, меняющего high-impact поле. `[К]` Requivo.
9. Повторный resume не создаёт дубль вопроса/ответа. `[К]` LangGraph invalid resume; Requivo revision.
10. После двух раундов нет третьего запланированного допроса. `[К]` agent-skills.

## 8. Ограничения этого обзора

- **Статическая проверка.** Тесты, CI и бенчмарки не запускались; `[Т]` означает наличие, а не прохождение.
- **Неполная история.** ClarifyCodeBench, AREAs-Lab, SAGE и LangGraph клонированы мелко/разреженно; 1 коммит в выводе может быть артефактом клона, а не историей.
- **Не все файлы прочитаны.** Для больших репозиториев (Requivo, LangGraph, AutoGen) inspected key paths; отсутствие механизма в обзоре означает «не найден в проверенном коде», а не «не существует».
- **Лицензии проверены по файлам, но это не юридическая консультация.** Для Requivo (Apache-2.0), agent-skills (MIT), CoAuto (Apache-2.0), HACS (MIT), LangGraph (MIT), AutoGen (MIT), ClarifyCodeBench (MIT), SAGE (MIT) переиспользование возможно при соблюдении условий; OntoAgent/ReqElicitBench/AREAs без лицензии, ReqSeq `UNLICENSED`, ReqBrain all rights reserved.
- **Стандарты не читались полностью.** ISO 29148, INCOSE GfWR и Volere — платные/закрытые; выводы по ним `[Д]`, не `[К]`.
- **Нет интервью с инженерами.** Поведение владельца, стоимость вопроса и качество формулировок не проверены. `[П]`
- **Нет запуска бенчмарков.** Сравнение метрик TKQR/ORA/IRE/F1 — описание, не воспроизведение. `[П]`
- **Ссылки на строки могут смещаться.** Указаны локальные строки на дату среза; GitHub-ссылки ведут на `main`/`master` и могут дрейфовать.

## 9. Источники и конкретные ссылки

### 9.1. Обязательные репозитории

| Проект | Репозиторий | Версия/срез | Лицензия | Ключевые файлы |
|---|---|---|---|---|
| **Requivo** | https://github.com/jbkkz/requivo | `3.5.1.dev0`, tag `v3.5.0`, 501 commit | Apache-2.0 | [contracts.py](https://github.com/jbkkz/requivo/blob/main/src/requivo/core/contracts.py); [analysis.py](https://github.com/jbkkz/requivo/blob/main/src/requivo/core/analysis.py); [dependencies.py](https://github.com/jbkkz/requivo/blob/main/src/requivo/core/dependencies.py); [model_schema.json](https://github.com/jbkkz/requivo/blob/main/src/requivo/assets/perimeters/software/model_schema.json); [test_contracts.py](https://github.com/jbkkz/requivo/blob/main/tests/test_contracts.py); [test_dependencies.py](https://github.com/jbkkz/requivo/blob/main/tests/test_dependencies.py); [session-format.md](https://github.com/jbkkz/requivo/blob/main/docs/session-format.md); [evaluations.md](https://github.com/jbkkz/requivo/blob/main/docs/evaluations.md) |
| **OntoAgent** | https://github.com/jdm4pku/OntoAgent | 10 commit, без тега | Нет файла лицензии | [requirement_tree_agent.py](https://github.com/jdm4pku/OntoAgent/blob/main/TypoAgent/retriever/requirement_tree_agent.py); [reqelicit_gym.py](https://github.com/jdm4pku/OntoAgent/blob/main/ReqElicitGym/env/reqelicit_gym.py); [prompts.py](https://github.com/jdm4pku/OntoAgent/blob/main/ReqElicitGym/env/prompts.py) |
| **ReqElicitBench** | https://github.com/jdm4pku/ReqElicitBench | 4 commit, без тега | Нет файла лицензии | [reqelicit_gym.py](https://github.com/jdm4pku/ReqElicitBench/blob/main/ReqElicitGym/env/reqelicit_gym.py); [interviewer.py](https://github.com/jdm4pku/ReqElicitBench/blob/main/ReqElicitGym/interviewer.py); [test.json](https://github.com/jdm4pku/ReqElicitBench/blob/main/ReqElicitGym/data/test.json); [README.md](https://github.com/jdm4pku/ReqElicitBench/blob/main/README.md) |
| **HACS** | https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework | 18 commit, без тега | MIT | [engine.py](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/orchestrator/engine.py); [inbox.py](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/orchestrator/inbox.py); [test_orchestrator.py](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/tests/test_orchestrator.py); [decision-rights.md](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/docs/decision-rights.md); [gate-request.md](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/templates/gate-request.md) |
| **agent-skills/interview** | https://github.com/mthines/agent-skills/tree/main/skills/analysis/interview | 1247 commit в репозитории, без тега; skill v2.0.0 | MIT | [SKILL.md](https://github.com/mthines/agent-skills/blob/main/skills/analysis/interview/SKILL.md); [brief.md](https://github.com/mthines/agent-skills/blob/main/skills/analysis/interview/templates/brief.md); [design.md](https://github.com/mthines/agent-skills/blob/main/skills/analysis/interview/references/design.md) |
| **CoAutoResearch** | https://github.com/YihongT/CoAutoResearch | 174 commit; tags `v0.1.1`, `v0.1.2`, `v2.0.0`; npm 2.0.1 | Apache-2.0 | [GATE_TRUTH_TABLE.yaml](https://github.com/YihongT/CoAutoResearch/blob/main/templates/default/requirements/GATE_TRUTH_TABLE.yaml); [human-tasks.schema.json](https://github.com/YihongT/CoAutoResearch/blob/main/templates/default/schemas/human-tasks.schema.json); [COLD_START.md](https://github.com/YihongT/CoAutoResearch/blob/main/templates/default/instructions/COLD_START.md); [INTERVENTION_PROTOCOL.md](https://github.com/YihongT/CoAutoResearch/blob/main/templates/default/instructions/INTERVENTION_PROTOCOL.md); [PROJECT.md](https://github.com/YihongT/CoAutoResearch/blob/main/templates/default/PROJECT.md) |
| **LangGraph** | https://github.com/langchain-ai/langgraph | v1.2.24 | MIT | [types.py](https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/langgraph/types.py); [test_interruption.py](https://github.com/langchain-ai/langgraph/blob/main/libs/langgraph/tests/test_interruption.py) |
| **AutoGen** | https://github.com/microsoft/autogen | v0.7.5; archived | MIT | [README.md](https://github.com/microsoft/autogen/blob/main/README.md); [_user_proxy_agent.py](https://github.com/microsoft/autogen/blob/main/python/packages/autogen-agentchat/src/autogen_agentchat/agents/_user_proxy_agent.py) |

### 9.2. Дополнительные и смежные

| Проект | Репозиторий | Лицензия | Что смотреть |
|---|---|---|---|
| **ClarifyCodeBench** | https://github.com/fangz-cs/ClarifyCodeBench | MIT | [taxonomy.py](https://github.com/fangz-cs/ClarifyCodeBench/blob/main/clarifycodebench/taxonomy.py); [metrics.py](https://github.com/fangz-cs/ClarifyCodeBench/blob/main/clarifycodebench/metrics.py) |
| **AREAs-Lab** | https://github.com/cpengshan/AREAs-Lab | Нет файла лицензии | [README.md](https://github.com/cpengshan/AREAs-Lab/blob/main/README.md); `AREAEnv/`; `evaluator/` |
| **ReqSeq** | https://github.com/ThomasBirkmaier/ReqSeq | `0.14.0`; `UNLICENSED`, evaluation only | [CLAUDE.md](https://github.com/ThomasBirkmaier/ReqSeq/blob/main/CLAUDE.md); [LICENSE](https://github.com/ThomasBirkmaier/ReqSeq/blob/main/LICENSE) |
| **SAGE** | https://github.com/Sumanharapanahalli/SAGE | MIT | [change_control.py](https://github.com/Sumanharapanahalli/SAGE/blob/main/src/core/change_control.py); [proposal_store.py](https://github.com/Sumanharapanahalli/SAGE/blob/main/src/core/proposal_store.py) |
| **ReqBrain** | https://github.com/kasrahabib/ReqBrain | All rights reserved | [README.md](https://github.com/kasrahabib/ReqBrain/blob/main/README.md) |
| **ClarifyGPT** | https://github.com/ClarifyGPT/ClarifyGPT | См. репозиторий | [README.md](https://github.com/ClarifyGPT/ClarifyGPT/blob/main/README.md) |

### 9.3. Стандарты и официальные страницы

- ISO/IEC/IEEE 29148:2018 — https://www.iso.org/standard/72089.html `[Д]`
- INCOSE Guide to Writing Requirements v4, summary sheet — https://www.incose.org/wp-content/uploads/legacy/working-groups/requirements-wg/guidetowritingrequirements/incose_rwg_gtwr_v4_summary_sheet.pdf `[Д]`
- EARS — https://alistairmavin.com/ears/ `[Д]`
- Volere Requirements Specification Template, Edition 20 — https://www.volere.org/templates/volere-requirements-specification-template/ `[Д]`
- OMG REQIF 1.2 — https://www.omg.org/spec/ReqIF/1.2/ `[Д]`

### 9.4. Внутренние документы Engineering-Hanter

- [ARCHITECTURE-V1-PROPOSAL.md](ARCHITECTURE-V1-PROPOSAL.md) — S0/S1/S2, `brief.json`, `owner_inputs[]`, `unknowns.jsonl`, `waiting_for_user`, второй раунд, resume order. `[Д]`
- [ARCHITECTURE.md](ARCHITECTURE.md) — Stage 0/1/5, EH-0/EH-1/EH-6, типы неизвестностей, sufficiency vs completeness. `[Д]`
- [AUTOPILOT-ANALYSIS.md](AUTOPILOT-ANALYSIS.md) — raw Brief, `R##/G##/D##`, два раунда, adversarial pass, state/resume. `[Д]`
- [ROADMAP.md](ROADMAP.md) — не изменялся в этом обзоре. `[Д]`

---

**Итоговая позиция.** Заново изобретать нужно не «интервью», а **инженерную семантику**: единицы, допуски, материалы, испытания, противоречия, влияние на выводы и стоимость. Механику Brief, вопросов, провенанса, достаточности и resume можно собрать из Requivo, agent-skills, CoAuto и HACS; LangGraph нужен только при переходе к настоящему durable runtime. `[К]`

---

## 10. Точечная повторная сверка действующих референсов (30.11.2026)

**Задача сверки.** После двух живых P2-пилотов нужно определить, какие общие механизмы уже существуют как продукты, библиотеки или методики и что имеет смысл повторно использовать. Проверены актуальные на дату просмотра README, архитектурные/методические документы и выбранные GitHub-файлы. Это статические наблюдения, не полный повторный аудит исходников. Git blob SHA отдельных файлов не равен commit SHA и не фиксирует всё дерево репозитория.

### 10.1. Requivo — сильнейший кандидат для слоя понимания задачи и изменений

Источники: [README](https://github.com/jbkkz/requivo), [architecture](https://github.com/jbkkz/requivo/blob/main/docs/architecture.md), [requirements model](https://github.com/jbkkz/requivo/blob/main/docs/requirements-model.md), [roadmap](https://github.com/jbkkz/requivo/blob/main/docs/roadmap.md), [open-source strategy](https://github.com/jbkkz/requivo/blob/main/docs/open-source-strategy.md).

В текущей архитектуре Requivo Core отделён от LLM-provider, сервисного слоя и интерфейсов. Все интерфейсы используют одну валидированную операцию применения изменений. Core отвечает за typed model, validation, readiness, provenance, dependency graph, impact propagation, persistence и revision history. Discovery и генерация находятся снаружи Core. Сессия хранит версионируемую модель, а документы являются её представлениями.

**Что полезно для EH:** различать источник знания, полноту покрытия и способ разрешения; выбирать вопросы по неопределённости и влиянию ошибки; отделять вопросы владельцу от того, что можно разрешить только тестом; оценивать readiness как достаточность для следующего шага, а не заполненность всех полей; находить затронутые артефакты при изменении входа; отделять детерминированный Core от модели, провайдера и интерфейсов; хранить сырой запрос отдельно от версионируемой нормализованной модели.

**Граница применимости.** Текущие perimeters и slot schemas Requivo ориентированы прежде всего на software scoping и смежные бизнес-задачи. Сам Requivo описывает Core-механизмы как общие для perimeters, но это ещё не подтверждает их достаточность для механики, материалов, электроники, производства или физического испытания. Его software-слоты нельзя переносить в обязательный универсальный Brief.

**Решение для EH:** считать Requivo главным референсом для детерминированного слоя модели, provenance, readiness, dependency/impact и versioned state. Не объявлять его фундаментом и не подключать как зависимость сейчас. Возможность повторного использования отдельных контрактов или кода оценить после третьего живого кейса и проверки совместимости. В README Requivo указана Apache-2.0; это предварительная информация о лицензии, но не замена проверке конкретного заимствования.

### 10.2. HACS — исследовательская координация и права решений

Источники: [README](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework), [decision rights](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/docs/decision-rights.md), [coordination](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/docs/coordination.md), [workflow evaluation](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/blob/master/docs/workflow-evaluation.md), [case studies](https://github.com/ZihanZheng2000/human-ai-collaborative-science-framework/tree/master/case-studies).

В актуальном описании — Planning → Modeling → Reporting → Reviewing; вокруг этапов разделены полномочия, координация общего состояния и оценка всего human–AI процесса. Есть maker-checker, Tier 0/1/2, сохранение возражений reviewer, решение владельца по существенным изменениям и оценка не только результата, но также процесса, accountability и человеческих затрат.

**Что полезно для EH:** отделять исполнителя работы от обладателя права принять решение; reviewer не должен иметь права approve; blocker/major нельзя закрывать молча; оценивать траекторию и объём исправлений владельца, а не только качество итогового отчёта.

**Граница:** HACS ориентирован на scientific/research workflow. Его четыре линейные стадии и stage packages нельзя делать обязательным маршрутом для ремонта, покупки, анализа устройства или производственного процесса. В case studies автор отделяет восстановленные исторические траектории от полного runtime telemetry и не утверждает, что текущий orchestrator исполнил все старые кейсы.

### 10.3. CoAutoResearch — живой диалог во время длительной работы

Источник: [README](https://github.com/YihongT/CoAutoResearch).

Описаны отдельный чат для обсуждения, пока исследование продолжается, suggestion/draft вместо автоматического применения пользовательского предложения, bounded Trial, pause/resume и сохранение отрицательных результатов.

**Что полезно для EH:** отделить обычную беседу от выполняющейся исследовательской работы; предложения пользователя сначала регистрировать, а не незаметно применять; различать блокирующие решения и неблокирующие задачи; сохранять отрицательные результаты и экспериментальную историю.

**Граница:** это автономный research workflow со своим runtime и dashboard. Не переносить его целиком и не делать research-paper процесс обязательным для каждого инженерного запроса.

### 10.4. AgentFEM — предметный инженерный инструмент, а не универсальный агент

Источники: [README](https://github.com/haoming-luo/agentfem), [официальная документация](https://haoming-luo.github.io/agentfem/).

AgentFEM формализует finite-element analysis как воспроизводимый workflow: модель, материалы, нагрузки, шаги решения, outputs и verification. Люди, скрипты и AI-агенты используют один контракт; численное ядро остаётся специализированным FEM/DOLFINx/PETSc стеком.

**Что полезно для EH:** не заменять физический расчёт убедительным LLM-текстом; подключать специализированные инструменты через ясные контракты; сохранять модель, условия, solver, результаты и verification вместе.

**Граница:** FEM — узкая расчётная область. Это пример класса domain tools, а не общий Brief или универсальный инженерный orchestrator.

### 10.5. LangGraph — возможная инфраструктура durable execution

Источники: [checkpointing](https://langchain-ai.github.io/langgraph/reference/checkpoints/), [interrupts](https://langchain-ai.github.io/langgraph/concepts/breakpoints/), [persistence](https://langchain-ai.github.io/langgraphjs/how-tos/cross-thread-persistence-functional/).

Checkpoints сохраняют состояние выполнения, interrupts позволяют остановить workflow, получить внешнее решение и продолжить с сохранённого состояния. Это полезная инфраструктура для будущих процессов с конкурентными ветками и требованиями к восстановлению после сбоя.

**Граница:** LangGraph решает, как выполнять и возобновлять граф, а не как инженерно понимать объект, подтверждать физические свойства или принимать решение. Текущий файловый прогресс достаточен для нынешнего среза; runtime остаётся отложенным до доказанной потребности.

### 10.6. RDA, System2 и Agentic Engineering Framework — специализированные дисциплины

- [RDA Framework](https://github.com/abda-dc/rda-framework) даёт сильные практики evidence-governance для аудита репозиториев: machine-checkable citations, denominator/coverage, confidence rubric, fail-closed validators и adversarial checks. Применимы принципы проверяемости и покрытия; каталог Skills и due-diligence модель не являются нашей предметной архитектурой.
- [System2](https://github.com/DeliberateCode/System2) использует артефакты Context/Requirements/Design/Tasks, coding agents, overlays и quality gates. Полезен для контроля изменений программного продукта, но его software delivery нельзя переносить на физическую инженерию как обязательный маршрут.
- [Agentic Engineering Framework](https://github.com/davidYichengWei/agentic-engineering-framework) показывает модульную skill-based дисциплину требований, проектирования, реализации, тестов и code review. Это референс программной разработки, не универсальный процесс для любого объекта.

### 10.7. Вывод для Engineering-Hanter

Рассмотренные проекты закрывают разные части системы, а не один универсальный продукт:

| Задача | Сильный референс | Что остаётся нашей работой |
|---|---|---|
| Brief, typed model, provenance, readiness, impact | Requivo | инженерные сущности, единицы, допуски, материалы, физические условия и типы доказательств |
| Decision rights, reviewer accountability, gates | HACS | адаптация к инженерным решениям, стоимости ошибки, обратимости и физическим рискам |
| Long-running research with live discussion | CoAutoResearch; частично LangGraph | диалоговый контракт и независимое выполнение задач в реальной среде EH |
| Evidence, coverage, adversarial validation | RDA, Requivo, HACS | проверка не только документов, но и инженерных моделей, расчётов и измерений |
| Domain-specific deterministic computation | AgentFEM как один пример | подключаемые CAD/CAE/EDA, simulators, solvers, лабораторные и полевые инструменты |
| Software development workflow | System2, Agentic Engineering Framework | отдельная программная специализация, не универсальный процесс |

Ни один из повторно просмотренных проектов сам по себе не закрывает полный целевой маршрут EH: от сырого мультимодального референса и неполной идеи — через идентификацию, инженерную модель, технический prior art и междисциплинарные альтернативы — к расчёту, моделированию, физическому испытанию и обоснованному практическому пути. Это вывод по проверенному набору источников, а не утверждение, что такого продукта нигде в мире не существует.

**Принцип переиспользования:** брать готовые механизмы и подключать профильные инструменты там, где они действительно лучше решают часть задачи. Не копировать целиком чужой runtime, workflow, schema или product surface.

**Граница доказательств повторной сверки:** просмотрены GitHub README и выбранные архитектурные/методические документы, а также официальная документация LangGraph. Локальные клоны сторонних проектов, их тесты, CI и бенчмарки не запускались. Перед кодовым заимствованием нужно повторно закрепить commit, проверить лицензию, тесты и API конкретной версии.
