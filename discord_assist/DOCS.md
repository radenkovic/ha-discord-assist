# Discord Assist

Talk to your Home Assistant conversation agent from Discord. Send the bot a
direct message, or @mention it in a server channel, and it forwards the text to
the agent and replies with the answer. Works with any agent: Claude (Anthropic
or OpenRouter integration), OpenAI, Ollama, or Home Assistant's built-in one.

## Setup

1. **Create a Discord bot** at <https://discord.com/developers/applications>:
   New Application → **Bot** → Reset Token (copy it) → turn on
   **Message Content Intent**. Then OAuth2 → URL Generator → scope `bot`,
   permissions *Send Messages* and *Read Message History* → open the URL to
   invite the bot to your server.
2. **Pick a conversation agent.** Set one up under Settings → Voice
   assistants, and expose the entities it may control in the *Expose* tab.
   Find its entity ID (e.g. `conversation.claude`) under Settings → Entities.
3. **Configure this add-on:** paste the bot token, the agent ID, and the
   Discord usernames (or numeric user IDs) allowed to use it. Start it.

## Usage

- DM the bot, or @mention it in a channel.
- Follow-up questions keep context per channel. Send `!reset` to start over.

## Security

The bot can control whatever entities you exposed to the agent. Only list
people you trust in **Allowed users**; everyone else is ignored and logged.
Numeric user IDs are safer than usernames (Discord → Settings → Advanced →
Developer Mode, then right-click a user → Copy User ID).
