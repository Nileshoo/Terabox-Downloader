import logging
import requests
import os

logger = logging.getLogger(__name__)

def get_terabox_data(url: str):
    """
    Fetches download and stream links from the Node.js Backend API.
    """
    # Normalize URL
    url = url.replace("1024terabox.com", "terabox.com")
    url = url.replace("teraboxapp.com", "terabox.com")
    url = url.replace("www.terabox.com", "terabox.com")
    
    print(f"DEBUG: Processing URL: {url}")

    # API URL (Default to local if not set)
    # In production (Render), this should be the URL of the Node.js service
    api_base = os.environ.get("API_URL", "http://localhost:3000")
    api_endpoint = f"{api_base}/terabox"

    try:
        print(f"DEBUG: Calling Backend API: {api_endpoint}")
        response = requests.get(api_endpoint, params={"url": url}, timeout=15)
        print(f"DEBUG: API Response: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return {
                    'stream_url': data.get('stream_url'),
                    'download_url': data.get('download_url'),
                    'filename': data.get('filename'),
                    'size': data.get('size'),
                    'thumbnail': data.get('thumbnail')
                }
            else:
                print(f"DEBUG: API Error: {data}")
        else:
            print(f"DEBUG: API Failed: {response.text}")
            
    except Exception as e:
        print(f"DEBUG: Exception calling API: {e}")

    return None
