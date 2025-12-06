import requests

def debug_site():
    url = "https://teraboxdownloader.com/"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        resp = requests.get(url, headers=headers)
        print(f"Status: {resp.status_code}")
        print("Content sample:", resp.text[:500])
        
        # Look for form action
        if "<form" in resp.text:
            print("Found form!")
            # specific simple parsing
            import re
            forms = re.findall(r"<form.*?>", resp.text)
            print("Forms:", forms)
    except Exception as e:
        print(e)
        
if __name__ == "__main__":
    debug_site()
