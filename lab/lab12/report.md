# ДЗ 12. Количество найденных идей

[PR проекта №37](https://github.com/irit-urfu/aidev-platonn3/pull/37) · [PR методики №22](https://github.com/Den-box/agent-development-method/pull/22)

26.12.2026, старт подготовки около 07:22 UTC. Запрос — [задание](task.md) из сообщения владельца. База main 767150d, ветка lab12. [План и сверка](plan.md). Тестовая среда Python 3.12, Django 5.2.20, SQLite. Расход указан в конце отчёта.

Методика 0.6.0, b1e8e85c71e4cdc05b8097aa3882c33e4cc1fc72. Локальная папка методики M, рабочий каталог W = M/projects/tps/tasks/lab12. Маршрут change.md. Рабочие записи в W, учебные свидетельства в репозитории.

| Команда | Выход | Результат |
|---|---:|---|
| python3 M/scripts/check_links.py --help | 0 | 58 Markdown, локальные ссылки OK |
| python3 M/checks/run.py holes lab/lab12 | 1 | Нет conflicts.md, ошибочно указан каталог проекта |
| python3 M/checks/run.py start W | 0 | Создана рабочая папка |
| python3 M/checks/run.py holes W | 0 | Открытых дыр нет на старте |
| checks_core.check_impact(W), только checks в sys.path | 1 | ModuleNotFoundError: check_test_tree |
| checks_core.check_impact(W), checks и scripts в sys.path | 0 | [] |
| .venv/bin/python -m unittest discover -s backend/tests -p test_mvp_s9_ideas.py -v | 0 | 10 тестов OK |

Шаблон skills/scale/assets/scale-record.md содержит семь вопросов с другими формулировками. Для восьми ответов использован skills/scale/SKILL.md и проверены строковые номера по checks/checks_core.py. Это наблюдение для PR методики. Результаты ворот приведены ниже.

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

Для отдельного PR методики подготовлен коммит 0abacf1 от d97cc6a. Шаблон scale-record.md теперь содержит восемь вопросов в порядке METHOD, формат ответов и путь change.md. Сравнение строк с METHOD — 8 из 8, проверка ссылок — 95 файлов, git diff --check — чисто. Все три проверки завершились с кодом 0. Отправка в Den-box отклонена (403, git 128). Для публикации использован форк.

Форк создан в Safari, ветка docs/align-scale-record отправлена через Git, открыт [PR №22](https://github.com/Den-box/agent-development-method/pull/22).

## RED

Документация перед тестами — af15ae3. Отдельная сессия Codex 01a2b140-cca9-79a3-89eb-c77620819de1, 07:29:06–07:29:41 UTC. [Промпт](evidence/tester-prompt.txt) передан через stdin в `codex exec --skip-git-repo-check --sandbox read-only --no-subagents --json -o W/tests/test_lab12_idea_count.py -` из W/tests. Исходники в сессию не передавались. Сессия завершилась с кодом 0, локальный экспорт телеметрии выдал ConnectionRefused. По событию turn.completed — 22 186 входных токенов, из них 12 160 кэшированных, 2 212 выходных. Снимок основной сессии приведён ниже.

Манифест создан командой `python3 M/scripts/check_test_tree.py snapshot W/tests W/manifest.json`, затем проверен через `python3 M/scripts/check_test_tree.py check W/tests W/manifest.json`. Обе команды вернули 0. [Манифест](evidence/test-manifest.json) скопирован также в W/test-manifest.json для ворот.

`python3 M/checks/test_runner.py --repo . --base 767150d --tests W/tests --command '<команда из red.txt>' --out W/evidence.json` вернул 1. В [протоколе](evidence/red.txt) REPO — абсолютный путь к проекту. На временной копии исходного коммита выполнено 9 тестов, 12 падений с учётом подслучаев. Во всех 12 проверках найдено 0 строк счётчика вместо одной. Проверки JSON, 400 и 503 прошли. Ошибок запуска нет.

Первый git diff --cached --check выявил пробелы в конце строк HTML в протоколе. Убраны только хвостовые пробелы и пустые строки в конце опубликованного лога. Исходный вывод сохранён в W/evidence.json.

## Реализация и приёмка

Владелец подтвердил «Тесты прочитал, продолжай». RED a73dce4 → GREEN 1a210a5. В отдельной копии добавлены три строки в idea_list.html. Для ready и empty шаблон выводит длину списка ideas. Перенос в lab12 через git merge --ff-only. Тесты RED сохранены побайтно. Ручных правок кода владельцем в этой ветке нет.

[Первый прогон](evidence/green.txt) и [повтор после ревью](evidence/recheck.txt) на 1a210a5. В протоколах REPO — исходная рабочая копия, W — локальная папка задачи, BROWSER — временная папка Playwright. Команды запускаются из отдельной копии с TPS_TEST_DB в W. Все команды обоих прогонов вернули 0. Девять новых тестов и полный набор из 164 тестов прошли. Django check, проверка миграций, compileall, diff и манифест прошли. Системный Node сначала не нашёл playwright, установлен локально через npm install --prefix BROWSER --no-audit --no-fund --ignore-scripts playwright (1.66.1, код 0).

Chrome 154.0.8037.98, 390 и 1280 пикселей. Старт → «Босфор» и «лето» → без совпадений → сброс. На каждом шаге виден один счётчик, карточек 5 → 1 → 0 → 5. Отдельный запрос favicon вернул 404. При первом замере после изменения относительный путь к Python в копии дал 127. С абсолютным путём к исходной .venv получены p95 1,68 мс и 1,67 мс при повторе. В обоих случаях 100 из 100 до 2 с, один SQL-запрос на ответ.

Изменения шаблона на временной копии для проверки чувствительности тестов. Подстановка нуля вместо длины дала 8 падений, замена empty на invalid — 5, безусловный вывод — 2. Каждый unittest вернул 1, после восстановления — 0. Инструмента проекта для автоматической мутации нет. Проверка отката в копии: git revert --no-edit 1a210a5 → 155462b, git diff --exit-code a73dce4 HEAD → 0. Все 10 тестов S9 прошли, приёмочные снова дали 12 ожидаемых падений.

## Ревью

[Отдельная сессия](evidence/review.md) 01a2b147-89a7-7b82-99b0-8ceb9f8edd7c, без рассуждений автора. Промпт «Независимо проверь T-015 по требованиям, тестам, diff, шаблону и обработчику. Ищи воспроизводимые дефекты, пробелы тестов и нарушения контракта, укажи приоритет и доказательства. Не читай другие файлы и не запускай инструменты, верни только отчёт.» с T-015, idea_views.py, idea_list.html, тестами и diff a73dce4..1a210a5. Код выхода 0. Рецензент проверил текст, повторный запуск выполнен исполнителем. Замечания о недостающих свидетельствах закрыты протоколом повторного прогона. Видимость проверена в Chrome. Случай заголовка с текстом счётчика — ограничение тестового парсера. JSON и ошибки дополнительно покрыты регрессом S9 и ДЗ 11. Тесты защищены, изменений по замечаниям в коде нет.

## Ворота и ограничения

Команды методики на 0.6.0 из корня проекта, M и W как выше. `python3 M/checks/run.py record-step W J W/review.md --repo . --base 767150d` — 0. `python3 M/checks/run.py next W --stage after-e --repo . --base 767150d` — 1. Первоначально сканер захватил примеры из временного Playwright, затем библиотека вынесена из W. Повтор — 1. Проверки tests, steps и impact прошли. `next` с теми же аргументами и `--stage package` — 1, затем 1 после записи свидетельств D и E. `python3 M/checks/run.py merge-gate W --repo . --base 767150d` — 1.

- sensitive отметил адрес автора коммитов в локальном mode.json, синтетический author@example.test в тесте и промпте, а также цифровой фрагмент UUID учебной операции возврата. Проверены источники совпадений.
- invisible отметил названия методики и Codex, нужные для отчёта. worktree выявил, что промежуточные коммиты сделаны через Git между воротами. Оркестратор записывает только HEAD успешного перехода. Исключения не применялись. Ворота слияния остаются закрыты. После публикации PR добавлены ссылки в отчёт. Временная копия и локальная установка Playwright удалены.
- Полный init с приватным remote неприменим к согласованному локальному хранению. Без выкладки и мониторинга. Не проверены нагрузочный профиль, эксплуатационные окна, полный WCAG и остальные браузеры. Итоговая приёмка за владельцем.

Помогли разделение тестовой сессии и реализации, проверка манифеста и сопоставление маршрута с последствиями. Мешали расхождение шаблона масштаба и автоматические совпадения в учебных данных. [PR методики](https://github.com/Den-box/agent-development-method/pull/22).

## Время и расход

26.12.2026 с 07:21:44 UTC. Снимок основной сессии в 07:38:08 UTC, 16 мин 24 с. По последнему на тот момент событию token_count, total_token_usage — 12 075 552 входных, включая 11 957 492 кэшированных, 20 519 выходных. Это счётчик сессии с повторным контекстом, без пересчёта в деньги. Отдельные сессии по turn.completed: тестировщик — 22 186 входных и 2 212 выходных, рецензент — 24 713 входных (12 160 кэшированных) и 873 выходных. Расход после снимка в эти числа не включён.
