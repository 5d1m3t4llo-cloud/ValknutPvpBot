# Contributing / Участие в разработке

## English

Thanks for helping the Valknut alliance! The most useful contributions are:

1. **Real capture schedules** — fix `orari` in `bases.json` (times are in **Moscow time**, Europe/Moscow, 24-hour format, e.g. `"18:00"`).
2. **More bases / zones** — add an entry to `bases.json` (see the README for the format). Keep `tipo` as `"base"` or `"fort"`.
3. **Translations** — all texts live in the `S` dictionary at the top of `bot.py`. Every key must exist in both `"en"` and `"ru"` with the same `{placeholders}`.
4. **Bug reports** — open an issue with the bot's log lines and what you clicked.

Guidelines:

- Python 3.9+ compatible code, `discord.py` 2.x.
- Test with `python -m py_compile bot.py` before opening a pull request.
- Never commit tokens or the runtime files (`events.json`, `panels.json`, `languages.json`, `timezones.json`).

## Русский

Спасибо за помощь альянсу Valknut! Самое полезное:

1. **Реальное расписание захватов** — исправьте `orari` в `bases.json` (**московское время**, Europe/Moscow, 24-часовой формат, например `"18:00"`).
2. **Новые базы / зоны** — добавьте запись в `bases.json` (формат в README). Поле `tipo` — `"base"` или `"fort"`.
3. **Переводы** — все тексты находятся в словаре `S` в начале `bot.py`. Каждый ключ должен быть и в `"en"`, и в `"ru"` с одинаковыми `{плейсхолдерами}`.
4. **Сообщения об ошибках** — создайте issue с строками из лога бота и описанием ваших действий.

Правила:

- Код совместим с Python 3.9+ и `discord.py` 2.x.
- Перед pull request выполните `python -m py_compile bot.py`.
- Никогда не публикуйте токены и рабочие файлы (`events.json`, `panels.json`, `languages.json`, `timezones.json`).
