import os
import re
import traceback
import uuid
from contextlib import suppress
from io import BytesIO
from urllib.parse import parse_qs, urlparse

import requests
from PIL import Image
from aiogram import Bot

from config import BOT_USERNAME, PUBLIC_EARN_API
from redis_db import set_key


def check_url_patterns(url: str) -> bool:
    patterns = [
        r"mirrobox\.com",
        r"nephobox\.com",
        r"freeterabox\.com",
        r"tibibox\.com",
        r"momerybox\.com",
        r"4funbox\.com",
        r"4funbox\.co",
        r"1024tera\.com",
        r"1024tera\.co",
        r"1024terabox\.com",
        r"terabox\.com",
        r"terabox\.app",
        r"teraboxapp\.com",
        r"terabox\.fun",
        r"teraboxshare\.com",
        r"teraboxlink\.com",
        r"teraboxurl\.com",
        r"teraboxsharefile\.com",
        r"terasharelink\.com",
        r"terasharefile\.com",
        r"terashareus\.com",
    ]
    for pattern in patterns:
        if re.search(pattern, url):
            return True
    return False


def extract_code_from_url(url: str):
    pattern1 = r"/s/(\w+)"
    pattern2 = r"surl=(\w+)"

    match = re.search(pattern1, url)
    if match:
        return match.group(1)

    match = re.search(pattern2, url)
    if match:
        return match.group(1)

    return None


def get_urls_from_string(text: str):
    url_pattern = r"https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.-])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?"
    urls = re.findall(url_pattern, text)
    urls = [u.strip(".,!?()[]{}") for u in urls if check_url_patterns(u)]
    return urls[0] if urls else None


def extract_surl_from_url(url: str):
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    surl = params.get("surl", [])
    return surl[0] if surl else False


def get_formatted_size(size_bytes: int):
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024*1024):.2f} MB"
    if size_bytes >= 1024:
        return f"{size_bytes / 1024:.2f} KB"
    return f"{size_bytes} B"


def convert_seconds(seconds: int):
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60

    if h:
        return f"{h}h:{m}m:{s}s"
    if m:
        return f"{m}m:{s}s"
    return f"{s}s"


async def is_user_on_chat(bot: Bot, chat_id: int, user_id: int):
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        return member.status not in ("left", "kicked")
    except Exception:
        return False


async def download_file(url, filename, callback=None):
    try:
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()

        with suppress(requests.exceptions.ChunkedEncodingError):
            with open(filename, "wb") as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
                    if callback:
                        await callback(f.tell(), int(response.headers.get("content-length", 0)))
        return filename
    except Exception as e:
        traceback.print_exc()
        raise e


def save_image_from_bytesio(image_bytesio, filename):
    try:
        image_bytesio.seek(0)
        image = Image.open(image_bytesio)
        image.save(filename)
        return filename
    except Exception:
        return False


def download_image_to_bytesio(url, filename):
    try:
        response = requests.get(url)
        if response.status_code != 200:
            return None

        buf = BytesIO()
        buf.name = filename
        for chunk in response.iter_content(1024):
            buf.write(chunk)
        buf.seek(0)
        return buf
    except:
        return None


def remove_all_videos():
    exts = (".mp4", ".mkv", ".webm")
    for f in os.listdir("."):
        if f.lower().endswith(exts):
            os.remove(f)


async def generate_shortenedUrl(sender_id: int):
    try:
        uid = str(uuid.uuid4())
        req = requests.get(
            "https://publicearn.com/api",
            params={
                "api": PUBLIC_EARN_API,
                "url": f"https://t.me/{BOT_USERNAME}?start=token_{uid}",
                "alias": uid.split("-")[0],
            },
        )
        req.raise_for_status()
        js = req.json()

        if js.get("status") == "success":
            short = js.get("shortenedUrl")
            await set_key(f"token_{uid}", f"{sender_id}|{short}", ex=21600)
            return short
        return None
    except:
        return None
