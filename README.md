# Discord VC Stay-Bot (Free Tier — No Credit Card)

A Discord bot that joins a specific Voice Channel and stays connected **forever** to keep the VC's online time climbing. Hosted on **Render.com's free Web Service tier** — no credit card required.

---

## How It Works

- The bot joins your target Voice Channel and sits there silently
- A tiny Flask web server runs alongside it, responding to health checks
- Render sees it as a healthy web service and keeps it running 24/7
- **Free tier gives 750 instance hours/month** — enough for ~31 days non-stop
- **No credit card needed** for the free web service

---

## Step 1 — Create the Bot on Discord

1. Go to **[Discord Developer Portal](https://discord.com/developers/applications)**
2. Click **New Application** → give it a name (e.g. "VC Bot")
3. Go to **Bot** tab (left sidebar) → click **Reset Token** → **copy the token**
4. Under the Bot tab, enable these **Privileged Gateway Intents**:
   - ✅ Presence Intent
   - ✅ Server Members Intent
   - ✅ **Message Content Intent**
5. Go to **OAuth2 → URL Generator**:
   - Scopes: `bot`
   - Bot Permissions: **Connect** and **View Channels** (under Voice permissions)
6. Copy the generated URL, open it in your browser, and invite the bot to your server

---

## Step 2 — Get Your IDs

Enable Developer Mode first:
> Discord → User Settings → Advanced → **Developer Mode** ON

- **Guild (Server) ID:** Right-click your server icon → **Copy Server ID**
- **Voice Channel ID:** Right-click the target voice channel → **Copy Channel ID**

---

## Step 3 — Push to GitHub

```bash
cd vc-bot
git init
git add .
git commit -m "Discord VC stay-bot"
# Create a repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

---

## Step 4 — Deploy on Render.com (FREE — No Credit Card)

1. Go to **[render.com](https://render.com)** → **Sign Up** (use your GitHub account — no credit card needed)
2. Click **New +** → **Web Service** (NOT Background Worker)
3. **Connect your GitHub repo** (the one you just pushed)
4. Configure the service:

   | Setting | Value |
   |---------|-------|
   | **Name** | `discord-vc-bot` (or anything) |
   | **Region** | Pick closest to your Discord server |
   | **Branch** | `main` |
   | **Runtime** | `Python 3` |
   | **Build Command** | `pip install -r requirements.txt` |
   | **Start Command** | `python bot.py` |
   | **Instance Type** | ⭐ **Free** |

5. Click **Advanced** → **Add Environment Variable** and add these:

   | Key | Value |
   |-----|-------|
   | `DISCORD_BOT_TOKEN` | Your bot token from Step 1 |
   | `GUILD_ID` | Your server ID from Step 2 |
   | `VOICE_CHANNEL_ID` | Your voice channel ID from Step 2 |

6. Click **Create Web Service** → it will build and deploy automatically

---

## Step 5 — Keep It Alive (Prevent Spin-Down)

Render's free tier **spins down after 15 minutes of no traffic**. To keep it alive 24/7, use a free uptime monitor to ping your service URL every 5 minutes.

### Option A: UptimeRobot (Recommended — Free)
1. Go to **[uptimerobot.com](https://uptimerobot.com)** → Sign up free
2. Click **Add New Monitor**
3. Settings:
   - **Monitor Type:** HTTP(s)
   - **Friendly Name:** VC Bot
   - **URL:** Your Render service URL (e.g. `https://discord-vc-bot.onrender.com`)
   - **Interval:** 5 minutes
4. Click **Create Monitor** — done!

### Option B: Cron-Job.org (Alternative)
1. Go to **[cron-job.org](https://cron-job.org)** → Sign up free
2. Create a new cron job
3. URL: Your Render service URL
4. Set to run every 5 minutes

---

## Step 6 — Verify Everything Works

Check **Render logs** — you should see:
```
[INFO] Starting web server on port 10000
[INFO] Starting Discord bot...
Bot is online as: VC Bot#1234
[INFO] Joining voice channel: General
[INFO] Successfully connected to the voice channel!
[OK] Still connected to VC | Users in channel: 1
```

Also check `https://your-app.onrender.com/health` in your browser — it should show:
```json
{
  "status": "alive",
  "bot": "VC Bot#1234",
  "guild": "Your Server Name",
  "voice": "connected to Your VC Name"
}
```

Go to your Discord server — the bot should be sitting in the voice channel. That's it!

---

## Understanding the Free Tier Limits

| Resource | Limit |
|----------|-------|
| Instance hours | 750/month (enough for 1 service 24/7) |
| RAM | 512 MB (plenty for this bot) |
| CPU | 0.1 vCPU |
| Bandwidth | 5 GB/month (bot uses almost none) |
| Credit card | **Not required** |

> ⚠️ If you exceed 750 hours in a month, all free services pause until next month. One bot = ~744 hours/month, so you're fine.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Bot doesn't appear in VC | Check Render logs for errors. Verify IDs are correct (numbers, not names) |
| Render says "Crashed" | Usually a bad bot token. Double-check `DISCORD_BOT_TOKEN` |
| Bot keeps disappearing | Your uptime monitor isn't working. Check UptimeRobot/Cron-Job |
| Logs show "Guild not found" | Bot hasn't been invited to the server. Re-invite using the OAuth2 URL |
| Service spins down | Increase ping frequency to every 3-4 minutes |

---

## Stopping the Bot

To stop the bot from staying in the VC:
1. Go to Render Dashboard → your service → **Pause Service**
2. Or kick the bot from the voice channel manually in Discord
