import re
from urllib.parse import parse_qs, urlparse, quote, unquote, urlunparse
import requests

from config import COOKIE, RAPIDAPI_KEY
from tools import extract_code_from_url, get_formatted_size


def _parse_filename_from_content_disposition(value: str):
    if not value:
        return None
    match = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^\";]+)"?', value, re.IGNORECASE)
    if not match:
        return None
    return unquote(match.group(1)).strip()


def extract_surl_from_url(url):
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    surl = params.get("surl", [])
    return surl[0] if surl else False


_TERABOX_DOMAIN_MAP = {
    "1024terabox.com": "1024tera.com",
    "www.1024terabox.com": "1024tera.com",
    "1024tera.co": "1024tera.com",
    "www.1024tera.co": "1024tera.com",
    "teraboxshare.com": "terabox.com",
    "www.teraboxshare.com": "terabox.com",
    "teraboxlink.com": "terabox.com",
    "www.teraboxlink.com": "terabox.com",
    "teraboxurl.com": "terabox.com",
    "www.teraboxurl.com": "terabox.com",
    "teraboxsharefile.com": "terabox.com",
    "www.teraboxsharefile.com": "terabox.com",
    "terasharelink.com": "terabox.com",
    "www.terasharelink.com": "terabox.com",
    "terasharefile.com": "terabox.com",
    "www.terasharefile.com": "terabox.com",
    "terashareus.com": "terabox.com",
    "www.terashareus.com": "terabox.com",
    "teraboxapp.com": "terabox.com",
    "www.teraboxapp.com": "terabox.com",
    "terabox.fun": "terabox.com",
    "www.terabox.fun": "terabox.com",
    "4funbox.co": "4funbox.com",
    "www.4funbox.co": "4funbox.com",
}


def _normalize_terabox_url(url: str) -> str:
    try:
        parsed = urlparse(url)
    except Exception:
        return url

    host = parsed.netloc.lower()
    host = _TERABOX_DOMAIN_MAP.get(host, host)

    if host == parsed.netloc:
        return url

    return urlunparse(
        (
            parsed.scheme,
            host,
            parsed.path,
            parsed.params,
            parsed.query,
            parsed.fragment,
        )
    )


def get_data(url):
    url = _normalize_terabox_url(url)
    # Extract file code from URL for validation
    file_code = extract_code_from_url(url)
    if not file_code:
        print("Could not extract file code from URL")
        return False

    # API call using RapidAPI with better error handling
    headers = {
        "x-rapidapi-host": "terabox-downloader-online-viewer-player-api.p.rapidapi.com",
        "x-rapidapi-key": RAPIDAPI_KEY,
    }

    try:
        # Add cache-busting parameter to avoid cached responses
        import time
        cache_bust = str(int(time.time()))
        api = requests.get(
            f"https://terabox-downloader-online-viewer-player-api.p.rapidapi.com/rapidapi?url={quote(url)}&t={cache_bust}",
            headers=headers,
            timeout=15  # Increased timeout
        )
    except requests.exceptions.RequestException as e:
        print(f"API Request failed: {e}")
        return False

    if api.status_code != 200:
        print(f"API returned status code: {api.status_code}")
        return False

    try:
        js = api.json()
    except:
        print("Failed to parse API response as JSON")
        return False

    if not js or js.get("status") != "success":
        print(f"API returned unsuccessful status: {js.get('status')}")
        print(f"Full API response: {js}")
        return False

    if "data" not in js or "structure" not in js["data"]:
        print("API response missing data or structure")
        print(f"Full API response: {js}")
        return False

    structure = js["data"]["structure"]
    download_link = structure.get("direct_link") or structure.get("download_url")
    if not download_link:
        print("No download link found in API response")
        return False

    file_name = structure.get("file_name", "Unknown")
    thumbnail = structure.get("thumb", "")
    size_bytes = structure.get("sizebytes", 0)

    # Note: File code validation removed as some valid Terabox links don't include the code in download URLs
    # Other validations (size, name, etc.) provide sufficient protection against wrong downloads

    # Get accurate file size from download link with stricter validation
    actual_size = size_bytes
    cookie_headers = {"Cookie": COOKIE} if COOKIE else {}
    try:
        head_response = requests.head(
            download_link,
            timeout=10,
            allow_redirects=True,
            headers=cookie_headers if COOKIE else None,
        )
        if head_response.status_code >= 400:
            head_response = None
    except Exception:
        head_response = None

    sample = b""
    headers = {}
    if head_response is None:
        try:
            with requests.get(
                download_link,
                stream=True,
                timeout=10,
                allow_redirects=True,
                headers=cookie_headers if COOKIE else None,
            ) as resp:
                if resp.status_code >= 400:
                    print(f"Download link returned status: {resp.status_code}")
                    return False
                headers = resp.headers or {}
                for chunk in resp.iter_content(512):
                    sample = chunk or b""
                    break
        except Exception as e:
            print(f"Failed to probe download link: {e}")
            return False
    else:
        headers = head_response.headers or {}

    content_type = headers.get("content-type", "").lower()
    if content_type.startswith("text/") or "html" in content_type or "json" in content_type:
        print(f"Unexpected content-type for download: {content_type}")
        return False
    if sample:
        lower_sample = sample.strip().lower()
        if lower_sample.startswith(b"<!doctype") or lower_sample.startswith(b"<html"):
            print("Download link returned HTML content")
            return False

    content_disposition = headers.get("content-disposition", "")
    header_name = _parse_filename_from_content_disposition(content_disposition)
    if header_name:
        if file_name.lower() not in header_name.lower() and header_name.lower() not in file_name.lower():
            print(f"Filename mismatch: API={file_name}, Header={header_name}")
            return False

    if "content-length" in headers:
        try:
            actual_size = int(headers["content-length"])
        except ValueError:
            actual_size = size_bytes

        if size_bytes > 0 and actual_size > 0:
            size_diff = abs(actual_size - size_bytes) / max(size_bytes, actual_size)
            if size_diff > 0.1:
                print(f"File size mismatch: API={size_bytes}, Actual={actual_size}")
                return False
        size_bytes = actual_size

    stream_url = structure.get("stream_url")

    # Stricter validation
    if not file_name or file_name == "Unknown" or len(file_name.strip()) < 3:
        print("Invalid or too short file name from API")
        return False

    if size_bytes <= 0 or size_bytes > 10 * 1024 * 1024 * 1024:  # Max 10GB
        print(f"Invalid file size: {size_bytes} bytes")
        return False

    # Additional validation: check if file extension makes sense for the size
    file_ext = file_name.split('.')[-1].lower() if '.' in file_name else ''
    if file_ext in ['mp4', 'mkv', 'avi', 'mov'] and size_bytes < 1024 * 1024:  # Less than 1MB for video
        print(f"Suspiciously small video file: {file_name} ({size_bytes} bytes)")
        return False

    return {
        "file_name": file_name,
        "link": download_link,
        "direct_link": download_link,
        "thumb": thumbnail,
        "size": get_formatted_size(size_bytes) if size_bytes else None,
        "sizebytes": size_bytes,
        "stream_url": stream_url,
    }
