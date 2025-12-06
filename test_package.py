import TeraboxDL
from dotenv import load_dotenv
import os

def test_package(url):
    print(f"Testing TeraboxDL with URL: {url}")
    
    from TeraboxDL.teraboxdl import TeraboxDL as TB_Downloader
    
    load_dotenv("e:\\terabox downloader\\.env")
    ndus = os.getenv("TERABOX_COOKIE_NDUS")
    # This package expects a dictionary or string? usually a cookies dict is fine but error suggests otherwise.
    # Error: Header part ... must be str
    # It might be trying to set "Cookie": cookies_dict which fails.
    # Let's try passing a string
    cookies = f"ndus={ndus}; lang=en"

    try:
        print("Instantiating TeraboxDL...")
        # Inspect constructor if possible or just try
        # tb = TB_Downloader(cookies) or just passed to function
        
        # Based on PyPI usage:
        # tb = TeraboxDL(cookies_dict)
        tb = TB_Downloader(cookies)
        
        print("Fetching info...")
        # Usually it's `get_info` or `download`
        
        # Let's try to inspect methods of instance
        print("Instance methods:", [m for m in dir(tb) if not m.startswith('_')])

        # Call get_file_info
        res = tb.get_file_info(url)
        # Assuming it returns a list of files or dict
        print("Result:", res)
            
    except Exception as e:
        print(f"Usage failed: {e}")

if __name__ == "__main__":
    link = "https://1024terabox.com/s/1Jz0M6f-cYokJxfiEF8sG-A"
    test_package(link)


if __name__ == "__main__":
    link = "https://1024terabox.com/s/1Jz0M6f-cYokJxfiEF8sG-A"
    test_package(link)
