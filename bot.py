"""
Valknut Alliance Bot - Stay Out  (English / Русский)
Base management, capture schedules (Moscow time) and battle events with RSVP,
with a graphical interface (dropdown menus: map -> base -> event).

Language: members choose English or Russian by reacting with the flag
(UK flag = English, Russian flag = Russian) on the bot's panel and event posts.
Time: the alliance's standard time is Moscow time (MSK). Every member can set a personal
time zone with /timezone; times they type are read in that zone, and every post also shows
the time in each reader's own zone (Discord converts it automatically).

Requirements: Python 3.9+, discord.py >= 2.0, tzdata (needed on hosts without system timezones)
Install: pip install -r requirements.txt
Run: set DISCORD_TOKEN environment variable, then: python bot.py
"""

import json
import os
import re
from datetime import date as date_cls, datetime, timedelta, timezone
from zoneinfo import ZoneInfo, available_timezones

import discord
from discord import app_commands
from discord.ext import commands

# ------------------------------------------------------------------
# CONFIG
# ------------------------------------------------------------------
TOKEN = os.environ.get("DISCORD_TOKEN", "PUT_YOUR_TOKEN_HERE")
STANDARD_TZ = ZoneInfo("Europe/Moscow")   # standard time of the alliance (schedules in bases.json)
BASES_FILE = "bases.json"
EVENTS_FILE = "events.json"
PANELS_FILE = "panels.json"
LANGS_FILE = "languages.json"
TZ_FILE = "timezones.json"
ALLIANCE = "Valknut"

DATE_RE = re.compile(r"^\s*(\d{1,2})[/.](\d{1,2})[/.](\d{4})\s+(\d{1,2}):(\d{2})\s*$")
DATE_ONLY_RE = re.compile(r"^\s*(\d{1,2})[/.](\d{1,2})[/.](\d{4})\s*$")
TIME_RE = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*$")

# flag reactions -> language
FLAG_EN = "\U0001F1EC\U0001F1E7"   # UK flag
FLAG_RU = "\U0001F1F7\U0001F1FA"   # Russian flag
FLAG_US = "\U0001F1FA\U0001F1F8"   # US flag (also accepted as English)
FLAG_TO_LANG = {FLAG_EN: "en", FLAG_US: "en", FLAG_RU: "ru"}
FLAGS_TO_ADD = [FLAG_EN, FLAG_RU]

# time zones known to this machine (needs the tzdata package on some hosts)
ALL_TZ = {z.lower(): z for z in available_timezones()}
POPULAR_TZ = [
    "Europe/Moscow", "Europe/Kaliningrad", "Europe/Samara", "Asia/Yekaterinburg", "Asia/Omsk",
    "Asia/Novosibirsk", "Asia/Krasnoyarsk", "Asia/Irkutsk", "Asia/Vladivostok", "Europe/Minsk",
    "Europe/Kyiv", "Europe/Zurich", "Europe/Rome", "Europe/Berlin", "Europe/London",
    "Asia/Almaty", "Asia/Tashkent", "America/New_York",
]

# ------------------------------------------------------------------
# TRANSLATIONS
# ------------------------------------------------------------------
S = {
    "en": {
        "flag_hint": f"{FLAG_EN} / {FLAG_RU} = language",
        "kind_base": "\U0001F3F0 Base",
        "kind_fort": "\U0001F3D5\uFE0F Fort",
        "unknown": "*unknown*",
        "no_schedule": "*No schedule set yet - an admin can add one with `/settimes`*",
        "lang_set": "\u2705 Language set to English.",
        "err_generic": "\u274C Something went wrong. Please try again.",
        "err_perm": "\u274C You need the **Manage Server** permission to use this command.",
        # event embed
        "ev_title": "\u2694\uFE0F Battle Event \u2014 {base}",
        "alliance_lbl": "Alliance",
        "zone_lbl": "Zone",
        "type_lbl": "Type",
        "when_std": "When (Moscow)",
        "local_time": "Your local time",
        "map_square": "Map square",
        "map_lbl": "Map",
        "no_desc": "*No description*",
        "st_attending": "Attending",
        "st_maybe": "Maybe",
        "st_absent": "Can't make it",
        "created_by": "Created by {name} | Event ID {id}",
        "ev_not_found": "\u274C Event not found (maybe cancelled).",
        "base_gone": "\u274C The base of this event no longer exists.",
        # builder
        "b_title": "\u2694\uFE0F New battle event",
        "step1": "**Step 1** \u2014 choose a map from the menu below.",
        "step2": "\U0001F5FA\uFE0F Map: **{zone}**\n\n**Step 2** \u2014 choose a base or fort.",
        "step3": "**Step 3** \u2014 press **Create event** (next capture time), or **Custom date / notes** to choose the day and add a description.",
        "capture_times": "Capture times (Moscow)",
        "your_time_lbl": "Your time ({tz})",
        "choose_map": "\U0001F5FA\uFE0F Choose a map\u2026",
        "n_bases": "{n} bases/forts",
        "choose_base": "\U0001F3F0 Choose a base / fort\u2026",
        "btn_create": "Create event",
        "btn_custom": "Custom date / notes",
        "modal_title": "Custom date / notes",
        "modal_date": "Date (dd/mm/yyyy or dd/mm/yyyy hh:mm)",
        "modal_date_ph": "Empty = next capture. Read in your time zone.",
        "modal_time": "Time (hh:mm, your time zone)",
        "modal_time_ph": "Empty = time from the base schedule",
        "modal_time_ph2": "Base schedule (your time): {times}",
        "modal_desc": "Description",
        "modal_desc_ph": "Battle details, meeting point, loadout...",
        "created_ok": "\u2705 Event created for **{base}**.",
        # panel
        "panel_title": "\u2694\uFE0F Battle events \u2014 {alliance}",
        "panel_desc": "Pick a map below to create a battle event. Then choose the base and press **Create event**.",
        "panel_zone_line": "\U0001F5FA\uFE0F **{zone}** \u2014 {n} bases/forts",
        "panel_footer": "Capture times in Moscow time (MSK) \u2014 set your own time zone with /timezone",
        # commands
        "bases_title": "\U0001F5FA\uFE0F Selectable Bases \u2014 {alliance}",
        "bases_footer": "Schedule in Moscow time (MSK). Set yours with /timezone. \U0001F3F0 = Base, \U0001F3D5\uFE0F = Fort",
        "no_zone": "\u274C No zone found for '{q}'. Available zones: {zones}",
        "truncated": "*... list truncated, filter by zone with the `location` option.*",
        "base_not_found": "\u274C Base not found. Some available bases:\n{sample}\n... use `/bases` for the full list.",
        "base_footer": "Create an event for this base with /battle or /event",
        "capture_field": "Capture times (Moscow)",
        "invalid_base": "\u274C Invalid base. Use `/event` and pick one from the autocomplete.",
        "events_none": "\U0001F4ED No upcoming events. Create one with `/battle`!",
        "events_title": "\U0001F4C5 Events \u2014 {alliance}",
        "events_line": "\u2694\uFE0F **{base}**{coord} \u2014 {when} (Moscow) \u2022 \u2705 {n} attending \u2022 ID `{id}`",
        "cancel_nf": "\u274C Event not found.",
        "cancelled": "\U0001F5D1\uFE0F Event {id} cancelled.",
        "st_base_nf": "\u274C Base not found.",
        "st_bad": "\u274C Invalid times format. Example: `08:00, 12:00, 18:00, 22:00`",
        "st_ok": "\u2705 Capture times for **{base}** updated (Moscow time): {times}",
        # time zone
        "tz_set": "\u2705 Your time zone is now **{tz}** (it is {now} there). Dates and times you type are read in this time zone. The schedule and posts use Moscow time (MSK); every post also shows the time in each reader's own time zone.",
        "tz_bad": "\u274C Unknown time zone '{q}'. Pick one from the suggestions, e.g. `Europe/Moscow` or `Europe/Rome`.",
        # date errors
        "err_dt_invalid": "\u274C That date/time does not exist. Please check your input.",
        "err_dst": "\u274C That local time does not exist in your time zone (daylight-saving change). Pick another time.",
        "err_time_fmt": "\u274C Invalid time. Use `hh:mm`, e.g. `18:00`.",
        "err_date_fmt": "\u274C Invalid date. Use `dd/mm/yyyy` (time taken from the base schedule) or `dd/mm/yyyy hh:mm`. Typed times are read in **your time zone** (default: Moscow, change it with `/timezone`).",
        "err_no_sched": "\u274C This base has no capture time yet. Add one with `/settimes` or type the full date and time.",
        "err_past": "\u274C The event is in the past!",
    },
    "ru": {
        "flag_hint": f"{FLAG_EN} / {FLAG_RU} = язык",
        "kind_base": "\U0001F3F0 База",
        "kind_fort": "\U0001F3D5\uFE0F Форт",
        "unknown": "*неизвестно*",
        "no_schedule": "*Расписание ещё не задано — администратор может добавить его командой `/settimes`*",
        "lang_set": "\u2705 Язык изменён на русский.",
        "err_generic": "\u274C Что-то пошло не так. Попробуйте ещё раз.",
        "err_perm": "\u274C Для этой команды нужно право **Управление сервером**.",
        "ev_title": "\u2694\uFE0F Боевое событие \u2014 {base}",
        "alliance_lbl": "Альянс",
        "zone_lbl": "Зона",
        "type_lbl": "Тип",
        "when_std": "Когда (Москва)",
        "local_time": "Ваше местное время",
        "map_square": "Квадрат карты",
        "map_lbl": "Карта",
        "no_desc": "*Без описания*",
        "st_attending": "Участвую",
        "st_maybe": "Возможно",
        "st_absent": "Не смогу",
        "created_by": "Создал(а): {name} | ID события {id}",
        "ev_not_found": "\u274C Событие не найдено (возможно, отменено).",
        "base_gone": "\u274C Базы этого события больше нет.",
        "b_title": "\u2694\uFE0F Новое боевое событие",
        "step1": "**Шаг 1** \u2014 выберите карту в меню ниже.",
        "step2": "\U0001F5FA\uFE0F Карта: **{zone}**\n\n**Шаг 2** \u2014 выберите базу или форт.",
        "step3": "**Шаг 3** \u2014 нажмите **Создать событие** (ближайшее время захвата) или **Своя дата / заметки**, чтобы выбрать день и добавить описание.",
        "capture_times": "Время захвата (Москва)",
        "your_time_lbl": "Ваше время ({tz})",
        "choose_map": "\U0001F5FA\uFE0F Выберите карту\u2026",
        "n_bases": "баз и фортов: {n}",
        "choose_base": "\U0001F3F0 Выберите базу / форт\u2026",
        "btn_create": "Создать событие",
        "btn_custom": "Своя дата / заметки",
        "modal_title": "Своя дата / заметки",
        "modal_date": "Дата (дд/мм/гггг или дд/мм/гггг чч:мм)",
        "modal_date_ph": "Пусто = ближайший захват. Ваш часовой пояс.",
        "modal_time": "Время (чч:мм, ваш часовой пояс)",
        "modal_time_ph": "Пусто = время из расписания базы",
        "modal_time_ph2": "Расписание базы (ваше время): {times}",
        "modal_desc": "Описание",
        "modal_desc_ph": "Детали боя, место сбора, снаряжение...",
        "created_ok": "\u2705 Событие создано: **{base}**.",
        "panel_title": "\u2694\uFE0F Боевые события \u2014 {alliance}",
        "panel_desc": "Выберите карту ниже, чтобы создать боевое событие. Затем выберите базу и нажмите **Создать событие**.",
        "panel_zone_line": "\U0001F5FA\uFE0F **{zone}** \u2014 баз и фортов: {n}",
        "panel_footer": "Время захвата — московское (MSK). Свой часовой пояс — /timezone",
        "bases_title": "\U0001F5FA\uFE0F Доступные базы \u2014 {alliance}",
        "bases_footer": "Расписание по московскому времени (MSK). Свой пояс — /timezone. \U0001F3F0 = база, \U0001F3D5\uFE0F = форт",
        "no_zone": "\u274C Зона «{q}» не найдена. Доступные зоны: {zones}",
        "truncated": "*... список обрезан, отфильтруйте по зоне через параметр `location`.*",
        "base_not_found": "\u274C База не найдена. Некоторые доступные базы:\n{sample}\n... полный список — `/bases`.",
        "base_footer": "Создайте событие для этой базы командой /battle или /event",
        "capture_field": "Время захвата (Москва)",
        "invalid_base": "\u274C Неверная база. Используйте `/event` и выберите базу из подсказок.",
        "events_none": "\U0001F4ED Предстоящих событий нет. Создайте через `/battle`!",
        "events_title": "\U0001F4C5 События \u2014 {alliance}",
        "events_line": "\u2694\uFE0F **{base}**{coord} \u2014 {when} (Москва) \u2022 \u2705 участвуют: {n} \u2022 ID `{id}`",
        "cancel_nf": "\u274C Событие не найдено.",
        "cancelled": "\U0001F5D1\uFE0F Событие {id} отменено.",
        "st_base_nf": "\u274C База не найдена.",
        "st_bad": "\u274C Неверный формат времени. Пример: `08:00, 12:00, 18:00, 22:00`",
        "st_ok": "\u2705 Время захвата для **{base}** обновлено (московское время): {times}",
        "tz_set": "\u2705 Ваш часовой пояс: **{tz}** (сейчас там {now}). Введённые вами даты и время читаются в этом поясе. Расписание и посты бота — по московскому времени (MSK); в каждом посте также показано время в часовом поясе читателя.",
        "tz_bad": "\u274C Неизвестный часовой пояс «{q}». Выберите из подсказок, например `Europe/Moscow` или `Europe/Rome`.",
        "err_dt_invalid": "\u274C Такой даты/времени не существует. Проверьте ввод.",
        "err_dst": "\u274C Такого местного времени в вашем часовом поясе не существует (переход на летнее/зимнее время). Выберите другое время.",
        "err_time_fmt": "\u274C Неверное время. Формат `чч:мм`, например `18:00`.",
        "err_date_fmt": "\u274C Неверная дата. Используйте `дд/мм/гггг` (время берётся из расписания базы) или `дд/мм/гггг чч:мм`. Введённое время читается в **вашем часовом поясе** (по умолчанию — Москва, изменить: `/timezone`).",
        "err_no_sched": "\u274C У этой базы пока нет времени захвата. Добавьте его через `/settimes` или укажите полную дату и время.",
        "err_past": "\u274C Это время уже прошло!",
    },
}

WEEKDAYS = {
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "ru": ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"],
}


def tr(lang, key, **kw):
    text = S.get(lang, S["en"]).get(key) or S["en"][key]
    return text.format(**kw) if kw else text


# ------------------------------------------------------------------
# DATA HELPERS
# ------------------------------------------------------------------
def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


bases = load_json(BASES_FILE, [])
# normalize "tipo": accepts "Base", "base", "Fortification", "fort", ... -> "base" or "fort"
for _b in bases:
    _b["tipo"] = "base" if str(_b.get("tipo", "")).strip().lower() == "base" else "fort"

# each event: {id, base, utc_iso, desc, author_id, author_name, lang, channel_id, message_id,
#              attending:[], maybe:[], absent:[]}
events = load_json(EVENTS_FILE, [])
# public panels posted with /panel: {channel_id, message_id, lang}
panels = load_json(PANELS_FILE, [])
# personal language of each member: {"<user_id>": "en" | "ru"}
user_langs = load_json(LANGS_FILE, {})
# personal time zone of each member: {"<user_id>": "Europe/Rome"}
user_tzs = load_json(TZ_FILE, {})


def set_user_lang(user_id, lang):
    user_langs[str(user_id)] = lang
    save_json(LANGS_FILE, user_langs)


def user_lang(interaction):
    """Saved flag choice first, then the Discord client language, then English."""
    saved = user_langs.get(str(interaction.user.id))
    if saved in S:
        return saved
    loc = getattr(interaction, "locale", None)
    loc = str(getattr(loc, "value", loc) or "")
    return "ru" if loc.startswith("ru") else "en"


def set_user_tz(user_id, key):
    user_tzs[str(user_id)] = key
    save_json(TZ_FILE, user_tzs)


def user_tz(interaction):
    """The member's own time zone (set with /timezone); Moscow time if never set."""
    key = user_tzs.get(str(interaction.user.id))
    if key:
        try:
            return ZoneInfo(key)
        except Exception:
            pass
    return STANDARD_TZ


def normalize_tz(text):
    """'europe/rome' or 'Europe Rome' -> 'Europe/Rome'; None if unknown."""
    q = (text or "").strip().lower()
    for cand in (q, q.replace(" ", "_"), q.replace(" ", "/", 1), q.replace(" ", "/", 1).replace(" ", "_")):
        if cand in ALL_TZ:
            return ALL_TZ[cand]
    return None


def next_event_id():
    return max((e["id"] for e in events), default=0) + 1


def zone_of(b):
    """Stable zone key (English name)."""
    return b.get("localita_en", b["localita"])


def zone_list():
    seen = []
    for b in bases:
        z = zone_of(b)
        if z not in seen:
            seen.append(z)
    return seen


def bases_in_zone(zone):
    return [b for b in bases if zone_of(b) == zone]


def zone_label(zone_en, lang):
    if lang == "ru":
        for b in bases:
            if zone_of(b) == zone_en:
                return b["localita"]
    return zone_en


def zone_display(b, lang):
    en, ru = zone_of(b), b["localita"]
    if en == ru:
        return en
    return f"{ru} ({en})" if lang == "ru" else f"{en} ({ru})"


def base_name(b, lang):
    if lang == "ru":
        return b["nome"]
    return b.get("nome_en") or b["nome"]


def base_display(b, lang="en"):
    """Main name in the chosen language, original/other name in parentheses."""
    en, ru = b.get("nome_en") or b["nome"], b["nome"]
    if en == ru:
        return ru
    return f"{ru} ({en})" if lang == "ru" else f"{en} ({ru})"


def find_base(query):
    q = query.strip().lower()
    for b in bases:
        if q in (b["nome"].lower(), b.get("nome_en", "").lower()):
            return b
    matches = [b for b in bases if q in b["nome"].lower() or q in b.get("nome_en", "").lower()]
    return matches[0] if len(matches) == 1 else None


# ------------------------------------------------------------------
# TIME HELPERS  (schedule in bases.json = Moscow time, typed input = member's time zone)
# ------------------------------------------------------------------
def valid_times(b):
    """Sorted, normalized 'HH:MM' capture times of a base (Moscow time), read from bases.json."""
    out = set()
    for t in (b.get("orari") or []):
        m = TIME_RE.match(str(t))
        if m and int(m.group(1)) < 24 and int(m.group(2)) < 60:
            out.add(f"{int(m.group(1)):02d}:{m.group(2)}")
    return sorted(out)


def make_dt(tz, y, mo, d, hh, mm):
    """Return (datetime, None) or (None, error key). Wall-clock time in the given time zone."""
    try:
        dt = datetime(y, mo, d, hh, mm, tzinfo=tz)
    except ValueError:
        return None, "err_dt_invalid"
    roundtrip = dt.astimezone(timezone.utc).astimezone(tz)
    if roundtrip.replace(tzinfo=None) != dt.replace(tzinfo=None):
        return None, "err_dst"
    return dt, None


def slot_instant(t):
    """Next future moment of the Moscow-time capture slot 'HH:MM'."""
    now = datetime.now(STANDARD_TZ)
    hh, mm = map(int, t.split(":"))
    for offset in range(0, 3):
        day = (now + timedelta(days=offset)).date()
        dt, _err = make_dt(STANDARD_TZ, day.year, day.month, day.day, hh, mm)
        if dt and dt > now:
            return dt
    return None


def next_capture(b):
    """Next future capture of the base, from its schedule in bases.json."""
    cands = [slot_instant(t) for t in valid_times(b)]
    cands = [c for c in cands if c]
    return min(cands) if cands else None


def next_time_of_day(tz, hhmm):
    """Next future moment at which the wall clock of `tz` shows hh:mm."""
    now = datetime.now(tz)
    hh, mm = map(int, hhmm.split(":"))
    for offset in range(0, 3):
        day = (now + timedelta(days=offset)).date()
        dt, _err = make_dt(tz, day.year, day.month, day.day, hh, mm)
        if dt and dt > now:
            return dt
    return None


def slots_on_day(b, tz, y, mo, d):
    """Capture moments of the base that fall inside the calendar day (y-mo-d) of time zone tz."""
    try:
        start = datetime(y, mo, d, 0, 0, tzinfo=tz)
    except ValueError:
        return []
    end = start + timedelta(days=1)
    out = []
    for t in valid_times(b):
        hh, mm = map(int, t.split(":"))
        for delta in (-1, 0, 1):
            day = date_cls(y, mo, d) + timedelta(days=delta)
            dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=STANDARD_TZ)
            if start <= dt < end:
                out.append(dt)
    return out


def slot_times_in_tz(b, tz):
    """The base's capture slots shown on the wall clock of tz ('HH:MM'), in schedule order."""
    out = []
    for t in valid_times(b):
        inst = slot_instant(t)
        out.append(inst.astimezone(tz).strftime("%H:%M") if inst else t)
    return out


def fmt_times(b, lang="en", tz=None):
    times = valid_times(b)
    if not times:
        return tr(lang, "no_schedule")
    text = " | ".join(f"`{t}`" for t in times)
    if tz is not None and tz.key != STANDARD_TZ.key:
        mine = slot_times_in_tz(b, tz)
        text += f"\n{tr(lang, 'your_time_lbl', tz=tz.key)}: " + " | ".join(f"`{t}`" for t in mine)
    return text


def fmt_when(dt, lang):
    """dt in Moscow time -> 'Friday 11/12/2026 20:00'."""
    return f"{WEEKDAYS[lang][dt.weekday()]} {dt.strftime('%d/%m/%Y %H:%M')}"


def resolve_datetime(b, date, time, tz):
    """Work out the event moment for base b. Typed date/time are read in time zone `tz`.
    Returns (datetime, None) or (None, error key)."""
    now = datetime.now(tz)
    date = (date or "").strip()
    time = (time or "").strip()

    if time:
        mt = TIME_RE.match(time)
        if not mt or int(mt.group(1)) >= 24 or int(mt.group(2)) >= 60:
            return None, "err_time_fmt"
        time = f"{int(mt.group(1)):02d}:{mt.group(2)}"

    if date:
        m_full = DATE_RE.match(date)
        m_day = DATE_ONLY_RE.match(date)
        if m_full:
            # full date + time typed by hand
            d, mo, y, hh, mm = map(int, m_full.groups())
            dt, err = make_dt(tz, y, mo, d, hh, mm)
            if err:
                return None, err
        elif m_day:
            d, mo, y = map(int, m_day.groups())
            if time:
                # that day at the typed time
                hh, mm = map(int, time.split(":"))
                dt, err = make_dt(tz, y, mo, d, hh, mm)
                if err:
                    return None, err
            else:
                # that day at a capture time of the base
                if not valid_times(b):
                    return None, "err_no_sched"
                try:
                    date_cls(y, mo, d)
                except ValueError:
                    return None, "err_dt_invalid"
                cands = sorted(slots_on_day(b, tz, y, mo, d))
                if not cands:
                    return None, "err_no_sched"
                future = [c for c in cands if c > now]
                dt = future[0] if future else cands[0]
        else:
            return None, "err_date_fmt"
    elif time:
        dt = next_time_of_day(tz, time)
        if not dt:
            return None, "err_dt_invalid"
    else:
        dt = next_capture(b)
        if not dt:
            return None, "err_no_sched"

    if dt < now:
        return None, "err_past"
    return dt, None


def new_event(b, dt, desc, user, lang):
    ev = {
        "id": next_event_id(),
        "base": b["nome"],
        "utc_iso": dt.astimezone(timezone.utc).isoformat(),
        "desc": desc or "",
        "author_id": user.id,
        "author_name": user.display_name,
        "lang": lang,
        "channel_id": None,
        "message_id": None,
        "attending": [], "maybe": [], "absent": [],
    }
    events.append(ev)
    save_json(EVENTS_FILE, events)
    return ev


def event_embed(ev, b):
    lang = ev.get("lang", "en")
    dt_utc = datetime.fromisoformat(ev["utc_iso"])
    dt_std = dt_utc.astimezone(STANDARD_TZ)
    ts = int(dt_utc.timestamp())
    kind = tr(lang, "kind_base" if b["tipo"] == "base" else "kind_fort")
    coord_line = f"### \U0001F4CD {tr(lang, 'map_square')}: `{b['coordinate']}`\n" if b.get("coordinate") else ""
    e = discord.Embed(
        title=tr(lang, "ev_title", base=base_display(b, lang)),
        description=(
            f"**{tr(lang, 'alliance_lbl')}:** {ALLIANCE}\n"
            f"**{tr(lang, 'zone_lbl')}:** {zone_display(b, lang)}\n"
            f"**{tr(lang, 'type_lbl')}:** {kind}\n"
            f"**{tr(lang, 'when_std')}:** {fmt_when(dt_std, lang)} (Europe/Moscow)\n"
            f"**{tr(lang, 'local_time')}:** <t:{ts}:F> (<t:{ts}:R>)\n\n"
            f"{coord_line}"
            f"{ev['desc'] or tr(lang, 'no_desc')}"
        ),
        color=0xE74C3C if b["tipo"] == "base" else 0xE67E22,
    )
    for key, icon, lst in (("st_attending", "\u2705", "attending"), ("st_maybe", "\u2753", "maybe"), ("st_absent", "\u274C", "absent")):
        e.add_field(
            name=f"{icon} {tr(lang, key)} ({len(ev[lst])})",
            value="\n".join(f"<@{i}>" for i in ev[lst]) or "\u2014",
            inline=False,
        )
    # mentions are not rendered in footers, so use the stored display name
    e.set_footer(text=tr(lang, "created_by", name=ev.get("author_name", "?"), id=ev["id"]) + " | " + tr(lang, "flag_hint"))
    return e


# ------------------------------------------------------------------
# RSVP BUTTONS (persistent, unique custom_id per event, labels follow the post language)
# ------------------------------------------------------------------
RSVP_STYLE = {
    "attending": (discord.ButtonStyle.success, "\u2705"),
    "maybe": (discord.ButtonStyle.secondary, "\u2753"),
    "absent": (discord.ButtonStyle.danger, "\u274C"),
}


async def handle_rsvp(interaction: discord.Interaction, event_id: int, status: str):
    lang = user_lang(interaction)
    ev = next((e for e in events if e["id"] == event_id), None)
    if not ev:
        return await interaction.response.send_message(tr(lang, "ev_not_found"), ephemeral=True)
    b = find_base(ev["base"])
    if not b:
        return await interaction.response.send_message(tr(lang, "base_gone"), ephemeral=True)
    uid = interaction.user.id
    for key in ("attending", "maybe", "absent"):
        if uid in ev[key]:
            ev[key].remove(uid)
    ev[status].append(uid)
    save_json(EVENTS_FILE, events)
    await interaction.response.edit_message(embed=event_embed(ev, b), view=RSVPView(event_id, ev.get("lang", "en")))


class RSVPButton(discord.ui.Button):
    def __init__(self, event_id: int, status: str, lang: str):
        style, emoji = RSVP_STYLE[status]
        super().__init__(label=tr(lang, f"st_{status}"), style=style, emoji=emoji, custom_id=f"rsvp:{event_id}:{status}")
        self.event_id = event_id
        self.status = status

    async def callback(self, interaction: discord.Interaction):
        await handle_rsvp(interaction, self.event_id, self.status)


class RSVPView(discord.ui.View):
    def __init__(self, event_id: int, lang: str = "en"):
        super().__init__(timeout=None)
        for status in ("attending", "maybe", "absent"):
            self.add_item(RSVPButton(event_id, status, lang))


# ------------------------------------------------------------------
# POSTING HELPERS (flags are added to every public post)
# ------------------------------------------------------------------
async def add_flags(message):
    for flag in FLAGS_TO_ADD:
        try:
            await message.add_reaction(flag)
        except discord.HTTPException:
            print("Could not add flag reactions (the bot needs Add Reactions + Read Message History in this channel).")
            return


async def post_event(interaction: discord.Interaction, ev, b, via_followup: bool):
    embed = event_embed(ev, b)
    view = RSVPView(ev["id"], ev["lang"])
    if via_followup:
        msg = await interaction.followup.send(embed=embed, view=view, wait=True)
    else:
        await interaction.response.send_message(embed=embed, view=view)
        msg = await interaction.original_response()
    ev["message_id"] = msg.id
    ev["channel_id"] = interaction.channel_id
    save_json(EVENTS_FILE, events)
    await add_flags(msg)


# ------------------------------------------------------------------
# GRAPHICAL INTERFACE: map -> base -> event
# ------------------------------------------------------------------
def builder_embed(lang, tz, zone, b):
    e = discord.Embed(title=tr(lang, "b_title"), color=0x3498DB)
    if not zone:
        e.description = tr(lang, "step1")
    elif not b:
        e.description = tr(lang, "step2", zone=zone_label(zone, lang))
    else:
        kind = tr(lang, "kind_base" if b["tipo"] == "base" else "kind_fort")
        coord = f"`{b['coordinate']}`" if b.get("coordinate") else tr(lang, "unknown")
        e.description = (
            f"\U0001F5FA\uFE0F {tr(lang, 'map_lbl')}: **{zone_label(zone, lang)}**\n"
            f"{kind}: **{base_display(b, lang)}**\n"
            f"### \U0001F4CD {tr(lang, 'map_square')}: {coord}\n"
            f"\U0001F550 {tr(lang, 'capture_times')}: {fmt_times(b, lang, tz)}\n\n"
            f"{tr(lang, 'step3')}"
        )
    return e


class ZoneSelect(discord.ui.Select):
    """Map (zone) dropdown. Used both in the public panel (persistent) and in the builder."""
    def __init__(self, lang, selected=None, custom_id=None):
        options = [
            discord.SelectOption(
                label=zone_label(z, lang)[:100], value=z[:100],
                description=tr(lang, "n_bases", n=len(bases_in_zone(z))),
                emoji="\U0001F5FA\uFE0F", default=(z == selected),
            )
            for z in zone_list()[:25]
        ]
        kwargs = {"custom_id": custom_id} if custom_id else {}
        super().__init__(placeholder=tr(lang, "choose_map"), min_values=1, max_values=1, options=options, **kwargs)


class BuilderZoneSelect(ZoneSelect):
    async def callback(self, interaction: discord.Interaction):
        v = self.view
        v.zone, v.base = self.values[0], None
        v.rebuild()
        await interaction.response.edit_message(embed=builder_embed(v.lang, v.tz, v.zone, v.base), view=v)


class BaseSelect(discord.ui.Select):
    def __init__(self, lang, zone, selected=None):
        options = []
        for b in bases_in_zone(zone)[:25]:
            icon = "\U0001F3F0" if b["tipo"] == "base" else "\U0001F3D5\uFE0F"
            info = " \u2022 ".join(x for x in [b.get("coordinate", ""), ", ".join(valid_times(b))] if x)
            options.append(discord.SelectOption(
                label=base_name(b, lang)[:100], value=b["nome"][:100],
                description=info[:100] or None, emoji=icon,
                default=(selected is not None and selected["nome"] == b["nome"]),
            ))
        super().__init__(placeholder=tr(lang, "choose_base"), min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        v = self.view
        v.base = find_base(self.values[0])
        v.rebuild()
        await interaction.response.edit_message(embed=builder_embed(v.lang, v.tz, v.zone, v.base), view=v)


class CreateButton(discord.ui.Button):
    def __init__(self, lang, enabled):
        super().__init__(label=tr(lang, "btn_create"), style=discord.ButtonStyle.success, emoji="\u2705", disabled=not enabled)

    async def callback(self, interaction: discord.Interaction):
        v = self.view
        dt, err = resolve_datetime(v.base, None, None, v.tz)
        if err:
            return await interaction.response.send_message(tr(v.lang, err), ephemeral=True)
        await v.publish(interaction, dt, "")


class CustomButton(discord.ui.Button):
    def __init__(self, lang, enabled):
        super().__init__(label=tr(lang, "btn_custom"), style=discord.ButtonStyle.primary, emoji="\U0001F5D3\uFE0F", disabled=not enabled)

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(CustomEventModal(self.view))


class CustomEventModal(discord.ui.Modal):
    def __init__(self, builder):
        lang = builder.lang
        super().__init__(title=tr(lang, "modal_title"))
        self.builder = builder
        times = slot_times_in_tz(builder.base, builder.tz) if builder.base else []
        time_ph = tr(lang, "modal_time_ph2", times=", ".join(times))[:100] if times else tr(lang, "modal_time_ph")
        self.date = discord.ui.TextInput(label=tr(lang, "modal_date"), required=False, max_length=16, placeholder=tr(lang, "modal_date_ph"))
        self.time = discord.ui.TextInput(label=tr(lang, "modal_time"), required=False, max_length=5, placeholder=time_ph)
        self.description = discord.ui.TextInput(
            label=tr(lang, "modal_desc"), style=discord.TextStyle.paragraph, required=False,
            max_length=500, placeholder=tr(lang, "modal_desc_ph"),
        )
        self.add_item(self.date)
        self.add_item(self.time)
        self.add_item(self.description)

    async def on_submit(self, interaction: discord.Interaction):
        dt, err = resolve_datetime(self.builder.base, self.date.value, self.time.value, self.builder.tz)
        if err:
            return await interaction.response.send_message(tr(self.builder.lang, err), ephemeral=True)
        await self.builder.publish(interaction, dt, self.description.value)


class BuilderView(discord.ui.View):
    """Private (ephemeral) wizard: map -> base -> create. Uses the member's language and time zone."""
    def __init__(self, lang, tz, zone=None, base=None):
        super().__init__(timeout=900)
        self.lang = lang
        self.tz = tz
        self.zone = zone
        self.base = base
        self.rebuild()

    def rebuild(self):
        self.clear_items()
        self.add_item(BuilderZoneSelect(self.lang, selected=self.zone))
        if self.zone:
            self.add_item(BaseSelect(self.lang, self.zone, self.base))
        self.add_item(CreateButton(self.lang, self.base is not None))
        self.add_item(CustomButton(self.lang, self.base is not None))

    async def publish(self, interaction: discord.Interaction, dt, desc):
        b = self.base
        ev = new_event(b, dt, desc, interaction.user, self.lang)
        await interaction.response.edit_message(
            content=tr(self.lang, "created_ok", base=base_display(b, self.lang)), embed=None, view=None)
        await post_event(interaction, ev, b, via_followup=True)
        self.stop()


class PanelZoneSelect(ZoneSelect):
    async def callback(self, interaction: discord.Interaction):
        lang, tz = user_lang(interaction), user_tz(interaction)
        zone = self.values[0]
        v = BuilderView(lang, tz, zone=zone)
        await interaction.response.send_message(embed=builder_embed(lang, tz, zone, None), view=v, ephemeral=True)


class PanelView(discord.ui.View):
    """Public panel posted with /panel: anyone picks a map and gets the private wizard."""
    def __init__(self, lang="en"):
        super().__init__(timeout=None)
        self.add_item(PanelZoneSelect(lang, custom_id="panel:zone"))


def panel_embed(lang):
    lines = [tr(lang, "panel_zone_line", zone=zone_label(z, lang), n=len(bases_in_zone(z))) for z in zone_list()]
    embed = discord.Embed(
        title=tr(lang, "panel_title", alliance=ALLIANCE),
        description=tr(lang, "panel_desc") + "\n\n" + "\n".join(lines),
        color=0xE74C3C,
    )
    embed.set_footer(text=tr(lang, "panel_footer") + " | " + tr(lang, "flag_hint"))
    return embed


# ------------------------------------------------------------------
# BOT
# ------------------------------------------------------------------
class AllianceBot(commands.Bot):
    async def setup_hook(self):
        # runs once (unlike on_ready, which can fire on every reconnect)
        self.add_view(PanelView("en"))
        now = datetime.now(timezone.utc)
        for e in events:
            if datetime.fromisoformat(e["utc_iso"]) > now:
                self.add_view(RSVPView(e["id"], e.get("lang", "en")))
        try:
            synced = await self.tree.sync()
            print(f"\u2705 {len(synced)} commands synced")
        except Exception as ex:
            print(f"Command sync error: {ex}")

    async def on_ready(self):
        print(f"\u2705 Bot online as {self.user}")

    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        """Flag reaction on a panel or event post: save the member's language and show the post in it."""
        if payload.user_id == self.user.id:
            return
        lang = FLAG_TO_LANG.get(str(payload.emoji))
        if not lang:
            return
        ev = next((e for e in events if e.get("message_id") == payload.message_id), None)
        panel = next((p for p in panels if p.get("message_id") == payload.message_id), None)
        if not ev and not panel:
            return

        set_user_lang(payload.user_id, lang)

        channel = self.get_channel(payload.channel_id)
        if channel is None:
            try:
                channel = await self.fetch_channel(payload.channel_id)
            except discord.HTTPException:
                return
        message = channel.get_partial_message(payload.message_id)

        try:
            if ev:
                b = find_base(ev["base"])
                if b:
                    ev["lang"] = lang
                    save_json(EVENTS_FILE, events)
                    await message.edit(embed=event_embed(ev, b), view=RSVPView(ev["id"], lang))
            else:
                panel["lang"] = lang
                save_json(PANELS_FILE, panels)
                await message.edit(embed=panel_embed(lang), view=PanelView(lang))
        except discord.HTTPException as ex:
            print(f"Could not edit the post after a flag reaction: {ex}")

        # keep the flags clean: remove the member's reaction (needs Manage Messages, optional)
        try:
            await message.remove_reaction(payload.emoji, discord.Object(id=payload.user_id))
        except discord.HTTPException:
            pass


intents = discord.Intents.default()
bot = AllianceBot(command_prefix="!", intents=intents)


@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    lang = user_lang(interaction)
    if isinstance(error, app_commands.MissingPermissions):
        msg = tr(lang, "err_perm")
    else:
        print(f"Command error: {error!r}")
        msg = tr(lang, "err_generic")
    if interaction.response.is_done():
        await interaction.followup.send(msg, ephemeral=True)
    else:
        await interaction.response.send_message(msg, ephemeral=True)


async def base_autocomplete(interaction: discord.Interaction, current: str):
    """Discord shows at most 25 suggestions: search by base name AND zone name (EN + RU)."""
    lang = user_lang(interaction)
    q = current.lower().strip() if current else ""
    out = []
    for b in bases:
        hay = " ".join([
            b.get("nome_en", ""), b["nome"],
            b.get("localita_en", ""), b.get("localita", ""),
        ]).lower()
        if q in hay:
            label = f"{base_name(b, lang)} \u2014 {zone_label(zone_of(b), lang)}"
            out.append(app_commands.Choice(name=label[:100], value=b["nome"][:100]))
    return out[:25]


async def time_autocomplete(interaction: discord.Interaction, current: str):
    """Suggest the capture times of the chosen base, shown on the member's own clock."""
    base_q = getattr(interaction.namespace, "base", None)
    b = find_base(base_q) if base_q else None
    if not b:
        return []
    seen = []
    for t in slot_times_in_tz(b, user_tz(interaction)):
        if t not in seen and current in t:
            seen.append(t)
    return [app_commands.Choice(name=t, value=t) for t in seen][:25]


async def tz_autocomplete(interaction: discord.Interaction, current: str):
    q = (current or "").lower().strip().replace(" ", "_")
    if not q:
        names = [z for z in POPULAR_TZ if z.lower() in ALL_TZ]
    else:
        names = [ALL_TZ[k] for k in sorted(ALL_TZ) if q in k]
    return [app_commands.Choice(name=z, value=z) for z in names[:25]]


# ------------------------------------------------------------------
# SLASH COMMANDS
# ------------------------------------------------------------------
@bot.tree.command(name="panel", description="(Admin) Post the battle event panel / Опубликовать панель событий")
@app_commands.checks.has_permissions(manage_guild=True)
async def panel_cmd(interaction: discord.Interaction):
    lang = user_lang(interaction)
    await interaction.response.send_message(embed=panel_embed(lang), view=PanelView(lang))
    msg = await interaction.original_response()
    panels.append({"channel_id": interaction.channel_id, "message_id": msg.id, "lang": lang})
    save_json(PANELS_FILE, panels)
    await add_flags(msg)


@bot.tree.command(name="battle", description="Create a battle event with menus / Создать событие через меню")
async def battle_cmd(interaction: discord.Interaction):
    lang, tz = user_lang(interaction), user_tz(interaction)
    await interaction.response.send_message(embed=builder_embed(lang, tz, None, None), view=BuilderView(lang, tz), ephemeral=True)


@bot.tree.command(name="language", description="Choose your language / Выберите язык")
@app_commands.describe(language="English or Русский")
@app_commands.choices(language=[
    app_commands.Choice(name="English \U0001F1EC\U0001F1E7", value="en"),
    app_commands.Choice(name="Русский \U0001F1F7\U0001F1FA", value="ru"),
])
async def language_cmd(interaction: discord.Interaction, language: app_commands.Choice[str]):
    set_user_lang(interaction.user.id, language.value)
    await interaction.response.send_message(tr(language.value, "lang_set"), ephemeral=True)


@bot.tree.command(name="timezone", description="Set your time zone / Задать ваш часовой пояс")
@app_commands.describe(zone="e.g. Europe/Moscow, Europe/Rome / например Europe/Moscow")
@app_commands.autocomplete(zone=tz_autocomplete)
async def timezone_cmd(interaction: discord.Interaction, zone: str):
    lang = user_lang(interaction)
    key = normalize_tz(zone)
    if not key:
        return await interaction.response.send_message(tr(lang, "tz_bad", q=zone[:60]), ephemeral=True)
    set_user_tz(interaction.user.id, key)
    now = datetime.now(ZoneInfo(key)).strftime("%H:%M")
    await interaction.response.send_message(tr(lang, "tz_set", tz=key, now=now), ephemeral=True)


@bot.tree.command(name="bases", description="List bases by zone with capture times / Список баз по зонам")
@app_commands.describe(location="Filter by zone / Фильтр по зоне")
async def bases_cmd(interaction: discord.Interaction, location: str = None):
    lang = user_lang(interaction)
    zones = zone_list()
    if location:
        q = location.lower()
        zones = [z for z in zones if q in z.lower() or q in zone_label(z, "ru").lower()]
        if not zones:
            all_z = ", ".join(zone_label(z, lang) for z in zone_list())
            return await interaction.response.send_message(tr(lang, "no_zone", q=location, zones=all_z), ephemeral=True)
    lines = []
    for z in zones:
        lines.append(f"**\U0001F4CD {zone_label(z, lang)}**")
        for b in bases_in_zone(z):
            icon = "\U0001F3F0" if b["tipo"] == "base" else "\U0001F3D5\uFE0F"
            coord = f" \U0001F4CD`{b['coordinate']}`" if b.get("coordinate") else ""
            lines.append(f"{icon} `{base_display(b, lang)}`{coord} \u2014 {fmt_times(b, lang)}")
        lines.append("")
    text = "\n".join(lines)
    if len(text) > 4000:  # embed description limit is 4096
        text = text[:4000].rsplit("\n", 1)[0] + "\n" + tr(lang, "truncated")
    embed = discord.Embed(title=tr(lang, "bases_title", alliance=ALLIANCE), description=text, color=0x2ECC71)
    embed.set_footer(text=tr(lang, "bases_footer"))
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="base", description="Details of a base and its capture times / Данные о базе и время захвата")
@app_commands.describe(name="Base name, English or Russian / Название базы")
@app_commands.autocomplete(name=base_autocomplete)
async def base_cmd(interaction: discord.Interaction, name: str):
    lang, tz = user_lang(interaction), user_tz(interaction)
    b = find_base(name)
    if not b:
        sample = "\n".join(f"`{base_display(x, lang)}`" for x in bases[:15])
        return await interaction.response.send_message(tr(lang, "base_not_found", sample=sample), ephemeral=True)
    kind = tr(lang, "kind_base" if b["tipo"] == "base" else "kind_fort")
    embed = discord.Embed(title=f"{kind} \u2014 {base_display(b, lang)}", color=0x3498DB)
    embed.add_field(name=tr(lang, "zone_lbl"), value=zone_display(b, lang), inline=False)
    if b.get("coordinate"):
        embed.add_field(name=f"\U0001F4CD {tr(lang, 'map_square')}", value=f"`{b['coordinate']}`", inline=True)
    embed.add_field(name=tr(lang, "capture_field"), value=fmt_times(b, lang, tz), inline=False)
    embed.set_footer(text=tr(lang, "base_footer"))
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="event", description="Quick event creation, time from the base schedule / Быстрое создание события")
@app_commands.describe(
    base="Base (autocomplete) / База (подсказки)",
    date="dd/mm/yyyy [hh:mm] in your time zone; empty = next capture / пусто = ближайший захват",
    time="hh:mm in your time zone (suggestions = base schedule) / чч:мм в вашем поясе",
    description="Battle details / Детали боя",
)
@app_commands.autocomplete(base=base_autocomplete, time=time_autocomplete)
async def event_cmd(interaction: discord.Interaction, base: str, date: str = None, time: str = None, description: str = None):
    lang, tz = user_lang(interaction), user_tz(interaction)
    b = find_base(base)
    if not b:
        return await interaction.response.send_message(tr(lang, "invalid_base"), ephemeral=True)
    dt, err = resolve_datetime(b, date, time, tz)
    if err:
        return await interaction.response.send_message(tr(lang, err), ephemeral=True)
    ev = new_event(b, dt, description, interaction.user, lang)
    await post_event(interaction, ev, b, via_followup=False)


@bot.tree.command(name="events", description="Upcoming battle events / Предстоящие боевые события")
async def events_cmd(interaction: discord.Interaction):
    lang = user_lang(interaction)
    now = datetime.now(timezone.utc)
    upcoming = sorted([e for e in events if datetime.fromisoformat(e["utc_iso"]) > now], key=lambda e: e["utc_iso"])
    if not upcoming:
        return await interaction.response.send_message(tr(lang, "events_none"), ephemeral=True)
    lines = []
    for e in upcoming[:15]:
        b = find_base(e["base"])
        dt_std = datetime.fromisoformat(e["utc_iso"]).astimezone(STANDARD_TZ)
        coord = f" \U0001F4CD`{b['coordinate']}`" if b and b.get("coordinate") else ""
        lines.append(tr(lang, "events_line", base=base_display(b, lang) if b else e["base"], coord=coord,
                        when=dt_std.strftime("%d/%m %H:%M"), n=len(e["attending"]), id=e["id"]))
    embed = discord.Embed(title=tr(lang, "events_title", alliance=ALLIANCE), description="\n".join(lines), color=0x9B59B6)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="cancel", description="(Admin) Cancel an event / Отменить событие")
@app_commands.describe(event_id="Event ID (in the post footer or /events) / ID события")
@app_commands.checks.has_permissions(manage_guild=True)
async def cancel_cmd(interaction: discord.Interaction, event_id: int):
    global events
    lang = user_lang(interaction)
    before = len(events)
    events = [e for e in events if e["id"] != event_id]
    if len(events) == before:
        return await interaction.response.send_message(tr(lang, "cancel_nf"), ephemeral=True)
    save_json(EVENTS_FILE, events)
    await interaction.response.send_message(tr(lang, "cancelled", id=event_id))


@bot.tree.command(name="settimes", description="(Admin) Set a base's capture times, Moscow time / Время захвата базы (МСК)")
@app_commands.describe(base="Base (autocomplete) / База", times="Moscow time, e.g. 10:00, 14:00 / по Москве, например 10:00, 14:00")
@app_commands.autocomplete(base=base_autocomplete)
@app_commands.checks.has_permissions(manage_guild=True)
async def settimes_cmd(interaction: discord.Interaction, base: str, times: str):
    lang = user_lang(interaction)
    b = find_base(base)
    if not b:
        return await interaction.response.send_message(tr(lang, "st_base_nf"), ephemeral=True)
    parsed = []
    for t in re.split(r"[,;]\s*", times):
        mt = TIME_RE.match(t)
        if mt and int(mt.group(1)) < 24 and int(mt.group(2)) < 60:
            parsed.append(f"{int(mt.group(1)):02d}:{mt.group(2)}")
    if not parsed:
        return await interaction.response.send_message(tr(lang, "st_bad"), ephemeral=True)
    b["orari"] = sorted(set(parsed))
    save_json(BASES_FILE, bases)
    await interaction.response.send_message(
        tr(lang, "st_ok", base=base_display(b, lang), times=", ".join(f"`{t}`" for t in b["orari"])))


# ------------------------------------------------------------------
# STARTUP
# ------------------------------------------------------------------
if __name__ == "__main__":
    if TOKEN == "PUT_YOUR_TOKEN_HERE":
        print("\u26A0\uFE0F Set the token: DISCORD_TOKEN environment variable or edit TOKEN in bot.py")
    bot.run(TOKEN)
