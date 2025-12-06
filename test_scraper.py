import requests
import json

def test_terabox_scraper(url):
    print(f"Testing URL: {url}")
    
    # Method 1: teraboxdownloader.com (or similar)
    # Note: These APIs change often. This is a guess based on common structures.
    try:
        api_url = "https://teradownloader.com/api/application/get-link"
        payload = {"url": url}
        headers = {"User-Agent": "Mozilla/5.0"}
        print(f"Trying {api_url}...")
        resp = requests.post(api_url, json=payload, headers=headers, timeout=10)
        print(f"Status: {resp.status_code}")
        print(f"Response: {resp.text[:200]}")
        if resp.status_code == 200:
            data = resp.json()
            if data.get("direct_link"):
                print("SUCCESS! Found direct link.")
                return data["direct_link"]
    except Exception as e:
        print(f"Method 1 failed: {e}")

    # Method 2: roldex API (Common in TG bots)
    try:
        print("\nTrying roldex/neeraj type API...")
        # Note: These are example public APIs found in search
        api_urls = [
            "https://tera.ronok.workers.dev/?link=",
            "https://terabox-dl.qtcloud.workers.dev/?url=",
            "https://api.dlys.biz.id/terabox?url="
        ]
        
        for base_url in api_urls:
            target = base_url + url
            print(f"Trying {base_url}...")
            try:
                resp = requests.get(target, timeout=10)
                print(f"Status: {resp.status_code}")
                # print(f"Response: {resp.text[:100]}")
                if resp.status_code == 200:
                    data = resp.json()
                    # Check for direct link keys
                    if "download_link" in data or "link" in data or "url" in data:
                        print(f"SUCCESS with {base_url}!")
                        print(data)
                        return
            except Exception as e:
                print(f"Failed: {e}")
                
    except Exception as e:
        print(f"Method 2 failed: {e}")

if __name__ == "__main__":
    link = "https://1024terabox.com/s/1Jz0M6f-cYokJxfiEF8sG-A"
    test_terabox_scraper(link)
