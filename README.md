<<<<<<< ours
# TeraBox Downloader & Player Bot

A Telegram Bot built with Python (Pyrogram + FastAPI) that allows users to download and stream videos from TeraBox links. Features include a manual premium system (QR payment), daily free limits, and an admin panel.

## Features

- 🎥 **TeraBox Downloader**: Extracts direct download links and video metadata.
- ▶️ **Online Streaming**: Stream videos directly bypassing TeraBox ads (using a proxy).
- 📅 **Daily Limits**: Free users get 3 downloads/streams per day.
- 💎 **Premium System**: Manual QR payment & admin approval workflow.
- 👮‍♂️ **Admin Panel**: Manage users, approve payments, and view stats.

## Prerequisites

- Python 3.9+
- MongoDB (Atlas or Local)
- Telegram Bot Token (from @BotFather)
- Terraform API ID & Hash (from my.telegram.org)
- **TeraBox Cookies** (`ndus` and `lang`)

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/terabox-bot.git
   cd terabox-bot
   ```

2. **Install dependencies**:
=======
# Terabox Telegram Bot (Streaming + Download)

Production-ready Telegram bot built with **aiogram**, **FastAPI**, **PostgreSQL**, **Redis**, **Celery**, and **FFmpeg-ready** infrastructure. The bot validates Terabox links, delegates processing to a dedicated service module, and offers streaming/downloading with free & premium tiers.

> **Disclaimer**: This project processes only publicly accessible Terabox links. Do not use it for DRM-protected or private content.

## ✅ Features
- **Free & Premium tiers** with daily limits and fast/slow processing.
- **Streaming & Download** options (direct link + Telegram sharing).
- **Queue system** using Celery for high load.
- **Usage tracking & history**
- **Favorites list**
- **Admin broadcast** and basic admin APIs
- **Rate limiting, anti-spam filters, link validation**

## 📁 Project Structure
```
app/
├── api/
│   ├── routes/
│   │   ├── admin.py
│   │   ├── health.py
│   │   ├── payments.py
│   │   └── terabox.py
│   ├── deps.py
│   └── __init__.py
├── bot/
│   ├── handlers/
│   │   ├── account.py
│   │   ├── admin.py
│   │   ├── favorites.py
│   │   ├── help.py
│   │   ├── links.py
│   │   ├── start.py
│   │   ├── status.py
│   │   └── upgrade.py
│   ├── middlewares/
│   │   ├── rate_limit.py
│   │   └── spam.py
│   ├── keyboards.py
│   └── main.py
├── core/
│   ├── config.py
│   └── logging.py
├── db/
│   ├── base.py
│   ├── models.py
│   └── session.py
├── schemas/
│   ├── payment.py
│   ├── terabox.py
│   └── user.py
├── services/
│   ├── backend_api.py
│   ├── downloads.py
│   ├── limits.py
│   ├── payments.py
│   ├── streaming.py
│   ├── tasks.py
│   └── terabox/
│       ├── client.py
│       └── processor.py
├── utils/
│   ├── time.py
│   └── validators.py
├── celery_app.py
└── main.py
```

## ⚙️ Setup
1. **Copy environment**
   ```bash
   cp .env.example .env
   ```
2. Update `.env` values.
3. Install dependencies:
>>>>>>> theirs
   ```bash
   pip install -r requirements.txt
   ```

<<<<<<< ours
3. **Configure Environment**:
   - Rename `.env.example` to `.env`.
   - Fill in the details:
     ```env
     API_ID=12345
     API_HASH=abcdef...
     BOT_TOKEN=12345:ABCDEF...
     MONGO_URI=mongodb+srv://...
     TERABOX_COOKIE_NDUS=...
     TERABOX_COOKIE_LANG=en
     ADMIN_IDS=12345678,87654321
     BASE_URL=http://your-server-ip:8000
     ```

4. **Verify Assets**:
   - Ensure `assets/qr.png` exists (replace with your own payment QR code).

## Running the Bot

Start the server (this runs both the Bot and the Streaming API):

```bash
python -m server.main
```

The bot will start causing polling, and the API will listen on port 8000.

## Usage

1. **Send Link**: Paste a TeraBox link in the bot.
2. **Download**: Click "Download" to get the link.
3. **Stream**: Click "Watch Online" to get a streamable URL.
4. **Premium**: Send `/premium` to see plans. Pay via QR and send the screenshot.
5. **Admin**: Admins receive the screenshot and can Approve/Reject via buttons.

## Deployment

Deploy on **VPS**, **Heroku**, or **Render**.
- Ensure `python -m server.main` is the start command.
- Set environment variables in your hosting provider's dashboard.

## Project Structure

```
/
├── bot/             # Telegram Bot Logic (Pyrogram)
├── server/          # FastAPI Server & Streaming Proxy
├── database/        # MongoDB Models & Connection
├── assets/          # Static assets (QR code)
├── config.py        # Configuration Loader
├── requirements.txt # Dependencies
└── README.md        # Documentation
```
=======
## 🚀 Run the API
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🤖 Run the Telegram Bot
```bash
python -m app.bot.main
```

## 🧰 Run Celery Worker
```bash
celery -A app.celery_app.celery_app worker --loglevel=info
```

## 📦 Database (PostgreSQL)
Schema includes:
- `users`
- `usage_logs`
- `payments`
- `favorites`

## 🔐 Admin API (Basic)
Protected with `X-Admin-Token` header matching admin Telegram IDs.

- `/admin/users`
- `/admin/payments`
- `/admin/usage`
- `/admin/ban/{user_id}`
- `/admin/unban/{user_id}`
- `/admin/limits/{user_id}?limit=10`

## ⚠️ Notes
- **Bot does not scrape Terabox directly.** All link processing is handled by the `TeraboxProcessor` service layer and exposed via FastAPI.
- Premium upgrades are mockable via `/upgrade`, you can integrate payment provider callbacks in `services/payments.py`.

>>>>>>> theirs
