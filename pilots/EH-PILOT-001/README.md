# EH-PILOT-001 — первый вертикальный срез P2

Сценарий: «Нужен робот-пылесос для квартиры 60 м², есть кот, бюджет до 15 000 грн, важна тихая работа, готов купить сейчас. Выбери модель и объясни, стоит ли покупать».

Это архив схемы `2.0`, профиль `P2`, узкий пилот `P2_READY_DEVICE_PILOT`: только готовый бытовой прибор, риск `R2`, режим доказательств `E2`, без safety/legal и без P0/P1.

## Что внутри

- `brief.json` — Brief v2 с неизменённым исходным сообщением в `raw/inputs/IN-001.txt`.
- `sources.jsonl`, `evidence.jsonl`, `claims.jsonl` — цепочка Source → Evidence → Claim.
- `unknowns.jsonl` — явные неизвестности; неизвестная цена не превращена в ноль.
- `options.json` — три покупки и `do_nothing`, TCO за 1 и 3 года.
- `decision.json` — `DEC-001`, `PRELIMINARY`, рекомендация `O-001`, покупка остаётся `D2`.
- `report.md` — отчёт владельцу.
- `manifest.json` — прогресс и SHA-256 артефактов; обновляется валидатором.
- `logs/clean-session-entry.md` — фактический первый ответ отдельного агента в чистой сессии (entry behavior), без подмены полного E2E.
- `validation-report.json` — машинный результат валидатора; в список артефактов не входит.

## Проверка

```powershell
python skills/engineer-hunter/scripts/validate_research.py pilots/EH-PILOT-001 --refresh-manifest
python skills/engineer-hunter/scripts/validate_research.py pilots/EH-PILOT-001
```

`--refresh-manifest` пересчитывает SHA-256 и размеры файлов; без него список артефактов считается устаревшим.

## Границы

Это не полная поддержка P2. Реализован только один класс решений: выбор готового устройства в бюджете, без обязательной проверки компетенций, безопасности и юридических требований. Неизвестные пороги владельца остаются `unconfigured`.
