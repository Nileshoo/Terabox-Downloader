import os


def _get_env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and (value is None or value == ""):
        raise RuntimeError(f"Missing required env var: {name}")
    return value


def _get_int(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and (value is None or value == ""):
        raise RuntimeError(f"Missing required env var: {name}")
    if value is None:
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise RuntimeError(f"Invalid int for env var {name}") from exc


def _get_int_list(name, default=""):
    raw = os.getenv(name, default)
    if not raw:
        return []
    values = []
    for part in raw.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            values.append(int(part))
        except ValueError as exc:
            raise RuntimeError(f"Invalid int in env var {name}: {part}") from exc
    return values


BOT_TOKEN = _get_env("BOT_TOKEN", required=True)  # bot token
WEBHOOK_URL = _get_env("WEBHOOK_URL", default=os.getenv("RENDER_EXTERNAL_URL"), required=True)
WEBHOOK_PATH = _get_env("WEBHOOK_PATH", default="/webhook")
WEBHOOK_SECRET = _get_env("WEBHOOK_SECRET", default="")
PORT = _get_int("PORT", default="10000")

# REDIS
REDIS_URL = _get_env("REDIS_URL", required=True)  # redis host uri
REDIS_TOKEN = _get_env("REDIS_TOKEN", required=True)

PRIVATE_CHAT_ID = _get_int("PRIVATE_CHAT_ID", required=True)  # CHAT WHERE YOU WANT TO STORE VIDEOS

# COOKIE FOR AUTHENTICATION (get from chrome dev tools) ex: "PANWEB=1; csrfToken=;
COOKIE = _get_env("COOKIE", default="")
ADMINS = _get_int_list("ADMINS")

BOT_USERNAME = _get_env("BOT_USERNAME", required=True)

# Force user to join this channel. (make sure you have promoted the bot on this chat.)
FORCE_LINK = _get_env("FORCE_LINK", default="")

PUBLIC_EARN_API = _get_env("PUBLIC_EARN_API", default="")  # https://publicearn.com/api

# RapidAPI
RAPIDAPI_KEY = _get_env("RAPIDAPI_KEY", required=True)

# Cooldowns
ANTISPAM_SECONDS = _get_int("ANTISPAM_SECONDS", default="60")
TOKEN_REGEN_SECONDS = _get_int("TOKEN_REGEN_SECONDS", default="3600")
