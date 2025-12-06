"""
Test script for RapidAPI TeraBox integration
Run this to verify the API is working before testing the full bot
"""
import asyncio
import sys
sys.path.insert(0, '.')

from bot.downloader import downloader

async def test_rapidapi():
    print("=" * 60)
    print("Testing RapidAPI TeraBox Integration")
    print("=" * 60)
    
    # Test URL
    test_url = "https://1024terabox.com/s/1Jz0M6f-cYokJxfiEF8sG-A"
    print(f"\n📎 Test URL: {test_url}")
    print("\n🔄 Fetching file info via RapidAPI...")
    
    try:
        result = await downloader.get_file_info(test_url)
        
        print("\n" + "=" * 60)
        print("RESULT:")
        print("=" * 60)
        
        if "error" in result:
            print(f"\n❌ ERROR: {result['error']}")
            print("\nPossible issues:")
            print("1. Check if RAPIDAPI_KEY is correct in .env")
            print("2. Verify you're subscribed to the API on RapidAPI")
            print("3. Check if you've exceeded free tier limits")
            return False
        else:
            print(f"\n✅ SUCCESS! File info retrieved:")
            print(f"   📄 Title: {result.get('title')}")
            print(f"   📦 Size: {result.get('size')}")
            print(f"   🔗 Download Link: {result.get('dlink')[:80]}..." if result.get('dlink') else "   🔗 Download Link: None")
            print(f"   🖼️  Thumbnail: {result.get('thumb')[:80]}..." if result.get('thumb') else "   🖼️  Thumbnail: None")
            
            if result.get('dlink'):
                print("\n🎉 RapidAPI integration is working perfectly!")
                print("✅ You can now start the bot and test with real links!")
                return True
            else:
                print("\n⚠️  Warning: No download link in response")
                print("   The API responded but didn't provide a download link.")
                print("   This might be a temporary issue or API limitation.")
                return False
                
    except Exception as e:
        print(f"\n❌ EXCEPTION: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🚀 Starting RapidAPI Test...\n")
    success = asyncio.run(test_rapidapi())
    
    if success:
        print("\n" + "=" * 60)
        print("NEXT STEPS:")
        print("=" * 60)
        print("1. Start the bot: python run.py")
        print("2. Send a TeraBox link to your bot on Telegram")
        print("3. Click the download button and verify the link works!")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("TROUBLESHOOTING:")
        print("=" * 60)
        print("1. Verify your .env file has the correct RAPIDAPI_KEY")
        print("2. Check you're subscribed to the API on RapidAPI.com")
        print("3. Try a different TeraBox link")
        print("4. Check RapidAPI dashboard for error messages")
        print("=" * 60)
