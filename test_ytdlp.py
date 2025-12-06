import yt_dlp
import json

def test_ytdlp(url):
    print(f"Testing yt-dlp with URL: {url}")
    
    # Load cookies from .env manually or hardcode for test
    # Cookie format: "ndus=...; lang=en"
    # Using the value from previous context if possible, or just trying user's provided value logic
    
    # We will try to read from .env
    from dotenv import load_dotenv
    import os
    load_dotenv("e:\\terabox downloader\\.env")
    ndus = os.getenv("TERABOX_COOKIE_NDUS")
    
    ydl_opts = {
        'parse_metadata': True,
        'quiet': False,
        'no_warnings': False,
        'extract_flat': True,
        'http_headers': {
             'Cookie': f'ndus={ndus}; lang=en',
             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36'
        }
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            print(json.dumps(info, indent=2, default=str))
            
            if 'url' in info:
                print("\nSUCCESS! Found Direct URL:", info['url'])
            elif 'entries' in info:
                print("\nFound entries (playlist/folder):")
                for entry in info['entries']:
                    print("-", entry.get('title'), entry.get('url'))
            else:
                print("\nWarning: No URL found in info dict.")
                
    except Exception as e:
        print(f"\nFAILED: {e}")

if __name__ == "__main__":
    link = "https://1024terabox.com/s/1Jz0M6f-cYokJxfiEF8sG-A"
    test_ytdlp(link)
