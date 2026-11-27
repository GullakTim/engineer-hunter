---
name: eh-software-teardown
description: "Выполняй teardown сайтов, приложений, API, AI-агентов, MCP-систем и цифровых пакетов: сценарии, архитектура, data flow, runtime evidence и переносимые механизмы."
metadata:
  version: "0.1.0"
---

# EH Software Teardown

1. Прочитай `../engineer-hunter/references/software-and-agents.md`.
2. Установи версию, commit, build, платформу и среду наблюдения.
3. Для открытого исходного кода исследуй README, структуру, entrypoints, dependencies, tests, migrations, config, issues/PR и историю.
4. Для black-box веб-сервиса зафиксируй пользовательские сценарии браузером/Playwright, отделяя пассивное чтение и действия.
5. Для закрытых пакетов, APK, ASAR, firmware и бинарников рассмотри REA: https://github.com/morluto/rea. Прочитай актуальный skill и проверь реальные MCP tools/schema, release boundary и движки.
6. Разделяй static analysis, runtime observation, network capture и заявления разработчика. Не делай вывод о runtime только по статическому коду.
7. Построй цепочку input → process/orchestration → model/service/tools → storage → output.
8. Для AI/agent systems исследуй memory, context, prompt routing, tool contracts, retries, approval/safety, cost, model dependency и state handling.
9. Выдели механизмы и условия переноса, trade-offs и план проверки.
10. Mutating-сценарии выполняй только в disposable/test environment и с явным разрешением.
