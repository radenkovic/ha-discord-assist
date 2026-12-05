"""Discord -> Home Assistant conversation agent bridge.

Messages from allowed users (DMs, or channel messages that @mention the bot)
are sent to a Home Assistant conversation agent; the reply is posted back.
Send "!reset" to start a fresh conversation in that channel.

Configuration comes from environment variables (set by run.sh in the add-on,
or by a .env file when run standalone):
  DISCORD_BOT_TOKEN, HA_URL, HA_TOKEN, HA_AGENT_ID, ALLOWED_USERS
"""

import logging
import os

import aiohttp
import discord

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

DISCORD_BOT_TOKEN = os.environ["DISCORD_BOT_TOKEN"]
HA_URL = os.environ["HA_URL"].rstrip("/")
HA_TOKEN = os.environ["HA_TOKEN"]
HA_AGENT_ID = os.environ.get("HA_AGENT_ID", "").strip()
# Usernames or numeric user IDs, comma-separated.
ALLOWED_USERS = {
    u.strip().lower() for u in os.environ.get("ALLOWED_USERS", "").split(",") if u.strip()
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("discord-assist")

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

# One HA conversation per Discord channel, so follow-ups keep context.
conversations: dict[int, str] = {}
http: aiohttp.ClientSession | None = None


def is_allowed(user: discord.abc.User) -> bool:
    return user.name.lower() in ALLOWED_USERS or str(user.id) in ALLOWED_USERS


async def ask_home_assistant(text: str, channel_id: int) -> str:
    payload = {"text": text}
    if HA_AGENT_ID:
        payload["agent_id"] = HA_AGENT_ID
    if channel_id in conversations:
        payload["conversation_id"] = conversations[channel_id]

    async with http.post(
        f"{HA_URL}/api/conversation/process",
        json=payload,
        headers={"Authorization": f"Bearer {HA_TOKEN}"},
        timeout=aiohttp.ClientTimeout(total=90),
    ) as resp:
        if resp.status != 200:
            body = await resp.text()
            log.error("HA returned %s: %s", resp.status, body[:500])
            return f"Home Assistant error {resp.status}."
        data = await resp.json()

    if data.get("conversation_id"):
        conversations[channel_id] = data["conversation_id"]
    speech = data.get("response", {}).get("speech", {}).get("plain", {}).get("speech")
    return speech or "(no reply)"


def chunks(text: str, size: int = 1900):
    for i in range(0, len(text), size):
        yield text[i : i + size]


@client.event
async def on_ready():
    global http
    if http is None:
        http = aiohttp.ClientSession()
    log.info(
        "Logged in as %s; agent: %s; allowed users: %s",
        client.user,
        HA_AGENT_ID or "(HA default)",
        ", ".join(sorted(ALLOWED_USERS)) or "NONE - add allowed_users or nobody can use the bot",
    )


@client.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    is_dm = isinstance(message.channel, discord.DMChannel)
    mentioned = client.user in message.mentions
    if not (is_dm or mentioned):
        return

    if not is_allowed(message.author):
        log.warning("Ignored message from %s (id %s)", message.author.name, message.author.id)
        return

    text = message.content
    if mentioned:
        text = text.replace(f"<@{client.user.id}>", "").replace(f"<@!{client.user.id}>", "")
    text = text.strip()
    if not text:
        return

    if text.lower() == "!reset":
        conversations.pop(message.channel.id, None)
        await message.reply("Conversation reset.")
        return

    log.info("%s: %s", message.author.name, text)
    async with message.channel.typing():
        try:
            reply = await ask_home_assistant(text, message.channel.id)
        except Exception as e:  # network errors, timeouts
            log.exception("Request to Home Assistant failed")
            reply = f"Couldn't reach Home Assistant: {type(e).__name__}"

    for part in chunks(reply):
        await message.reply(part, mention_author=False)


if __name__ == "__main__":
    client.run(DISCORD_BOT_TOKEN, log_handler=None)
