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
   ```bash
   pip install -r requirements.txt
   ```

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
