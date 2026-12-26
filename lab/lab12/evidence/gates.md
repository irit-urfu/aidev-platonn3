# T-015. Протокол проверок

26.12.2026 · Методика 0.6.0, коммит `b1e8e85c71e4cdc05b8097aa3882c33e4cc1fc72` · База `767150d` · Проверенная ревизия `2b653b77eb66250bcf8ab6186abc0f8a7d3ae3f0`.

Сводка по результатам оркестратора. Удалены имена, адреса, рабочие пути, идентификаторы сессий и тестовых операций. Переменные M и W обозначают каталог методики и локальный каталог задачи.

## Запуски

| Этап | Результат | Код выхода |
|---|---|---:|
| after-a | Пройдены request, work_mode, impact, steps, agents, conflicts. Исключения sensitive | 0 |
| after-e | Пройдены tests, steps, impact. Исключения sensitive, invisible | 0 |
| package | Пройдены request, work_mode, impact, tests, steps, agents, conflicts, worktree. Исключения sensitive, invisible | 0 |
| merge-gate | Пройдены request, work_mode, impact, tests, steps, agents, conflicts, worktree. Исключения sensitive, invisible | 0 |

Строка after-a относится к повторной проверке на RED `a73dce4`. Остальные три запуска относятся к `2b653b7`. Первичный after-a на базе прошёл без исключений.

## Проверка истории и исключений

До восстановления журнала merge-gate вернул 1 из-за пропущенных SHA и двух сканеров. Оркестратор повторно проверил исходные ревизии и записал переходы. Контроль без исключений на 3ff5d7c вернул 1 только по двум сканерам. На 2b653b7 проверка worktree прошла.

Владелец согласовал исключения 26.12.2026. Сканер sensitive отметил локальную запись автора, учебный адрес и цифры в UUID тестовой операции. Проверка invisible сработала на термины в обязательном отчёте. Совпадения сверены вручную. Эти два контроля отмечены как пропущенные в машинном результате.

## Команды

Из корня проекта. В рабочем каталоге W должны быть материалы задачи и журнал переходов. Поля согласования заменены обозначениями.

```sh
python3 "$M/checks/run.py" next "$W" --stage after-a --repo . --base 767150d --skip-check sensitive --approved-by "$OWNER" --approved-at 2026-12-26 --skip-reason "$REASON"
python3 "$M/checks/run.py" next "$W" --stage after-e --repo . --base 767150d --skip-check sensitive --skip-check invisible --approved-by "$OWNER" --approved-at 2026-12-26 --skip-reason "$REASON"
python3 "$M/checks/run.py" next "$W" --stage package --repo . --base 767150d --skip-check sensitive --skip-check invisible --approved-by "$OWNER" --approved-at 2026-12-26 --skip-reason "$REASON"
python3 "$M/checks/run.py" merge-gate "$W" --repo . --base 767150d --skip-check sensitive --skip-check invisible --approved-by "$OWNER" --approved-at 2026-12-26 --skip-reason "$REASON"
```

## Свидетельства проекта

- [RED](red.txt) — 9 тестов, 12 ожидаемых падений с подслучаями, выход 1.
- [Манифест](test-manifest.json) — SHA-256 теста совпадает с файлом из RED.
- [Повторный прогон](recheck.txt) — 164 теста, браузерный сценарий, 100 запросов до 2 с, один SQL-запрос на выдачу. Выход 0.
- [Ревью](review.md) и [приёмка владельцем](../report.md#реализация-и-приёмка).
