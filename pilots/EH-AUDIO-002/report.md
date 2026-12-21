# EH-AUDIO-002 — радиоприёмник или цифровой аудиоплеер

**decision_id:** `DEC-EH-AUDIO-002`
**status:** `PENDING`
**action_gate:** `blocked`
**mode:** `action` · **outcome:** `undecided`
**Дата наблюдений:** 2026-12-16 · **Skill:** 1.8.0 · **Risk/evidence:** R2/E2

## 0. Краткий ответ

Continuation archive. Обе ветви (радиоприёмник и цифровой аудиоплеер) исследуются параллельно. Решение PENDING, покупка/изготовление не разрешены.

## 1. Главный вывод

Продолжение EH-AUDIO-001. Цель владельца всё ещё не выбрана. Никаких покупок или сборки не авторизовано.

## 2. Источники и покрытие

11 источников сохранены в raw/sources/. Включают oEmbed видео, ATS Mini firmware, Lyra OS, Neven7 ATS 4732 v3, RCS T-Embed, Teremok listing, THE DAW reference.

## 3. Основные доказательства

13 утверждений (C-001..C-013) и 11 доказательств (E-001..E-011). Включают цены ATS Mini в EU (40.30 EUR) и UA (3148 UAH, 1100 UAH).

## 4. Сравнение Buy / Build / Hybrid

Buy: ATS Mini V4 pocket radio (EU 40.30 EUR, UA 3148 UAH). Build: ESP32-S3 + SI4732 или цифровой плеер на Lyra/esp32-audio-player. Hybrid: купить готовый радиоприёмник + доработать.

## 5. Риски и ограничения

7 неизвестных (U-001..U-007). Критический: U-001 (выбор цели владельцем).

## 6. Контроль выполнения и валидация

Валидатор 2.5.0, схема 2.2. Архив проходит структурную проверку.

## 7. Решение

`DEC-EH-AUDIO-002` status=PENDING; action_gate=blocked; no chosen or leading option. Ожидание ответа владельца на Q-001.

## Неизвестные, неопределённости и проверка

| Unknown ID | Вопрос / неопределённость | Статус | Источник / следующая проверка | Владелец |
|---|---|---|---|---|
| U-001 | Does the owner want an RF radio receiver or the digital audio player shown in the video? | open | см. sources | critical |
| U-002 | What exact parts, schematic and firmware does the linked video use? No transcript, frames or BOM are available from the oEmbed metadata alone. | open | см. sources | high |
| U-003 | Is the 1100 UAH UA listing the same hardware revision as the ATS mini firmware target, and what is its real condition/stock? | open | см. sources | medium |
| U-004 | Which player output endpoint does the owner need: headphone amp, speaker, or line out? It changes the BOM and cost. | open | см. sources | high |
| U-005 | What is the full delivered cost (basket, shipping, customs) for the UA listings? Only page prices are captured. | open | см. sources | medium |
| U-006 | Which board revision and battery/SD package does the T-Embed SI4732 module include, and does it need flashing for the owner's use? | open | см. sources | medium |
| U-007 | For a DIY player: which exact MCU module, SD wiring and DAC are compatible without the GPIO conflicts seen in provisional pin maps? | open | см. sources | high |

## 8. Решение

`DEC-EH-AUDIO-002` status=PENDING; action_gate=blocked. Никаких покупок, изготовления, прошивки или развёртывания не выполнялось.
