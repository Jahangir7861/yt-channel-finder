"""
Quick Test Script - Run this to test the scraper directly and see detailed errors
"""
import asyncio
import logging
from youtube_scraper import YouTubeScraper

# Enable detailed logging
logging.basicConfig(level=logging.INFO)

async def test_scraper():
    """Test basic scraping functionality"""
    print("Starting scraper test...")
    
    try:
        async with YouTubeScraper(headless=False) as scraper:
            print("✓ Browser initialized")
            
            # Test search
            print("\nTesting YouTube search...")
            results = await scraper.search_youtube("logo design tutorial", max_results=5)
            print(f"✓ Found {len(results)} search results")
            
            if results:
                # Test channel scraping
                first_result = results[0]
                print(f"\nTesting channel scrape: {first_result.channel_name}")
                
                channel_info = await scraper.scrape_channel_info(first_result.channel_url)
                print(f"✓ Subscriber count: {channel_info['subscriber_count']}")
                
                videos = await scraper.scrape_channel_videos(first_result.channel_url, max_videos=5)
                print(f"✓ Got {len(videos)} videos")
                
                print("\n✅ All tests passed!")
            else:
                print("⚠️ No search results found")
                
    except Exception as e:
        print(f"\n❌ Error: {type(e).__name__}")
        print(f"Message: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("YouTube Scraper Test")
    print("=" * 50)
    asyncio.run(test_scraper())
