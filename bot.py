import os
import asyncio
import threading
import discord
from discord.ext import tasks
from flask import Flask

# ── Configuration (set these as environment variables on Render) ──
TOKEN = os.environ.get("DISCORD_BOT_TOKEN")
GUILD_ID = int(os.environ.get("GUILD_ID", "0"))
VOICE_CHANNEL_ID = int(os.environ.get("VOICE_CHANNEL_ID", "0"))
PORT = int(os.environ.get("PORT", "10000"))  # Render assigns this automatically

intents = discord.Intents.default()
intents.voice_states = True
intents.guilds = True

client = discord.Client(intents=intents)

# ── Flask health-check server (keeps Render from spinning us down) ──
app = Flask(__name__)

@app.route("/")
def health():
    return {"status": "alive", "guild": GUILD_ID, "vc": VOICE_CHANNEL_ID}

@app.route("/health")
def health_detailed():
    guild = client.get_guild(GUILD_ID)
    vc_info = "disconnected"
    if guild and guild.voice_client and guild.voice_client.is_connected():
        vc_info = f"connected to {guild.voice_client.channel.name}"
    return {
        "status": "alive",
        "bot": str(client.user),
        "guild": guild.name if guild else "unknown",
        "voice": vc_info,
    }


def run_flask():
    """Run Flask in a background thread so it doesn't block the bot."""
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)


# ── Core: join the voice channel ──
async def join_vc():
    """Find the target voice channel and connect to it."""
    guild = client.get_guild(GUILD_ID)
    if guild is None:
        print(f"[ERROR] Guild {GUILD_ID} not found. Is the bot in the server?")
        return None

    channel = guild.get_channel(VOICE_CHANNEL_ID)
    if channel is None:
        print(f"[ERROR] Voice channel {VOICE_CHANNEL_ID} not found.")
        return None

    if not isinstance(channel, discord.VoiceChannel):
        print(f"[ERROR] Channel {VOICE_CHANNEL_ID} is not a voice channel.")
        return None

    # If already connected to this channel, return existing connection
    if guild.voice_client and guild.voice_client.is_connected():
        if guild.voice_client.channel.id == VOICE_CHANNEL_ID:
            print("[INFO] Already connected to the target VC.")
            return guild.voice_client
        else:
            print("[INFO] Moving from another VC to the target VC...")
            await guild.voice_client.move_to(channel)
            return guild.voice_client

    print(f"[INFO] Joining voice channel: {channel.name} in {guild.name}")
    vc = await channel.connect()
    print("[INFO] Successfully connected to the voice channel!")
    return vc


# ── Background loop: make sure we stay connected forever ──
@tasks.loop(seconds=30)
async def keep_alive():
    """Check connection every 30 seconds and reconnect if needed."""
    guild = client.get_guild(GUILD_ID)
    if guild is None:
        return

    vc = guild.voice_client

    # Not connected at all → rejoin
    if vc is None or not vc.is_connected():
        print("[WARN] Not connected. Attempting to rejoin...")
        try:
            await join_vc()
        except Exception as e:
            print(f"[ERROR] Rejoin failed: {e}")
        return

    # Connected but wrong channel → move back
    if vc.channel.id != VOICE_CHANNEL_ID:
        print("[WARN] In wrong channel. Moving back...")
        try:
            channel = guild.get_channel(VOICE_CHANNEL_ID)
            await vc.move_to(channel)
            print("[INFO] Moved back to target VC.")
        except Exception as e:
            print(f"[ERROR] Move back failed: {e}")
        return

    # Everything is fine
    print(f"[OK] Still connected to VC | Users in channel: {len(vc.channel.members)}")


# ── Bot events ──
@client.event
async def on_ready():
    print(f"═══════════════════════════════════════")
    print(f"  Bot is online as: {client.user}")
    print(f"  Target guild ID:  {GUILD_ID}")
    print(f"  Target VC ID:     {VOICE_CHANNEL_ID}")
    print(f"  Web server port:  {PORT}")
    print(f"═══════════════════════════════════════")

    await join_vc()

    # Start the keep-alive loop if not already running
    if not keep_alive.is_running():
        keep_alive.start()


@client.event
async def on_disconnect():
    print("[WARN] Bot disconnected from Discord. Will auto-reconnect...")


@client.event
async def on_resumed():
    print("[INFO] Bot resumed session. Checking VC connection...")
    guild = client.get_guild(GUILD_ID)
    if guild:
        vc = guild.voice_client
        if vc is None or not vc.is_connected():
            print("[WARN] VC lost after resume. Rejoining...")
            await join_vc()


# ── Handle voice state changes (kicked from VC, etc.) ──
@client.event
async def on_voice_state_update(member, before, after):
    """If the bot gets disconnected from the VC, rejoin immediately."""
    if member.id != client.user.id:
        return

    # Bot was in a VC but now isn't → rejoin
    if before.channel is not None and after.channel is None:
        print(f"[WARN] Bot was kicked/disconnected from VC. Rejoining in 5s...")
        await asyncio.sleep(5)
        await join_vc()


# ── Start ──
if __name__ == "__main__":
    if not TOKEN:
        print("[FATAL] DISCORD_BOT_TOKEN environment variable is not set!")
        exit(1)
    if not GUILD_ID or not VOICE_CHANNEL_ID:
        print("[FATAL] GUILD_ID and VOICE_CHANNEL_ID must be set!")
        exit(1)

    print("[INFO] Starting web server on port", PORT)
    # Start Flask in a background thread
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    print("[INFO] Starting Discord bot...")
    client.run(TOKEN)
