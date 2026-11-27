# Каталог инструментов

Каталог — варианты, а не гарантия доступности. Перед использованием проверь текущую версию, официальную документацию, фактическую установку, MCP schema/tool list, лицензию, стоимость и авторизацию.

## Поиск и извлечение веб-страниц

| Инструмент | Тип | Сильная сторона | Ограничения |
|---|---|---|---|
| Web Search хоста | функция хоста | быстрый поиск и кандидаты на источники | может не видеть закрытые сообщества, аккаунтный контент, видео |
| Exa | API / MCP | семантический поиск и получение содержимого | API key и тариф; проверять первоисточники |
| Firecrawl | облачный API / MCP | scrape, crawl, extract, map, structured data | данные уходят в облако; расход кредитов |
| Crawl4AI | локальная Python-библиотека и облачные опции | самостоятельный crawl и извлечение Markdown/данных | Python/browser dependencies; расширения необязательны |

## Соцсети и площадки

| Инструмент | Тип | Сильная сторона | Ограничения |
|---|---|---|---|
| Agent Reach | CLI / адаптеры | единый интерфейс к нескольким платформам и диагностика каналов | отдельный канал может требовать логин/credential/зависимость |
| Apify | облачные Actors + MCP | готовые сборщики под платформы, структурированные результаты | цена, автор и схема зависят от Actor |
| OpenCLI | CLI / browser integration | работа через залогиненный Chrome, адаптеры и пользовательские команды | требует разрешённого профиля; наличие адаптера проверять отдельно |
| MediaCrawler | Python-парсер | специализированный сбор данных ряда китайских соцсетей | upstream LICENSE — Non-Commercial Learning License 1.1; коммерческое использование требует письменного разрешения |

## Видео и аудио

| Инструмент | Тип | Сильная сторона | Ограничения |
|---|---|---|---|
| yt-dlp | CLI | метаданные, поддерживаемые captions, аудио/видео, выбор формата/фрагмента | сам не транскрибирует и не анализирует смысл кадров |
| FFmpeg | CLI | аудио, кадры, сцены, конвертация | не является моделью распознавания содержания |
| faster-whisper | локальная ASR | локальная транскрибация | нужны ресурсы/модель; перепроверяй термины |
| whisper.cpp | локальная ASR | локальный запуск на разных конфигурациях | скорость/точность зависят от модели и железа |
| video-to-skill | набор Agent Skills | раздельные workflow транскрипта, keyframes и заметки | не является платформой доступа ко всем видео |

## Браузер и интерактив

| Инструмент | Тип | Сильная сторона | Ограничения |
|---|---|---|---|
| Playwright MCP | MCP server | навигация и действия через структуру доступности, screenshots | профили и cookies требуют защиты; действия могут менять состояние |
| Расширение браузера хоста | extension/connector | доступ к пользовательской авторизованной сессии | зависит от продукта, версии, разрешений |
| OpenCLI | CLI/browser bridge | команды в существующей Chrome-сессии | зависит от адаптера и активного аккаунта |

## Программный reverse engineering

| Инструмент | Тип | Сильная сторона | Ограничения |
|---|---|---|---|
| REA / `rea-agents` | MCP + CLI + Skill | бинарники, JS/Electron, Android, firmware, runtime evidence | отдельные движки могут отсутствовать; сверяй tool list/release |
| Git/GitHub tools | CLI / connector | исходный код, история, issues, PR, diffs | для обычного source repo не нужен binary reverse engineering |
| Ghidra / JADX / IDA / Hopper | специализированные инструменты | native code, Android и бинарники | проверяй лицензию и реальную установку |

## Не путай типы интеграций

- MCP server — инструменты по Model Context Protocol.
- CLI — команда, запускаемая хостом при разрешённом исполнении команд.
- Библиотека — вызывается скриптом/кодом.
- Browser extension — доступ к браузерному контексту, не обязательно MCP.
- Cloud API — сеть, ключ и тарификация.
- Agent Skill — методика и правила; сама по себе ничего не устанавливает.

## Официальные ссылки

- Agent Reach: https://github.com/Panniantong/Agent-Reach
- Firecrawl: https://github.com/firecrawl/firecrawl · https://docs.firecrawl.dev/
- Exa MCP: https://github.com/exa-labs/exa-mcp-server · https://exa.ai/
- Apify MCP: https://docs.apify.com/platform/integrations/mcp
- Crawl4AI: https://github.com/unclecode/crawl4ai · https://docs.crawl4ai.com/
- yt-dlp: https://github.com/yt-dlp/yt-dlp
- FFmpeg: https://ffmpeg.org/
- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- whisper.cpp: https://github.com/ggml-org/whisper.cpp
- video-to-skill: https://github.com/Paldom/video-to-skill
- OpenCLI: https://github.com/jackwener/OpenCLI
- Playwright MCP: https://github.com/microsoft/playwright-mcp
- REA: https://github.com/morluto/rea
- MediaCrawler: https://github.com/NanmiCoder/MediaCrawler (перед применением повторно проверить LICENSE)
- Skills CLI: https://github.com/vercel-labs/skills

Перед установкой перепроверь официальный источник: команды, версии, цены и доступные функции меняются.
