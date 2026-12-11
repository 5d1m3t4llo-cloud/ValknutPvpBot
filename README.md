# Valknut Bot — Stay Out Alliance Discord Bot (EN / RU)

A bilingual (🇬🇧 English / 🇷🇺 Русский) Discord bot for the **Valknut** alliance of the MMO [Stay Out](https://store.steampowered.com/app/1180380/Stay_Out/).

It helps the alliance organize base captures and battles:

- 📋 **Base list** — all selectable bases/forts by map, with map squares (data from the [so-wiki.ru](https://so-wiki.ru) community wiki)
- 🕐 **Capture schedules in Moscow time (MSK)** — the alliance's standard time; every member can set a personal time zone with `/timezone`
- 🖱️ **Menus**: choose the map, then the base, then create the battle event
- ⚔️ **Battle events** with the map square in large text, local time for every member, and RSVP buttons (✅ / ❓ / ❌)
- 🌍 **Two languages**: members pick English or Russian with a flag reaction

## 🌍 How the language works

Every post of the bot (the panel and each battle event) carries two flag reactions: 🇬🇧 and 🇷🇺.

- **React with 🇬🇧 or 🇷🇺** on a panel or event post: the post is shown in that language, and the bot remembers your choice.
- Your **private screens** (menus, wizard, errors, confirmations, command answers) always follow *your own* language.
- If you never chose a flag, the bot uses your **Discord app language** (Russian → Russian, anything else → English).
- `/language` sets your language without reacting.

A public message can only be shown in one language at a time, so the language of a post follows the **last flag** pressed on it. The bot removes your flag reaction after processing it, so the flags stay clean (this needs the *Manage Messages* permission; without it everything still works, the flags just keep counting).

## 📁 Files

| File               | Description                                                              |
| ------------------ | ------------------------------------------------------------------------ |
| `bot.py`           | The bot (discord.py 2.x, slash commands, menus, EN/RU texts)             |
| `bases.json`       | Base/fort database with schedules (editable)                             |
| `events.json`      | Saved events — created at runtime, do not commit                         |
| `panels.json`      | Panels posted with `/panel` — created at runtime, do not commit          |
| `languages.json`   | Members' chosen languages — created at runtime, do not commit            |
| `timezones.json`   | Members' chosen time zones — created at runtime, do not commit           |
| `requirements.txt` | Dependencies (`discord.py`, `tzdata`)                                    |

## ⚙️ Setup

1. Install Python 3.9+, then: `pip install -r requirements.txt`
   (`tzdata` is needed on hosts without a system timezone database, otherwise `Europe/Moscow` cannot be loaded.)
2. Create **a new application** for this alliance at [https://discord.com/developers/applications](https://discord.com/developers/applications) → **Bot** tab → copy the **Token**.
   > ⚠️ Use a token of its own. Running the same token in two places makes both copies answer every command.
3. Invite the bot (replace `CLIENT_ID` with the Application ID):
   `https://discord.com/api/oauth2/authorize?client_id=CLIENT_ID&permissions=93248&scope=bot%20applications.commands`
   The permissions are: View Channel, Send Messages, Embed Links, Add Reactions, Read Message History, Manage Messages.
4. Set the `DISCORD_TOKEN` environment variable, then run: `python bot.py`
5. In the channel where members will use the bot, type `/panel` once (needs *Manage Server*).

> 🔒 **Never commit your token.** Keep `TOKEN` in `bot.py` as the placeholder and always use the `DISCORD_TOKEN` environment variable (on a hosting panel such as FadeHost, set it in the service's environment variables).

Slash commands are synced at startup (`✅ 9 commands synced` in the log) and can take a few minutes to show up. If they don't appear, restart the Discord client (Ctrl+R).

The bot also needs *View Channel*, *Send Messages*, *Embed Links*, *Add Reactions* and *Read Message History* **in the channel itself** (check the channel permissions if the flags do not appear).

## 💬 Commands

| Command                                      | Who      | Description                                                                         |
| -------------------------------------------- | -------- | ----------------------------------------------------------------------------------- |
| `/panel`                                     | admin    | Post the public panel with the map menu in this channel (*Manage Server*)           |
| `/battle`                                    | everyone | Create a battle event with menus: map → base → create (private wizard)              |
| `/language`                                  | everyone | Choose English or Русский                                                           |
| `/timezone <zone>`                           | everyone | Set your personal time zone, e.g. `Europe/Rome` (default: Moscow)                   |
| `/bases [location]`                          | everyone | List all bases by zone with capture times (Moscow time); `location` filters one zone     |
| `/base <name>`                               | everyone | Details of a base + its capture schedule (autocomplete, English or Russian)         |
| `/event <base> [date] [time] [description]`  | everyone | Quick event creation (typed), time taken from the base schedule                     |
| `/events`                                    | everyone | Upcoming events (up to 15) with their ID                                            |
| `/cancel <id>`                               | admin    | Cancel an event by ID (*Manage Server*)                                             |
| `/settimes <base> <times>`                   | admin    | Update a base's capture times, e.g. `/settimes base: DPU-7 times: 08:00, 14:00, 20:00` |

### 🖱️ Graphical interface (menus)

1. An admin posts the panel once with `/panel` (for example in a `#battles` channel). The panel keeps working after bot restarts.
2. Anyone picks a **map** from the dropdown. A private message opens with a second dropdown listing the **bases and forts** of that map, with their map square and capture times.
3. After choosing the base, the wizard shows the **map square** (e.g. `M8-1`) and the capture times. Then:
   - **✅ Create event** posts the event at the base's next capture time, or
   - **🗓️ Custom date / notes** opens a form with date, time and description.
4. The public event post shows the map square in large text, the Moscow time, **each member's local time** (converted by Discord) and the RSVP buttons.

`/battle` opens the same wizard without a panel.

### Notes on `/event`

- **Time comes from `bases.json`**, you don't type it:
  - `/event base: DPU-7` → next upcoming capture of that base
  - `/event base: DPU-7 date: 25/12/2026` → that day, at the base's capture time
  - `/event base: Fish Farm date: 25/12/2026 time: 16:00` → pick one time when a base has several
  - `/event base: DPU-7 date: 25/12/2026 20:30` → full date and time typed by hand overrides the schedule
  - Dates and times you **type** are read in **your own time zone** (set it once with `/timezone`; default: Moscow). Format: `dd/mm/yyyy` or `dd.mm.yyyy`.
  - The suggestions for the `time` field and the base schedule in the wizard are shown **on your own clock**.
- Pick the base from the **autocomplete** list (it searches base names and map names, in both languages).
- Events in the past, or at a local time that does not exist (the hour skipped by the daylight-saving change), are rejected.
- Each event gets a sequential **ID** (1, 2, 3...), shown in the post footer and in `/events`. Use it with `/cancel`.
- Every member can change their answer at any time. RSVP buttons keep working after a restart.

### Notes on `/settimes`

Times are comma-separated, 24-hour format, **Moscow time** (the schedule is always stored in Moscow time, whatever your own time zone). Invalid values (e.g. `25:00`) are ignored; the rest are sorted and saved to `bases.json`.

## 🕐 How time works

- **Standard time = Moscow time (MSK).** The capture schedule in `bases.json` (key `orari`) is in Moscow time, and posts show the event time in Moscow time.
- **Every reader also sees their own time**: each post has a line generated by Discord that shows the moment in the reader's own time zone, plus a countdown.
- **Your own time zone with `/timezone`** (for example `Europe/Rome`, `Asia/Novosibirsk`). From then on, a date/time you type (`/event date:`, `/event time:` or the custom form) is read in *your* zone, daylight-saving included. The wizard and `/base` also show the capture times on your own clock. If you never set it, Moscow time is used.
- `/settimes` always takes **Moscow time**.

## ⚠️ Note on capture times

Capture times in `bases.json` come from the alliance's own data and may change with game updates. **Corrections are welcome** — update via `/settimes` (admin) or edit `bases.json` directly (a changed `bases.json` uploaded to the host overwrites times set with `/settimes`).

## 🗺️ Adding bases

Add an entry to `bases.json`:

```json
{"nome": "Название", "nome_en": "Base Name", "localita": "Локация", "localita_en": "Location", "tipo": "base", "coordinate": "F4-1", "orari": ["10:00", "22:00"]}
```

`nome`/`localita` are the Russian names, `nome_en`/`localita_en` the English ones. `tipo` is `"base"` or `"fort"`. `coordinate` is optional.

## 💾 Data persistence

The bot stores data in local files: `bases.json`, `events.json`, `panels.json`, `languages.json` and `timezones.json`. Make sure your hosting keeps them between restarts; if the filesystem is reset on every deploy, events, panels, language and time zone choices are lost. The runtime files contain Discord user IDs, so they are listed in `.gitignore` and must never be pushed to a public repository. See [PRIVACY.md](PRIVACY.md).

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📜 License

MIT — see [LICENSE](LICENSE).

---

# 🇷🇺 Кратко по-русски

Двуязычный (🇬🇧 / 🇷🇺) Discord-бот альянса **Valknut** для игры Stay Out: список баз и фортов по картам, время захвата по Цюриху, боевые события с кнопками участия.

**Язык.** Под каждым сообщением бота (панель и события) стоят флаги 🇬🇧 и 🇷🇺. Нажмите флаг — сообщение переключится на этот язык, а бот запомнит ваш выбор. Личные окна (меню, ошибки, ответы на команды) всегда на вашем языке. Если флаг не выбран, используется язык вашего Discord (русский → русский, иначе английский). Команда `/language` тоже меняет язык. Публичное сообщение показывается на одном языке, поэтому язык поста определяет **последний нажатый флаг**.

**Как создать событие.**
1. Администратор один раз пишет `/panel` в нужном канале.
2. Участник выбирает **карту** в меню, затем **базу** из списка — бот покажет **квадрат карты** (например `M8-1`) и время захвата.
3. **✅ Создать событие** — событие на ближайшее время захвата; **🗓️ Своя дата / заметки** — своя дата, время и описание.
4. В посте видны квадрат карты, время по Цюриху, **ваше местное время** и кнопки участия (✅ Участвую / ❓ Возможно / ❌ Не смогу).

**Время.** Стандартное время альянса — московское (MSK): расписание захватов и посты бота. В каждом посте также видно время в часовом поясе читателя (Discord пересчитывает сам). Команда `/timezone` задаёт ваш часовой пояс — введённые вами даты и время читаются в нём (по умолчанию — Москва).

**Установка.** Создайте **отдельное приложение** Discord для альянса (отдельный токен!), пригласите бота по ссылке выше (права: просмотр канала, отправка сообщений, встраивание ссылок, добавление реакций, чтение истории, управление сообщениями), задайте переменную `DISCORD_TOKEN` и запустите `python bot.py`. Токен никогда нельзя публиковать на GitHub.
