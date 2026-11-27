---
name: eh-archive-keeper
description: Создавай, обновляй и используй долговременные исследовательские досье с источниками, evidence, claims, unknowns, моделью объекта и историей изменений.
metadata:
  version: "0.2.0"
---

# EH Archive Keeper

1. Прочитай `../engineer-hunter/references/archive-schema.md` и `../engineer-hunter/references/commercial-lenses.md`.
2. Для нового исследования создай `research/<target-slug>/` и минимальные артефакты Output Contract.
3. Для продолжения найди досье, прочитай manifest/README и только нужные разделы. Не проводи повторную разведку, пока не проверил, что уже известно и что устарело.
4. Храни исходные raw envelopes неизменными; derived/normalized knowledge bank и краткие summaries — отдельно, со ссылкой на raw IDs.
5. Для каждого source/scanner сохраняй status, reason, queried_at, scanner version, scope, coverage, warnings и attempts. `empty`, `error`, `skipped` не своди к общему нулю.
6. Для source/evidence/claim/unknown используй устойчивые ID. Сохраняй URL и точный locator; не копируй credentials и материалы, которые нельзя архивировать.
7. Для больших карт сначала создай компактный summary/index, а полный массив оставь как raw data. Не загружай весь файл в контекст без необходимости.
8. Создавай BOM/process/sourcing/media/runtime/competitor files только по необходимости. Тяжёлые видео и бинарники храни отдельно; фиксируй локальный путь, размер и SHA-256 только если он реально рассчитан.
9. Для каждого обновления записывай дату, причину, новые/изменившиеся данные и устаревшие claims; не затирай историю.
10. Создавай schema/consistency checks: JSONL parse, ID uniqueness, referential integrity (`claim → evidence → source`), file existence, manifest coverage.
11. Последующие вопросы отвечай из архива, делая delta research только по изменившимся/недостаточно подтверждённым элементам.
12. В ответе показывай, что получено из архива, что проверено заново и что осталось неизвестным.
