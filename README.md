# Discord Assist for Home Assistant

Control your home from Discord through any Home Assistant conversation agent,
such as Claude via the Anthropic or OpenRouter integration.

## Install

[![Add repository](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fradenkovic%2Fha-discord-assist)

Or: Settings → Add-ons → Add-on store → ⋮ → Repositories → add
`https://github.com/radenkovic/ha-discord-assist`, then install **Discord Assist**.

See [the add-on docs](discord_assist/DOCS.md) for setup.

## Run without Home Assistant OS

`discord_assist/bot.py` also runs standalone. Create a `.env` next to it with
`DISCORD_BOT_TOKEN`, `HA_URL`, `HA_TOKEN` (a long-lived access token),
`HA_AGENT_ID` and `ALLOWED_USERS`, then:

```bash
pip install discord.py aiohttp python-dotenv
python bot.py
```
