# Privacy / Конфиденциальность

## English

The Valknut Bot stores only what it needs to work, in plain JSON files on the machine that runs the bot:

| File             | What it contains                                                                 |
| ---------------- | -------------------------------------------------------------------------------- |
| `events.json`    | Battle events: base, time, description, author's Discord ID and display name, the Discord IDs of members who pressed Attending / Maybe / Can't make it, and the IDs of the bot's post |
| `panels.json`    | The channel and message IDs of the panels posted with `/panel`                  |
| `languages.json` | For each member who chose a language (flag reaction or `/language`): Discord user ID → `en` or `ru` |
| `timezones.json` | For each member who set a time zone with `/timezone`: Discord user ID → time zone name (e.g. `Europe/Rome`) |

The bot does **not** read or store message content, direct messages, e-mail addresses or any data outside these files. Nothing is sent to third parties.

**Deleting your data:** ask a server admin / the bot owner to remove your entries from the files above. Cancelling an event with `/cancel` removes it together with its RSVP list.

Do not publish these files (they are listed in `.gitignore`).

## Русский

Бот хранит только необходимые данные в обычных JSON-файлах на машине, где он запущен:

- `events.json` — боевые события: база, время, описание, Discord ID и имя автора, Discord ID участников, нажавших «Участвую» / «Возможно» / «Не смогу», ID сообщения бота;
- `panels.json` — ID каналов и сообщений панелей, опубликованных командой `/panel`;
- `languages.json` — выбранный язык (`en` или `ru`) для каждого участника, который нажал флаг или использовал `/language`;
- `timezones.json` — часовой пояс (например `Europe/Rome`) для каждого участника, который использовал `/timezone`.

Бот **не** читает и не хранит содержимое сообщений, личные сообщения, адреса электронной почты и другие данные. Ничего не передаётся третьим лицам.

**Удаление данных:** попросите администратора сервера / владельца бота удалить ваши записи из этих файлов. Команда `/cancel` удаляет событие вместе со списком участников.

Не публикуйте эти файлы (они указаны в `.gitignore`).
