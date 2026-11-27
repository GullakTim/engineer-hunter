# Инструменты Engineer Hunter: что подключать

## Минимальный профиль

1. Веб-поиск текущего хоста.
2. Чтение файлов/репозиториев и документов.
3. Playwright MCP или встроенный browser tool для структурированного чтения и пользовательских сценариев.
4. `yt-dlp` + `FFmpeg` для видео/аудио/кадров.
5. `faster-whisper` или `whisper.cpp` только если captions недоступны или недостаточны.
6. Рабочая папка с правами на запись для исследовательского архива.

Этого достаточно для первого запуска. Exa, Firecrawl, Apify, Agent Reach, OpenCLI, MediaCrawler и REA не обязательны все одновременно.

## Категории интеграций

| Интеграция | Тип | Назначение | Что проверить |
|---|---|---|---|
| Playwright MCP | MCP server | навигация, DOM/accessibility tree, клики, screenshots, тест пользовательского пути | browser profile, scopes, read/write effects |
| Встроенный browser/Chrome extension | функция/расширение хоста | доступ к реальной пользовательской сессии | точное семейство браузера, подключение, разрешения |
| Exa MCP/API | MCP + cloud API | semantic search/retrieval | API key, тариф, свежесть и первоисточники |
| Firecrawl MCP/API | MCP + cloud API | scrape/crawl/extract сайта | credits, domain access, robots/ToS, storage |
| Crawl4AI | Python library/self-host | локальный JS-aware crawling | browser dependencies, CPU/RAM, site restrictions |
| Apify MCP/API/Actors | MCP + cloud marketplace | парсеры конкретных площадок | автор Actor, input schema, цена, sample probe, dataset schema |
| Agent Reach | CLI/adapters/Skill | роутинг по поддерживаемым площадкам | doctor, channel status, login/session prerequisites, licence |
| OpenCLI | CLI/browser bridge | команды для сайтов через Chrome | поддерживаемый adapter, профиль, effects |
| `yt-dlp` | CLI | видео, аудио, metadata, доступные subtitles | сайт, captions, cookies requirements, copyright/ToS |
| FFmpeg | CLI | аудиодорожка, кадры, сцены, timestamps | codecs, file sizes, frame extraction policy |
| faster-whisper / whisper.cpp | локальный ASR | транскрибация при отсутствии/плохих captions | model size, language, compute, quality |
| REA | MCP + CLI + Skill | APK, firmware, binaries, Electron, native/runtime reverse engineering | installed tools/engines, safety, evidence bundle support |
| MediaCrawler | Python scraper | некоторые китайские площадки | upstream license: Non-Commercial Learning License 1.1; commercial use needs written permission |

## Дополнительные source adapters, полезные в коммерческом и конкурентном исследовании

CrossVector Agency показывает практичный паттерн: специализированные адаптеры эффективнее одного универсального scraper. В его инвентаре описаны следующие источники и подходы (не означает, что credentials/подключение доступны в каждой среде):

| Источник / адаптер | Типовая задача | Замечание |
|---|---|---|
| Serper / SerpAPI | SERP results, discover pages, brands, marketplace presence | API keys, quota; сохранять query, region, language, time |
| Reddit API | mentions, posts, discussion signals | coverage/terms/permissions; relevance filtering |
| YouTube Data API v3 | channel/videos metadata and discovery | metadata ≠ video understanding; captions/media processed separately |
| Algolia Hacker News Search API | HN mentions and discussions | полезен для software/technical products, не универсальный рынок |
| GitHub REST API | repositories, orgs, source, issues/releases when available | distinguish repo search results from code/runtime behavior |
| Google PageSpeed Insights API + Lighthouse | performance, Core Web Vitals, accessibility/SEO checks | test conditions/device/strategy/date affect results |
| Gemini Vision / compatible vision model | visual relevance, image comparison, frame understanding | output is model interpretation; retain image/frame locator and uncertainty |
| Reverse image search providers | similar image/product candidates | candidate match is not proof of plagiarism/origin |

Кроссвекторные сценарии, которые хорошо переносятся: discovery → raw capture → normalization → domain lenses → validator → deterministic aggregation → citation/freshness gate. Подробно: [`CROSSVECTOR-RESEARCH.md`](CROSSVECTOR-RESEARCH.md) и [`commercial-lenses.md`](../skills/engineer-hunter/references/commercial-lenses.md).

## Реестр инструментов и preflight

Для серьёзного проекта поддерживай реестр инструментов с полями: `id`, version, type, supported sites/operations, input/output schema, credentials/scopes, cost/limits, timeout/retry, known limitations, smoke-test, upstream URL/licence, last-verified. Перед каждым запуском проверь наличие инструмента, schema/version, environment prerequisites и разрешения.

Для Actors и иных платных сборщиков сначала: discover → inspect owner and docs → validate input schema → calculate budget → minimal probe → full run only with authorization. Лимит расходов должен контролироваться на уровне конкретного run и всего исследования.

## Различение результатов

Каждый extractor должен возвращать единый envelope:
- `ok`: сбор отработал, данные есть; coverage может быть partial;
- `empty`: запрос отработал и не нашёл элементов в заданном scope;
- `error`: технический/доступный сбой, никаких выводов об отсутствии;
- `skipped`: источник не запускался, причина обязательна.

Отдельно записывай coverage (`complete|partial|unknown`), выборку, фильтры, temporal window, `status_reason`, warnings и attempts. Успешный partial сбор не маскируй как полный. Пустой ответ одного запроса не доказывает, что объект или обсуждение не существует вне этого scope.

## Политика выбора

1. Сначала бесплатный уже доступный путь, если он даёт нужное качество.
2. Локальный open-source вариант, когда настройка и ресурсы разумны.
3. Авторизованный доступ пользователя — только законно и с разрешения; не сохраняй cookies/session tokens.
4. Платный API/Actor — только если есть существенное преимущество и пользователь одобрил расход.
5. Не обходи CAPTCHA, paywalls, технические запреты или авторизацию. Используй законные альтернативы и фиксируй limitation.
6. Reverse engineering — для упакованных приложений, бинарников и runtime задач, а не по умолчанию для обычного исходного кода.
7. Сильный агент — это правильный выбор инструмента и доказательная дисциплина, а не максимальное число MCP.

Полный список upstream-проектов и ограничения: `skills/engineer-hunter/references/tool-catalog.md`.
