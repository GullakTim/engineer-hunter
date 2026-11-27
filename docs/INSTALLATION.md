# Установка и подключение агента

## Skill и инструменты — разные вещи

Установка навыков добавляет агенту методику. Она не устанавливает браузер, MCP-серверы, yt-dlp, FFmpeg, Whisper, API-ключи или авторизованные аккаунты. Сначала установи пакет навыков, затем добавляй только необходимые инструменты.

## 1. Установить пакет

Через совместимый с Agent Skills установщик:

```bash
npx skills add GullakTim/engineer-hunter --skill "*" -a claude-code -y
```

`--skill "*"` выбирает все десять Skills из каталога `skills/`, а `-a` — целевой хост. В примере указан Claude Code; для Codex и других хостов замени идентификатор после `-a` на актуальное имя из `npx skills add --help`. Для глобальной установки добавь `-g`. Установи **весь набор**, а не только главный `engineer-hunter`: координатор обращается к соседним `eh-*` модулям, включая `eh-competitive-intelligence`. CLI ищет Skill-файлы в `skills/<name>/SKILL.md` и поддерживает такую структуру.

### Доступ к приватному GitHub-репозиторию

Так как `GullakTim/engineer-hunter` приватный, на компьютере, где запускается установка, заранее настрой GitHub-аутентификацию. Для GitHub CLI:

```bash
gh auth login
gh auth setup-git
gh auth status
```

После этого повтори `npx skills add ...`. Современный Skills CLI использует существующие Git credentials / GitHub CLI / SSH для доступа к приватным репозиториям; токен не нужно вставлять в команду или файл Skill. Альтернатива — настроенный SSH-доступ и clone по SSH. Не делай репозиторий публичным ради установки.

Ручной способ:

```bash
git clone https://github.com/GullakTim/engineer-hunter.git
```

Скопируй каждую папку `skills/<имя>/` в каталог Skills своего агента, не меняя структуру. Соседние модули должны находиться рядом с `engineer-hunter`, иначе относительные ссылки координатора не сработают.

## 2. Каталоги Skills

Текущие распространённые пути (проверь версию и документацию хоста):

| Хост | Глобальный путь | Путь проекта | Проверка |
|---|---|---|---|
| Claude Code | `~/.claude/skills/<skill>/SKILL.md` | `.claude/skills/<skill>/SKILL.md` | `/skills` / список skills |
| Codex | `~/.agents/skills/<skill>/SKILL.md` | `.agents/skills/<skill>/SKILL.md` | список Skills / документация Codex |
| Gemini CLI | `~/.gemini/skills/` или `~/.agents/skills/` | `.gemini/skills/` или `.agents/skills/` | `gemini skills list`, `/skills list`, `/skills reload` |
| Qwen Code | `~/.qwen/skills/` или `~/.agents/skills/` | `.qwen/skills/` или `.agents/skills/` | спросить доступные Skills |
| Другой Agent Skills host | путь из документации | путь из документации | проверить discovery и доступность references |

`~` — домашняя директория. На Windows используй `$HOME` / `%USERPROFILE%`, а не Unix-путь буквально.

Документация:
- Claude Code: https://docs.anthropic.com/en/docs/claude-code/skills
- Codex: https://developers.openai.com/codex/skills/
- Gemini CLI: https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md
- Qwen Code: https://qwenlm.github.io/qwen-code-docs/en/users/features/skills/
- Agent Skills: https://agentskills.io/

## 3. Браузерный MCP

Базовый вариант — Microsoft Playwright MCP:

```bash
npx @playwright/mcp@latest
```

Claude Code:

```bash
claude mcp add playwright npx @playwright/mcp@latest
```

Codex:

```bash
codex mcp add playwright npx @playwright/mcp@latest
```

Для Gemini CLI используй его актуальную команду `gemini mcp add` и официальную документацию MCP. Не копируй конфигурацию одного хоста в другой вслепую.

Playwright MCP может вести собственный persistent profile; доступны изолированные профили и подключение через browser extension. Проверь профиль, разрешения и место хранения cookies. Не подключай личный профиль пользователя по умолчанию.

Если нужен уже авторизованный Chrome пользователя, используй расширение/браузерный коннектор хоста или OpenCLI/Agent Reach только после проверки функций и согласия. Это отдельный режим доступа, а не обязательная часть минимальной установки.

## 4. Видео

Для локальной обработки:
- `yt-dlp` — метаданные, доступные captions, аудио/видео;
- `ffmpeg` — аудио, кадры, сцены и преобразования;
- `faster-whisper` или `whisper.cpp` — локальная транскрибация, если captions нет или они плохие.

Проверка:

```bash
yt-dlp --version
ffmpeg -version
```

Whisper runtime проверяй по его официальной инструкции. Не устанавливай тяжёлые модели, если достаточно captions.

## 5. Дополнительные интеграции

| Задача | Инструмент | Требования |
|---|---|---|
| Локальный crawling | Crawl4AI | Python и browser dependencies; setup/doctor по текущей инструкции |
| Облачный scraping | Firecrawl | API key, тариф и кредиты |
| Семантический поиск | Exa | API key/MCP client, тариф |
| Несколько соцплощадок | Agent Reach | CLI, каналы и prerequisites; проверить `channels`/doctor |
| Chrome с логином | OpenCLI | Chrome, разрешённый профиль, поддерживаемый адаптер |
| Сбор по конкретной платформе | Apify Actor/MCP | аккаунт/token, конкретный Actor, схема и цена |
| Китайские соцсети | профильный адаптер | ToS и лицензия; MediaCrawler upstream — non-commercial без отдельного разрешения |
| Binary/APK/firmware/Electron | REA | MCP/CLI по release docs, реально нужные движки |

## 6. Проверка подключения

1. Список Skills содержит `engineer-hunter` и все `eh-*`.
2. Координатор способен загрузить релевантный модуль и reference.
3. Агент перечисляет реальные MCP/tools, не выдавая каталог за подключённые инструменты.
4. Browser test открывает безопасную тестовую страницу и возвращает структуру/скриншот.
5. Media test получает метаданные и captions либо корректно сообщает об отсутствии.
6. Archive test создаёт файлы, а следующий запрос использует их без повторного сбора.
7. Data-quality test различает успешный empty, технический error, skipped и успешный partial scan.

## 7. Развёртывание по этапам

- **Старт:** Skills + встроенный web search + локальный Playwright (если нужен) + yt-dlp/FFmpeg для видео.
- **Расширение:** Crawl4AI, Agent Reach, OpenCLI, REA — только нужные каналы и после проверки.
- **Платные сервисы:** Exa, Firecrawl, Apify — только после оценки ожидаемого объёма и разрешения пользователя.

Не храни API keys в репозитории, Skill-файлах, отчётах или исследовательском архиве.

## 8. Репозиторий и приватность

Исходный репозиторий проекта: https://github.com/GullakTim/engineer-hunter. Он создан владельцем как **Private**. Не переводить его в Public при установке Skills. Пользовательские research archives, API keys, cookies, видео и приватные клиентские данные не хранить в этом репозитории — только код Skills, методики, шаблоны и тестовые fixtures.

Для обновления локальной копии используй обычный `git pull`; для отправки собственных изменений — `git push` только после проверки diff и без секретов. Внешние клиентские/личные исследования хранятся отдельно от репозитория.
