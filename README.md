# osu! Map Notifier

A simple pet project made for personal use. It monitors osu! beatmapsets and sends notifications to configured Discord channels.

The code is mostly spaghetti, so don't expect anything fancy.

**Invite URL:** https://discord.com/oauth2/authorize?client_id=1558110914002288730&permissions=4503737066704192&integration_type=0&scope=bot+applications.commands

## Features

- Automatically monitors new and updated beatmapsets at a configurable interval.
- Sends notifications to configured Discord channels.
- Supports independent notification channel settings for each Discord server.
- Retrieves beatmapset information by ID.
- Supports manual beatmapset checks.
- Stores application data and server settings in SQLite.
- Logs application events and errors.
- Calculates PP for specific mods and accuracy values. For example, `!get-pp` can display beatmap attributes such as AR, OD, HP, and CS (calculated with the specified mods), as well as PP values for 95%, 98%, 99%, and 100% accuracy.
- Allows server administrators to select which gamemodes (osu!standard, osu!taiko, osu!catch, osu!mania) the bot should monitor for new beatmapsets in the Ranked and Qualified sections.
- Calculates PP for all available ranked mod combinations at 100% accuracy. More calculated attributes are a work in progress.

## Commands

| Command | Description |
|---|---|
| `/beatmap <beatmapset_id>` | Get beatmapset information. |
| `/setchannel <channel>` | Configure the notification channel. |
| `!check [limit]` | Manually check recent beatmapsets. |
| `!beatmap <beatmapset_id>` | Get beatmapset information. |
| `!setchannel <channel>` | Configure the notification channel. |
| `!setgamemode` | Opens a menu where you can select which gamemodes the bot should monitor. |
| `!get-pp <beatmap_id> <mods> <gamemode>` | Calculate PP for a specific beatmap, mod combination, and gamemode. |
| `!get-pp-all <beatmap_id> <gamemode>` | Calculate PP for all available ranked mod combinations in the specified gamemode. |

## Tech Stack

- Python
- discord.py
- osu! API v2
- httpx
- SQLAlchemy
- SQLite
- Alembic

## Installation

```bash
git clone <repository-url>
cd osu_map_notificator

python -m venv .venv
.venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
DISCORD_TOKEN=your_discord_bot_token
OSU_CLIENT_ID=your_osu_client_id
OSU_CLIENT_SECRET=your_osu_client_secret
```

Apply database migrations and start the bot:

```bash
alembic upgrade head
python -m main
```

## Requirements

- A Discord application and bot token.
- osu! API v2 application credentials.
- Appropriate bot permissions.
- Slash commands must be synchronized before use.