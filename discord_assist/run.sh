#!/usr/bin/with-contenv bashio

if ! bashio::config.has_value 'discord_bot_token'; then
    bashio::exit.nok "Set discord_bot_token in the add-on configuration."
fi

export DISCORD_BOT_TOKEN="$(bashio::config 'discord_bot_token')"
export HA_AGENT_ID="$(bashio::config 'agent_id')"
export ALLOWED_USERS="$(bashio::config 'allowed_users' | paste -sd, -)"
# The Supervisor proxies Home Assistant's API for add-ons with homeassistant_api: true.
export HA_URL="http://supervisor/core"
export HA_TOKEN="${SUPERVISOR_TOKEN}"

bashio::log.info "Starting Discord Assist"
exec python3 -u /app/bot.py
