# EH-LIVE-002 — инженерный разбор GPS/LoRa/GSM-трекера для кота

**decision_id:** `DEC-EH-LIVE-002`  
**status:** `PRELIMINARY`  
**action_gate:** `blocked`  
**mode:** `analysis` · **outcome:** `inform` · **support_scope:** `P2_ENGINEERING_ANALYSIS`  
**Дата:** 2026-11-30 · **Профиль:** P2, R2/E2, электроника/радио  

> Это инженерное объяснение, а не рекомендация купить, собрать или развернуть устройство. Физических измерений нет; выбранной/ведущей опции нет. `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason=analysis`.

## 0. Краткий ответ

`DEC-EH-LIVE-002` — это `PRELIMINARY`-анализ. Ни одна архитектура не выбрана: у владельца нет проверенного прототипа, измеренной массы/автономности/дальности и текущей цены. `action_gate=blocked`, `action.type=no_action`; покупка, сборка «в железке» и field trial не авторизованы.

Инженерный вывод: **универсально лучшей архитектуры нет**. Для кейса «кот уходит и иногда возвращается через сутки, радиус 1–3 км» принципиально различаются:

- **GNSS + LoRa** — координаты на собственный приёмник/шлюз, без SIM, но с duty cycle и владельцем инфраструктуры;
- **GNSS + cellular** — широкая зона при покрытии оператора, но SIM/сервис, энергия и зависимость от сети;
- **BLE/UWB/Find My** — точный локальный поиск или крауд-сеть, но не независимая широкозонная координата;
- **store-and-forward GNSS-логгер** — запись без радио, только если кот надёжно возвращается и live-поиск не нужен;
- **hybrid** — покрывает больше отказов, но добавляет массу, объём, энергопотребление и сложность.

Практическая ценность на текущем уровне: **карта решений и план измерений**, а не готовый продукт. Следующий шаг — один: собрать стендовый прототип и измерить реальный профиль тока и выход GNSS (E1), прежде чем говорить о дальности и автономности.

## 1. Главный вывод

### 1.1. Что меняет выбор

| Вопрос владельца | Что он означает технически | Что проверить до выбора |
|---|---|---|
| Нужен live-поиск, пока кот не вернулся? | Нужен радиоканал + инфраструктура/сервис; store-and-forward не подходит | Реальное поведение кота (U-001), допустимость ожидания |
| Есть ли стабильное покрытие оператора? | GNSS+cellular может быть проще по инфраструктуре, но зависит от сети | Карта покрытия, SIM/сервис, энергия (U-004) |
| Есть ли место/питание для шлюза? | GNSS+LoRa требует приёмника/шлюза и его высоты | Дом/двор, высота, антенна, помехи (U-002) |
| Нужна ли точность «последние метры»? | BLE/UWB/Find My добавляет локальный слой, не заменяет GNSS | Наличие телефона/HomeStation, MFi/экосистема |
| Какой предел массы/комфорта? | Масса, объём и крепление могут исключить hybrid до всякой электроники | Ветеринар/владелец, breakaway (U-003) |

### 1.2. Что уже можно сказать уверенно

- На 868 МГц при +16 dBm EIRP, чувствительности −148 dBm и запасе 13 dB свободное пространство даёт около **50 dB** запаса на 3 км; это **не** измеренная дальность, а расчёт для идеализированных условий.
- При 1% duty cycle обновление раз в 60 с с 1 с airtime уже превышает 1%; обновление раз в 5 мин — около 0,33%, но всё равно превышает лимит TTN sandbox 30 с/сутки. Приватный шлюз снимает лимит TTN, но не регуляторный duty cycle.
- GNSS+LoRa и GNSS+cellular — разные системы с разными отказами; BLE/UWB/Find My не даёт независимой широкозонной координаты.
- Расчёт autonomy при 1000 мА·ч, 30 с acquisition 27 мА, 1 с TX 120 мА и 0,05 мА sleep даёт ~13 дней при фиксе раз в 5 мин и ~135 дней при фиксе раз в час; это сценарий, не измерение.

## 2. Паспорт кейса и границы

| Поле | Значение |
|---|---|
| Объект | GPS/LoRa/GSM-трекер для кота, который гуляет и иногда возвращается через сутки |
| Импортированный кейс | Радиус около 1–3 км; DIY ESP32/LoRa/GSM; низкая стоимость; Украина упомянута только во втором агенте |
| Источник кейса | README §9 проекта, историческая запись; **не** дословная запись владельца |
| Профиль | P2, R2 (электроника/радио), E2; без R3 safety/legal |
| Режим | `analysis`, `outcome=inform`; пустые `options` с причиной |
| Решение | `PRELIMINARY`, `action_gate=blocked`, `D0`; нет выбранной/ведущей опции |
| Физические данные | Отсутствуют: нет прототипа, teardown, range test, battery test, collar trial |
| Цены | Не проверены; ни одна цена не заявлена |

**Происхождение исторических чисел.** В README §9 записано, что второй агент получил Украину явно, а первому страна не задавалась. Упоминания 6000 UAH и старых моделей относятся к материалу второго агента/историческому рыночному проходу, а не к дословным словам владельца. Они **не используются** здесь как текущие факты. Старый ZIP `EH-LIVE-001` имел 8 источников, 12 Evidence, 15 Claims, 5 Unknowns, 12 VERIFIED/3 PARTIAL, coverage 71% и gate PARTIAL; это историческая метрика, не результат EH-LIVE-002.

## 3. Метод, источники и покрытие

### 3.1. Что сделано

1. Зафиксирован scope и границы R2/E2; action/buy исключён.
2. Собрано 12 источников с UTC-временем, locator, SHA-256 и политикой извлечения ([sources.jsonl](sources.jsonl)).
3. Нормализовано 17 Evidence и 21 Claim; исторические, проектные, вендорские и расчётные утверждения разделены ([evidence.jsonl](evidence.jsonl), [claims.jsonl](claims.jsonl)).
4. Выполнены только явные расчёты: FSPL, бюджет линии, duty cycle, сценарий энергии ([analysis/calculations.md](analysis/calculations.md)).
5. Разобраны архитектуры, подсистемы, BOM, план эксперимента и портфель ([analysis/](analysis/)).
6. Проведён независимый narrative-review и fresh-context review verified-claims ([reviews/ENGINEERING-REVIEW.md](reviews/ENGINEERING-REVIEW.md)).

### 3.2. Покрытие

| Вопрос | Статус | Что доказано/чего нет |
|---|---|---|
| Q-001 происхождение кейса | PASS | README-запись, исторические метрики и граница owner-verbatim разделены |
| Q-002 архитектуры | PASS | Пять семейств + RF homing/GSM-only объяснены |
| Q-003 подсистемы | PASS | GNSS, MCU, радио, питание, корпус, сервер |
| Q-004 потоки | PASS | Сигнал/данные/энергия показаны в тексте и SVG |
| Q-005 автономность | PARTIAL | Сценарий есть; измерений нет |
| Q-006 линия 1–3 км | PASS | FSPL/бюджет с явными допущениями; field-данных нет |
| Q-007 prior art | PASS | Два open-source проекта, datasheets, TTN; без патентов/teardown |
| Q-008 commercial context | PASS | Tractive/Find My как контекст, не как замена инженерии |
| Q-009 BOM | PARTIAL | Технический BOM есть; цен нет |
| Q-010 эксперимент | PARTIAL | План есть; не выполнен |
| Q-011 портфель | PASS | Read-only аудит, хэши, no-reuse |

Итог покрытия: **8 PASS, 3 PARTIAL**. Это не 100% и не должно выглядеть как 100%.

### 3.3. Ограничения источников

- S-004 (SX1276) и S-005 (MAX-M10S) — текст, извлечённый через `r.jina.ai`, а не байт-идентичные PDF; S-004 обрезан на 100 380 байт.
- S-003 (FindMyCat) и S-011 (Apple) — HTML, обрезанный на 100 000/100 002 байтах; использованы только присутствующие фрагменты.
- S-010 (Tractive) — прямой HTML вернул Cloudflare 403; сохранён текстовый extract, помеченный как manufacturer page.
- Ни один источник не является измерением собранного устройства.

### 3.4. Options

`options.json` пуст. Причина: альтернативы — архитектурные семейства, а не purchasable offers; проверенного сравнения цен/доступности нет. Фальшивые опции и синтетический `do_nothing` не создавались. Это соответствует `decision.mode=analysis`.

## 4. Проверенные факты и техническая база

| ID | Факт (кратко) | Источник | Статус |
|---|---|---|---|
| C-001 | README §9: кот уходит/возвращается через сутки, 1–3 км, DIY ESP32/LoRa/GSM; Украина только у второго агента | S-001/E-001 | VERIFIED, historical |
| C-002 | EH-LIVE-001: 8/12/15/5/7, 12 VERIFIED/3 PARTIAL, coverage 71%, gate PARTIAL | S-001/E-002 | VERIFIED, historical |
| C-003 | Обновлённый market pass 13/20/23/18 упомянут, но ZIP не приложен | S-001/E-003 | PARTIALLY_VERIFIED |
| C-004 | LoRa_cat_tracker: GPS по LoRa на Raspberry Pi + portable receiver; CubeCell GPS-6502; 480 mAh; 5 мин sleep/30 с update | S-002/E-004,E-005 | VERIFIED |
| C-005 | FindMyCat: nRF9160 (GPS/LTE) + DWM3001C (BLE/UWB); HomeStation nRF52833/nRF7002 | S-003/E-006 | VERIFIED |
| C-006 | FindMyCat заявляет 10 см UWB и 7 мин/30 с режимы | S-003/E-007 | PARTIALLY_VERIFIED (claim) |
| C-007 | SX1276: 168 dB max, +20 dBm, −148 dBm, 9.9 mA RX, 200 nA retention | S-004/E-008 | VERIFIED (datasheet) |
| C-008 | MAX-M10S: 25 mW tracking, 27 mA acquisition, 7.5 mA tracking, 1.5 m CEP, 28 с/1 с, 100 mA inrush | S-005/E-009,E-010 | VERIFIED (datasheet) |
| C-009 | TTN: EU 1% duty, 30 с/сутки sandbox; private network всё равно регулируется | S-006/E-011 | VERIFIED |
| C-010 | TTN: 8.2 см quarter-wave на 868 МГц, вертикально | S-007/E-012 | VERIFIED |
| C-011 | TTN EU868: max EIRP +16 dBm, 1% рекомендация | S-008/E-013 | VERIFIED |
| C-012 | BG95: LTE Cat M1/NB2/EGPRS + GNSS, 23.6×19.9×2.2 мм, PSM/eDRX | S-009/E-014 | VERIFIED |
| C-013 | Tractive: 2–30 дней; CAT 6 Mini 450 mAh до 7/4 дней; LIVE 2–3 с; плохой GPS/coverage расходует больше | S-010/E-015 | VERIFIED (manufacturer estimate) |
| C-014 | Apple Find My: сотни миллионов устройств; MFi для спецификаций | S-011/E-016 | VERIFIED (overview) |
| C-015 | FSPL 3 км = 100.76 dB; запас ~50 dB при +16 dBm/−148 dBm/13 dB | расчёт E-008,E-009,E-013 | VERIFIED (scenario) |
| C-016 | 1% и 30 с/сутки делают частый live LoRaWAN несовместимым с public TTN | расчёт E-011,E-013 | VERIFIED (inference) |
| C-017 | GNSS+cellular, GNSS+LoRa, BLE/UWB/Find My, store-and-forward — разные компромиссы | E-004,E-006,E-012,E-014,E-015 | VERIFIED (inference) |
| C-018 | BLE/UWB/Find My не даёт независимой широкозонной координаты | E-006,E-007,E-016 | VERIFIED (inference) |
| C-019 | Hybrid может покрыть больше отказов, но добавляет массу/энергию/сложность | E-006,E-014 | UNVERIFIED (hypothesis) |
| C-020 | Store-and-forward может быть достаточен при надёжном возврате, но не для live | E-001,E-009 | UNVERIFIED (hypothesis) |
| C-021 | Сценарий энергии: 2.68/13.25/135.32 дня для 60/300/3600 с | расчёт E-008,E-009,E-010 | PARTIALLY_VERIFIED |

**Что это значит.** C-007/C-008 — datasheet-факты, но не гарантия поля. C-005/C-006 — self-report проекта. C-013 — оценка производителя. C-015/C-021 — расчёты с допущениями. Ни одна строка не является измерением EH-LIVE-002.

## 5. Инженерный разбор

### 5.1. Архитектуры

![Блок-схема архитектуры и потоков](diagrams/architecture.svg)

| Семейство | Как получается позиция | Широкозонность | Локальная точность | Инфраструктура | Главный предел |
|---|---|---|---|---|---|
| A. GNSS + cellular | GNSS fix → LTE-M/NB2/EGPRS → cloud | При покрытии оператора | Нет | SIM/сервис + сервер | Покрытие, энергия, recurring service |
| B. GNSS + LoRa | GNSS fix → LoRa packet → gateway/receiver | В радиусе приёмника | Нет | Свой шлюз/приёмник | Duty cycle, body/antenna loss |
| C. BLE/UWB/Find My | Телефон/HomeStation/крауд-устройство | Нет независимой | Да, рядом | Телефон/HomeStation/MFi | Нет wide-area без finder |
| D. Hybrid | A/B + C | Да | Да | Несколько | Масса, объём, coexistence |
| E. Store-and-forward | GNSS → flash; чтение при возврате | Только запись | Нет | Нет | Нет live-поиска |
| F. RF homing | Периодический beacon → направленный приёмник | Нет | Ближняя | Приёмник | Нет координат |

**Почему это не «просто GPS/LoRa/GSM».** GPS — только навигация; LoRa и GSM — два разных канала с разной инфраструктурой; BLE/UWB — локальный слой; store-and-forward — отказ от канала. Названия технологий не задают архитектуру; задают её вопросы «кто принимает», «кто платит за сервис», «что происходит без fix» и «сколько массы готов носить кот».

**Чего в анализе нет.** LoRaWAN TDOA/геолокация по времени прихода, спутниковые трекеры, RFID/акустика и специализированные pet-чипы не разобраны. Это не значит, что они невозможны; это значит, что они не покрыты и не должны выглядеть проверенными. Для 1–3 км и массы кота они менее очевидны, но нужен отдельный scoping.

### 5.2. Подсистемы

| Подсистема | Что делает | Что уже известно | Что неизвестно |
|---|---|---|---|
| GNSS | Позиция/время/качество | MAX-M10S: 4 созвездия, 1.5 м CEP, 28 с cold/1 с hot, 27 mA acquisition, 100 mA inrush | Fix indoors, реальная антенна, body detuning |
| MCU/firmware | Расписание, валидация fix, пакеты, сон, buffer | Нужны low-power timer, SPI/UART, watchdog; part TBD | Реальный sleep, toolchain, OTA |
| LoRa | Пакеты на шлюз | SX1276: +20 dBm PA, −148 dBm, 9.9 mA RX; 168 dB headline | Реальная мощность/EIRP, matching, body loss |
| Cellular | Пакеты через оператора | BG95: LTE-M/NB2/EGPRS + GNSS; PSM/eDRX | TX current, attach energy, coverage, SIM |
| BLE/UWB | Локальный поиск/geofence | FindMyCat claim 10 см; Apple Find My crowd | Реальная дальность, MFi, совместимость |
| Power | Питание всех узлов | 100 mA inrush; 1000 mAh только сценарий | Пакет, regulator, temperature, aging |
| Enclosure/mount | Защита, антенны, крепление | Нужен breakaway и antenna window | Масса, объём, comfort, IP |
| Server/app | Карта, алерты, история | LoRa — local possible; cellular — cloud | Retention, privacy, sharing |

Подробнее: [analysis/subsystems.md](analysis/subsystems.md).

### 5.3. Потоки

```
GNSS RF → GNSS receiver → fix (lat/lon/time/quality) → MCU
MCU → LoRa packet → 868 MHz antenna → gateway/receiver → server/map → owner
MCU → cellular modem → operator → cloud → owner
MCU ↔ BLE/UWB ↔ phone/HomeStation (local only)
battery → protection/charger → 3.3 V → GNSS, MCU, radio, modem
```

Это три разных потока: **RF-сигнал** (не данные), **данные** (fix/пакет/координата) и **энергия** (общая шина). Смешивать их — типичная ошибка: «дальность LoRa» не равна «дальности GPS», а «ток TX» не равен «среднему току». SVG показывает это цветами: зелёный — данные/backhaul, синий — LoRa RF, оранжевый — cellular, фиолетовый — local BLE/UWB, красный — энергия.

### 5.4. Линия 868 МГц

`FSPL = 20log10(d_km) + 20log10(868) + 32.44778`.

| Дистанция | FSPL | Запас при 151 dB |
|---:|---:|---:|
| 1 км | 91.22 dB | 59.78 dB |
| 3 км | 100.76 dB | 50.24 dB |
| 5 км | 105.20 dB | 45.80 dB |
| 10 км | 111.22 dB | 39.78 dB |

151 dB = +16 dBm EIRP − (−148 dBm) − 13 dB (10 dB fade + 3 dB body/enclosure, допущение). Антенны 0 dBi, потери кабеля/согласования включены в 13 dB. Это **free-space**; здания, рельеф, листва, высота шлюза и ориентация не учтены. Запас 50 dB на 3 км не означает «3 км в поле».

**Duty cycle.** При 1 с airtime: 60 с → 1.67% (нарушает 1%), 300 с → 0.33% (в 1%, но 288 с/сутки > 30 с TTN), 3600 с → 0.028% (24 с/сутки, проходит TTN sandbox). Приватный шлюз снимает TTN fair-use, но не регуляторный 1%. Это ограничение architecture, а не firmware.

### 5.5. Энергия

Сценарий: 1000 мА·ч, 3.7 В, 30 с acquisition 27 мА, 1 с TX 120 мА (допущение), 0.05 мА sleep (допущение), без regulator/aging/temperature.

| Интервал fix | Средний ток | Дней (номинал) | Wh/день |
|---:|---:|---:|---:|
| 60 с | 15.524 мА | 2.68 | 1.379 |
| 300 с | 3.145 мА | 13.25 | 0.279 |
| 3600 с | 0.308 мА | 135.32 | 0.027 |

При 85% КПД: ~2.3 / 11.3 / 115 дней. Реальная автономность будет ниже из-за cold start, failed fix, retry, regulator, старения и температуры. **Cellular energy здесь нет** — нет проверенного среднего тока/airtime (U-004).

Отдельно: 25 mW «continuous tracking» и 27 mA acquisition не противоречат друг другу — это разные режимы/условия; таблица 7.5 mA при 3.0 V плюс 2.1 mA IO объясняет часть разницы. Для сценария взято acquisition 27 mA, а не маркетинговые 25 mW.

### 5.6. BOM

Технический BOM — в [analysis/bom.md](analysis/bom.md). Ключевое: **ни одной цены нет**, потому что ни одна текущая цена/доступность не проверены. MAX-M10S, SX1276 и BG95 — reference-кандидаты, не выбранные purchase-компоненты. MCU, антенны, батарея, charger, корпус, шлюз и сервер — TBD. Это честнее, чем подставить старую цену или «примерно».

### 5.7. Практическая ценность и пределы

**Ценность.** Анализ даёт: (1) язык для выбора между «своим шлюзом» и «оператором»; (2) понимание, что 1–3 км — не главный RF-предел при идеальной линии, а body/height/duty cycle; (3) проверяемый план, который может опровергнуть дизайн; (4) явную границу «координата vs локальный поиск»; (5) сохранённый provenance вместо красивого market-рейтинга.

**Пределы.** Нет прототипа, массы, автономности, дальности, цены, покрытия, SIM, страны и welfare-оценки. Нет teardown/патентного поиска. Нет гарантии, что кот возвращается по расписанию. Нет R3-вывода. Нет сравнительного TCO. Поэтому это **PRELIMINARY**, а не «готово к покупке».

### 5.8. Портфель

Read-only аудит нашёл прежний `cat-location-tracker` (report SHA `FE6D43...`, validation `3A4DB3...`, datasheets `E36D9C...`/`A7917E...`, ZIP `EF2900...`) и `cat-beacon` (report `CDCB63...`, ZIP `C6BCD7...`). Полные пути/хэши — в [analysis/portfolio-audit.md](analysis/portfolio-audit.md). **Ни один старый вывод/цена/модель не переиспользованы как текущее evidence.** Старые datasheets перепроверены по текущим captures; `cat-beacon` и ZIP не открывались, поэтому о их содержимом ничего не утверждается. Облачное хранилище/`Documents` не assessed; это записано как unavailable/not_assessed.

## 6. Неизвестности, противоречия и ограничения

| ID | Неизвестность | Почему важна |
|---|---|---|
| U-001 | Реальный радиус/интервал возврата; нужен ли live | Меняет store-and-forward vs radio |
| U-002 | Body loss, ориентация, высота шлюза, рельеф | Может съесть десятки dB запаса |
| U-003 | Масса/объём/крепление/breakaway | Может исключить hybrid до электроники |
| U-004 | Cellular TX/attach, покрытие, SIM/сервис | Нет энергии и recurring cost |
| U-005 | GNSS indoors/urban fix yield | Определяет реальную пользу |
| U-006 | Battery derating/regulator/aging | Сценарий оптимистичен |
| U-007 | Цены/доступность | Нельзя считать TCO/BOM |
| U-008 | Страновые radio/operator/SAR/privacy | EU пример — не Украина |
| U-009 | Retention/sharing/privacy | Влияет на server/архитектуру |

**Противоречия, которые не замазаны.** 168 dB SX1276 — headline, не поле. 25 mW MAX-M10S — маркетинговое continuous tracking, а 27 mA — acquisition; оба не измерение платы. Tractive 2–30 дней — manufacturer estimate, не независимый тест. FindMyCat 10 см — project claim. Старый coverage 71% — историческая метрика EH-LIVE-001, не эта. 6000 UAH — не owner-verbatim и не текущая цена.

**Граница R3.** Вопросы безопасности крепления, welfare, SAR и юридические требования не решены; это не «забыли», это вынесено за R2-срез. Перед field trial нужен owner/vet и компетентная проверка.

## 7. Контроль качества и артефакты

### 7.1. Тесты и валидация

| Проверка | Команда | Результат |
|---|---|---|
| Targeted analysis tests | `python -m unittest discover -s skills\engineer-hunter\tests -p test_v2_contract.py -k AnalysisModeTests -v` | 7 tests, `OK`, exit 0 (2026-11-30) |
| Full suite | `python -m unittest discover -s skills/engineer-hunter/tests -v` | 97 tests, `OK`, exit 0 (2026-11-30) |
| Archive validator | `python skills\engineer-hunter\scripts\validate_research.py pilots\EH-LIVE-002 --refresh-manifest --output pilots\EH-LIVE-002\validation-report.json` | structural `PASS`, gate `PARTIAL`, exit 1; 0 errors, 1 evidence-coverage warning |

Прогон 2026-11-30 это подтвердил. Валидатор проверяет структуру, ссылки, хэши, review-артефакты и report-строки, но **не доказывает семантическую истину**; для этого и нужен independent review. Gate `PARTIAL` — ожидаемый результат: decision `PRELIMINARY`, C-021 частично проверен, U-001 критически открыт.

### 7.2. manifest и целостность

`manifest.json` обновляется только стандартным `--refresh-manifest`; он перечисляет все файлы архива и их SHA-256. `validation-report.json` исключён из manifest по контракту. После финальной валидации собран `pilots/EH-LIVE-002.zip`: 53 записи, 53/53 файлов совпали, 0 mismatches; sidecar `.sha256` совпадает. ZIP включает `validation-report.json` (как исторические архивы), но manifest его не перечисляет. SHA-256 ZIP зафиксирован в `ROADMAP.md` и финальной передаче, а не внутри `report.md`, чтобы не создавать self-reference.

### 7.3. Независимый review

Narrative review: [reviews/ENGINEERING-REVIEW.md](reviews/ENGINEERING-REVIEW.md). Он оценивает инженерное понимание, пропущенные архитектуры, не подменён ли технический анализ рыночным сравнением, и не замаскированы ли отсутствующие измерения. Его вывод — **PARTIAL/PRELIMINARY**, с конкретными ограничениями; он не является внешним аудитом.

## 8. Решение и следующий шаг

`DEC-EH-LIVE-002` фиксирует:

- `status=PRELIMINARY`, `mode=analysis`, `outcome=inform`;
- `chosen_option_id=null`, `leading_option_id=null`, `no_action_reason=analysis`;
- `action_gate=blocked`, `action.type=no_action`, `currency=null`, `upfront_action_cost=0`;
- `decision_right.level=D0`;
- ни покупка, ни сборка, ни deployment не разрешены.

**Один следующий шаг:** собрать стендовый прототип GNSS + LoRa (без cellular) и выполнить E1: измерить sleep/inrush/acquisition/TX-профиль и cold/hot fix yield. Только после этого имеет смысл E2 (range/body loss) и разговор о массе/корпусе. Это один шаг, а не список покупок.

**Критерий остановки:** если масса/крепление или RF/энергия не проходят owner-defined границы, вернуться к architecture trade-off, а не «докупать модули».
