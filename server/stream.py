from fastapi import APIRouter, Request, HTTPException, Response
from fastapi.responses import StreamingResponse
import aiohttp
import logging
from bot.downloader import downloader

router = APIRouter()
logger = logging.getLogger(__name__)

async def proxy_generator(url: str, range_header: str, cookies: dict):
    headers = {"User-Agent": "Mozilla/5.0"}
    if range_header:
        headers["Range"] = range_header
    
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(cookies=cookies, connector=connector) as session:
        async with session.get(url, headers=headers) as resp:
             async for chunk in resp.content.iter_chunked(64 * 1024):
                 yield chunk

@router.get("/stream/{fs_id}")
async def stream_video(fs_id: str, share_key: str, request: Request):
    """
    Stream video by proxying TeraBox content.
    """
    # 1. Resolve dlink
    terabox_url = f"https://terabox.com/s/{share_key}"
    
    info = await downloader.get_file_info(terabox_url)
    if "error" in info:
        raise HTTPException(status_code=404, detail=info["error"])
    
    dlink = info.get("dlink")
    if not dlink:
        raise HTTPException(status_code=404, detail="Direct link not found")
        
    # 2. Proxy request
    range_header = request.headers.get("Range")
    cookies = downloader.cookies

    # 3. Fetch HEAD to get headers
    # We need to know if range is accepted and total size
    # We can't do this easily without making a request.
    # To save latency, we might just start streaming?
    # But for correct seek, we need Content-Range in response.
    
    # Let's make a HEAD request first
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(cookies=cookies, connector=connector) as session:
        head_headers = {"User-Agent": "Mozilla/5.0"}
        if range_header:
            head_headers["Range"] = range_header
            
        async with session.head(dlink, headers=head_headers) as resp:
            # Copy relevant headers
            response_headers = {}
            for k in ["Content-Type", "Content-Length", "Content-Range", "Accept-Ranges"]:
                if k in resp.headers:
                    response_headers[k] = resp.headers[k]
            
            status_code = resp.status
            # If HEAD returns 200 but we asked for Range, it means server ignored Range.
            # If it returns 206, it honored it.

    return StreamingResponse(
        proxy_generator(dlink, range_header, cookies),
        status_code=status_code,
        headers=response_headers,
        media_type=response_headers.get("Content-Type", "video/mp4")
    )
