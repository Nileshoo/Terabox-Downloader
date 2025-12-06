import aiohttp
import asyncio
import logging
import re
from config import config

logger = logging.getLogger(__name__)

class TeraBoxDownloader:
    def __init__(self):
        self.rapidapi_key = config.RAPIDAPI_KEY
        self.rapidapi_host = config.RAPIDAPI_HOST
        
        if not self.rapidapi_key:
            logger.error("RAPIDAPI_KEY not set in .env file!")
        else:
            logger.info(f"TeraBoxDownloader initialized with RapidAPI host: {self.rapidapi_host}")
    
    async def get_file_info(self, url: str):
        """
        Get file information and download link from TeraBox URL using RapidAPI
        """
        try:
            logger.info(f"Fetching file info via RapidAPI for: {url}")
            
            if not self.rapidapi_key:
                return {"error": "RapidAPI key not configured. Please add RAPIDAPI_KEY to .env file."}
            
            # RapidAPI headers
            headers = {
                "X-RapidAPI-Key": self.rapidapi_key,
                "X-RapidAPI-Host": self.rapidapi_host
            }
            
            # API endpoint
            api_url = f"https://{self.rapidapi_host}/url"
            
            params = {"url": url}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url, headers=headers, params=params, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"RapidAPI error {response.status}: {error_text}")
                        return {"error": f"API returned status {response.status}: {error_text[:200]}"}
                    
                    data = await response.json()
                    logger.info(f"RapidAPI response: {data}")
                    
                    # Handle if API returns a list (take first item)
                    if isinstance(data, list):
                        if len(data) == 0:
                            return {"error": "API returned empty list"}
                        data = data[0]  # Take the first item
                    
                    # Check if API returned an error
                    if isinstance(data, dict) and 'error' in data:
                        return {"error": data['error']}
                    
                    # Extract share key for callback data
                    share_key = self._extract_share_key(url)
                    
                    # Format response based on API structure
                    # The API might return different field names, so we try multiple possibilities
                    # Priority: link > download_url > direct_link (direct_link has sign issues)
                    return {
                        "title": (data.get('filename') or data.get('file_name') or 
                                 data.get('title') or data.get('name') or 'Unknown File'),
                        "size": self._format_size(data.get('filesize') or data.get('size') or 
                                                  data.get('file_size') or data.get('sizebytes') or 0),
                        "size_bytes": data.get('filesize') or data.get('size') or data.get('file_size') or data.get('sizebytes') or 0,
                        "dlink": (data.get('link') or data.get('download_url') or data.get('download_link') or 
                                 data.get('direct_link') or data.get('dlink') or data.get('url')),
                        "thumb": data.get('thumbnail') or data.get('thumb') or data.get('image'),
                        "fs_id": data.get('file_id') or data.get('fs_id') or share_key,
                        "share_key": share_key
                    }
                    
        except aiohttp.ClientError as e:
            logger.error(f"Network error calling RapidAPI: {e}")
            return {"error": f"Network error: {str(e)}"}
        except asyncio.TimeoutError:
            logger.error("RapidAPI request timed out")
            return {"error": "Request timed out. Please try again."}
        except Exception as e:
            logger.error(f"Error using RapidAPI: {e}", exc_info=True)
            return {"error": f"Failed to fetch file info: {str(e)}"}
    
    def _extract_share_key(self, url: str) -> str:
        """Extract share key from TeraBox URL"""
        # https://terabox.com/s/1VIy...
        # https://1024terabox.com/s/1O1K0nHHMbunvoCJoklXyjQ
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
        """Format file size in human-readable format"""
        if not size or size == 0:
            return "Unknown"
        
        try:
            size = int(size)
        except (ValueError, TypeError):
            return "Unknown"
            
        power = 2**10
        n = 0
        power_labels = {0: 'B', 1: 'KB', 2: 'MB', 3: 'GB', 4: 'TB'}
        while size > power and n < 4:
            size /= power
            n += 1
        return f"{size:.2f} {power_labels[n]}"

# Create singleton instance
downloader = TeraBoxDownloader()
