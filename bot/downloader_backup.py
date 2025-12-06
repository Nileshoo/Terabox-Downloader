import re
import aiohttp
import logging
from config import config

logger = logging.getLogger(__name__)

class TeraBoxDownloader:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://www.terabox.app/sharing/link", 
        }
        self.cookies = {
            "ndus": config.TERABOX_COOKIE_NDUS,
            "lang": config.TERABOX_COOKIE_LANG or "en",
        }
        # Manually add cookie header to ensure it's sent to 1024tera.com even if cookie is for terabox.com
        self.headers["Cookie"] = f"ndus={self.cookies['ndus']}; lang={self.cookies['lang']}"
        
        # DEBUG: Print loaded cookie (partial) to verify
        if self.cookies['ndus']:
            logger.info(f"Loaded NDUS Cookie: {self.cookies['ndus'][:5]}******")
        else:
            logger.error("NDUS Cookie is MISSING or EMPTY!")

    async def get_file_info(self, url: str) -> dict:
        """
        Extract file info from TeraBox URL.
        Returns dict with: title, size, dlink, thumb, size_bytes
        """
        try:
            # 1. Extract surl or shareid
            # Patterns: /s/12345 or ?surl=12345
            share_key = self._extract_share_key(url)
            if not share_key:
                return {"error": "Invalid TeraBox link format."}

            # Disable SSL verification to handle potential handshake errors
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(headers=self.headers, connector=connector) as session:
                # 2. Get file list (Metadata Step)
                # Using share/list on terabox.app which we know works (errno 0)
                api_url = f"https://www.terabox.app/share/list?app_id=250528&shorturl={share_key}&root=1"
                
                async with session.get(api_url) as response:
                    if response.status != 200:
                        return {"error": f"Failed to fetch metadata. Status: {response.status}"}
                    
                    data = await response.json()
                    logger.info(f"TeraBox Response: {data}") # DEBUG LOG
                    
                    if data.get("errno") != 0:
                        msg = data.get("errmsg", "Unknown error")
                        return {"error": f"TeraBox Error: {msg}"}
                    
                    list_data = data.get("list", [])
                    if not list_data:
                         return {"error": "No files found or link is empty/expired."}

                    # Assume single file for first version, or pick first video
                    target_file = None
                    for f in list_data:
                        target_file = f
                        break 
                    
                    if not target_file:
                        return {"error": "No file found."}
                    
                    fs_id = target_file.get("fs_id")
                    filename = target_file.get("server_filename")
                    size = target_file.get("size")
                    thumbs = target_file.get("thumbs", {})
                    thumb_url = thumbs.get("url3") or thumbs.get("url2") or thumbs.get("url1")
                    dlink = target_file.get("dlink") 
                    
                    if not dlink and fs_id:
                        logger.info("dlink missing from list, trying 'download' endpoint...")
                        # Extract shareid and uk from response wrapper (outside list)
                        shareid = data.get("share_id") 
                        uk = data.get("uk")
                        timestamp = data.get("timestamp") or data.get("server_time")
                        sign = data.get("sign") 
                        
                        # Fallback: Extract sign from thumbnail URL if missing
                        if not sign and thumbs:
                            # Try to find sign in any thumb url
                            for t_url in thumbs.values():
                                if "sign=" in t_url:
                                    import urllib.parse
                                    parsed = urllib.parse.urlparse(t_url)
                                    qs = urllib.parse.parse_qs(parsed.query)
                                    if "sign" in qs:
                                        sign = qs["sign"][0]
                                        logger.info(f"Extracted sign from thumb: {sign[:10]}...")
                                        break
                        
                        # Use the working download endpoint
                        dl_api_url = "https://www.terabox.app/share/download"
                        
                        # 4. Extract jsToken (Required for some files to bypass 400310)
                        logger.info(f"Attempting to extract jsToken from URL: {url}")
                        js_token = await self._get_js_token(url)
                        logger.info(f"jsToken extraction result: {js_token[:20] if js_token else 'None'}...")
                        
                        params = {
                            "app_id": "250528",
                            "shareid": shareid,
                            "uk": uk,
                            "sign": sign,
                            "timestamp": timestamp,
                            "fs_id": fs_id,
                            "jsToken": js_token
                        }
                        # Filter None values to prevent aiohttp error
                        params = {k: v for k, v in params.items() if v is not None}
                        
                        async with session.get(dl_api_url, params=params) as dl_resp:
                             dl_data = await dl_resp.json()
                             logger.info(f"DL Endpoint Response: {dl_data}")
                             if dl_data.get("errno") == 0:
                                dlink = dl_data.get("dlink")
                    
                    # Size formatting
                    size_str = self._format_size(int(size))

                    return {
                        "title": filename,
                        "size": size_str,
                        "size_bytes": int(size),
                        "dlink": dlink, 
                        "thumb": thumb_url,
                        "fs_id": fs_id,
                        "share_key": share_key
                    }

        except Exception as e:
            logger.error(f"Error extracting Terabox link: {e}")
            return {"error": str(e)}

    async def _get_js_token(self, url: str) -> str:
        try:
            # Force using the working domain 'www.terabox.app'
            # Replace any TeraBox domain variation with www.terabox.app
            import re
            url = re.sub(r'https?://(?:www\.)?(?:1024)?tera?box(?:app)?\.com', 'https://www.terabox.app', url)
            logger.info(f"jsToken fetch URL after replacement: {url}")
                
            connector = aiohttp.TCPConnector(ssl=False)
            async with aiohttp.ClientSession(headers=self.headers, connector=connector) as session:
                async with session.get(url) as response:
                    logger.info(f"jsToken fetch response status: {response.status}")
                    if response.status == 200:
                        html = await response.text()
                        logger.info(f"HTML length: {len(html)}, First 500 chars: {html[:500]}")
                        
                        # Extract jsToken using regex
                        # Format: window.jsToken = "..." or var jsToken = "..."
                        match = re.search(r'jsToken\s*=\s*"([^"]+)"', html)
                        if match:
                            token = match.group(1)
                            logger.info(f"Extracted jsToken: {token[:10]}...")
                            return token
                        else:
                            logger.info("jsToken pattern 1 (jsToken = \"...\") not found")
                        
                        # Fallback pattern
                        match = re.search(r"fn%28%22([^%]+)%22%29", html)
                        if match:
                             # Sometimes token is inside fn("...")
                             token = match.group(1)
                             logger.info(f"Extracted jsToken (fn): {token[:10]}...")
                             return token
                        else:
                            logger.info("jsToken pattern 2 (fn%28...) not found")
                    else:
                        logger.error(f"Failed to fetch page for jsToken: HTTP {response.status}")

        except Exception as e:
            logger.error(f"Failed to extract jsToken: {e}")
        return None

    def _extract_share_key(self, url: str) -> str:
        # https://terabox.com/s/1VIy...
        # https://teraboxapp.com/s/1VIy...
        match = re.search(r"/s/([a-zA-Z0-9_-]+)", url)
        if match:
            surl = match.group(1)
            # TeraBox API often requires the '1' to be removed from the surl
            if surl.startswith("1"):
                surl = surl[1:]
            return surl

        # ?surl=...
        match = re.search(r"surl=([a-zA-Z0-9_-]+)", url)
        if match:
            surl = match.group(1)
            if surl.startswith("1"):
                surl = surl[1:]
            return surl
            
        return None

    def _format_size(self, size: int) -> str:
        power = 2**10
        n = 0
        power_labels = {0: '', 1: 'KB', 2: 'MB', 3: 'GB', 4: 'TB'}
        while size > power:
            size /= power
            n += 1
        return f"{size:.2f} {power_labels[n]}"

downloader = TeraBoxDownloader()
