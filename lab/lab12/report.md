# ДЗ 12. Количество найденных идей

26.12.2026, старт подготовки около 07:22 UTC. Запрос — [задание](task.md) из сообщения владельца. База main 767150d, ветка lab12. [План и сверка](plan.md). Тестовая среда Python 3.12, Django 5.2.20, SQLite. Фактический расход токенов пока недоступен.

Методика 0.6.0, b1e8e85c71e4cdc05b8097aa3882c33e4cc1fc72. Локальная папка методики M, рабочий каталог W = M/projects/tps/tasks/lab12. Маршрут change.md. До согласования хранения рабочий impact.json остаётся в W.

| Команда | Выход | Результат |
|---|---:|---|
| python3 M/scripts/check_links.py --help | 0 | 58 Markdown, локальные ссылки OK |
| python3 M/checks/run.py holes lab/lab12 | 1 | Нет conflicts.md, ошибочно указан каталог проекта |
| python3 M/checks/run.py start W | 0 | Создана рабочая папка |
| python3 M/checks/run.py holes W | 0 | Открытых дыр нет на старте |
| checks_core.check_impact(W), только checks в sys.path | 1 | ModuleNotFoundError: check_test_tree |
| checks_core.check_impact(W), checks и scripts в sys.path | 0 | [] |
| .venv/bin/python -m unittest discover -s backend/tests -p test_mvp_s9_ideas.py -v | 0 | 10 тестов OK |

Шаблон skills/scale/assets/scale-record.md содержит семь вопросов с другими формулировками. Для восьми ответов использован skills/scale/SKILL.md и проверены строковые номера по checks/checks_core.py. Это наблюдение для PR методики. Ворота after-a и последующие ожидают согласований.

## Замер до изменения

```sh
PYTHONPATH=backend/tests TPS_TEST_DB=$W/baseline.sqlite3 .venv/bin/python - <<'PY'
from test_mvp_s9_ideas import IdeaAcceptanceTests, Client
from django.test.utils import CaptureQueriesContext
from django.db import connection
from time import perf_counter
suite = IdeaAcceptanceTests
suite.setUpClass()
try:
    client = Client()
    durations = []
    queries = set()
    for _ in range(100):
        with CaptureQueriesContext(connection) as captured:
            start = perf_counter()
            response = client.get("/ideas/", {"q": "Босфор", "season": "зима"})
            durations.append(perf_counter()-start)
        assert response.status_code == 200 and b"<article>" in response.content
        queries.add(len(captured))
    print("p95 seconds", sorted(durations)[94], "under 2s", sum(t<=2 for t in durations), "query counts", queries)
finally:
    suite.doClassCleanups()
PY
```

Код выхода 0. p95 seconds 0.0014947919989936054 under 2s 100 query counts {1}

## Решение владельца и обратная связь

26.12.2026 владелец ответил «согласую фичу», затем «Критерии и план согласую, работаем пачкой, записи храним локально». [T-015](../../tasks/T-015.md), [масштаб](impact.json). Закрытый режим без удалённого хранилища. Записи W остаются на этой машине.

Команда `python3 M/checks/run.py next W --stage after-a --repo . --base 767150d` сначала вернула 1: «conflicts: В conflicts.md нет карточек дыр». Записано решение по расхождению с Э-10 в К-1. Повторный запуск — 0, «Проверки пройдены».

Для отдельного PR методики подготовлен коммит 0abacf1 от d97cc6a. Шаблон scale-record.md теперь содержит восемь вопросов в порядке METHOD, формат ответов и путь change.md. Сравнение строк с METHOD — 8 из 8, проверка ссылок — 95 файлов, git diff --check — чисто. Все три проверки завершились с кодом 0. Отправка в Den-box отклонена (403, git 128). Для форка нужен вход на GitHub.

Форк создан в Safari, ветка docs/align-scale-record отправлена через Git, открыт [PR №22](https://github.com/Den-box/agent-development-method/pull/22).

## RED

Документация перед тестами — af15ae3. Отдельная сессия Codex 01a2b140-cca9-79a3-89eb-c77620819de1, 07:29:06–07:29:41 UTC. [Промпт](evidence/tester-prompt.txt) передан через stdin в `codex exec --skip-git-repo-check --sandbox read-only --no-subagents --json -o W/tests/test_lab12_idea_count.py -` из W/tests. Исходники в сессию не передавались. Сессия завершилась с кодом 0, локальный экспорт телеметрии выдал ConnectionRefused. По событию turn.completed — 22 186 входных токенов, из них 12 160 кэшированных, 2 212 выходных. Расход основной сессии пока недоступен.

Манифест создан командой `python3 M/scripts/check_test_tree.py snapshot W/tests W/manifest.json`, затем проверен через `python3 M/scripts/check_test_tree.py check W/tests W/manifest.json`. Обе команды вернули 0. [Манифест](evidence/test-manifest.json) скопирован также в W/test-manifest.json для ворот.

`python3 M/checks/test_runner.py --repo . --base 767150d --tests W/tests --command '<команда из red.txt>' --out W/evidence.json` вернул 1. В [протоколе](evidence/red.txt) REPO — абсолютный путь к проекту. На временной копии исходного коммита выполнено 9 тестов, 12 падений с учётом подслучаев. Во всех 12 проверках найдено 0 строк счётчика вместо одной. Проверки JSON, 400 и 503 прошли. Ошибок запуска нет.

Первый git diff --cached --check выявил пробелы в конце строк HTML в протоколе. Убраны только хвостовые пробелы и пустые строки в конце опубликованного лога. Исходный вывод сохранён в W/evidence.json.
