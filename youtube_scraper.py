"""
YouTube Scraper using Playwright
Handles all web scraping functionality without API
"""
import asyncio
import random
import re
from typing import List, Optional, Dict
from playwright.async_api import async_playwright, Page, Browser
from datetime import datetime
import logging

from models import SearchResult, VideoData

logger = logging.getLogger(__name__)


class YouTubeScraper:
    """Scrapes YouTube without using the official API"""
    
    def __init__(self, headless: bool = True, user_agent: Optional[str] = None):
        self.headless = headless
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        await self.start()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()
        
    async def start(self):
        """Initialize browser"""
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        # Create context with stealth settings
        self.context = await self.browser.new_context(
            user_agent=self.user_agent,
            viewport={'width': 1920, 'height': 1080},
            locale='en-US'
        )
        
        self.page = await self.context.new_page()
        
        # Add stealth scripts
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        """)
        
        logger.info("Browser initialized successfully")
        
    async def close(self):
        """Close browser"""
        if self.page:
            await self.page.close()
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser closed")
        
    async def random_delay(self, min_seconds: float = 1, max_seconds: float = 3):
        """Random delay to mimic human behavior"""
        delay = random.uniform(min_seconds, max_seconds)
        await asyncio.sleep(delay)
        
    async def search_youtube(self, query: str, max_results: int = 30) -> List[SearchResult]:
        """
        Search YouTube and extract channel information from results
        
        Args:
            query: Search query
            max_results: Maximum number of results to collect
            
        Returns:
            List of SearchResult objects
        """
        results = []
        
        try:
            # Navigate to YouTube search
            search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
            logger.info(f"Searching YouTube for: {query}")
            
            await self.page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
            await self.random_delay(2, 4)
            
            # Scroll to load more results
            for _ in range(3):
                await self.page.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                await self.random_delay(1, 2)
            
            # Wait for videos to load
            await self.page.wait_for_selector('ytd-video-renderer', timeout=10000)
            
            # Extract video elements
            video_elements = await self.page.query_selector_all('ytd-video-renderer')
            
            for element in video_elements[:max_results]:
                try:
                    # Extract video title and URL
                    title_elem = await element.query_selector('#video-title')
                    if not title_elem:
                        continue
                        
                    video_title = await title_elem.get_attribute('title')
                    video_url = await title_elem.get_attribute('href')
                    
                    if not video_title or not video_url:
                        continue
                    
                    # Make URL absolute
                    if video_url.startswith('/'):
                        video_url = f"https://www.youtube.com{video_url}"
                    
                    # Extract channel information
                    channel_elem = await element.query_selector('ytd-channel-name a')
                    if not channel_elem:
                        continue
                        
                    channel_name = await channel_elem.inner_text()
                    channel_url = await channel_elem.get_attribute('href')
                    
                    if not channel_url:
                        continue
                    
                    # Make channel URL absolute
                    if channel_url.startswith('/'):
                        channel_url = f"https://www.youtube.com{channel_url}"
                    
                    # Extract channel ID from URL
                    channel_id = self._extract_channel_id(channel_url)
                    
                    # Extract views and upload time
                    views_elem = await element.query_selector('#metadata-line span:first-child')
                    views = await views_elem.inner_text() if views_elem else "0"
                    
                    time_elem = await element.query_selector('#metadata-line span:last-child')
                    upload_time = await time_elem.inner_text() if time_elem else ""
                    
                    results.append(SearchResult(
                        video_title=video_title.strip(),
                        video_url=video_url,
                        channel_name=channel_name.strip(),
                        channel_url=channel_url,
                        channel_id=channel_id,
                        views=views.strip(),
                        upload_time=upload_time.strip()
                    ))
                    
                except Exception as e:
                    logger.warning(f"Error extracting video data: {e}")
                    continue
            
            logger.info(f"Found {len(results)} results for query: {query}")
            
        except Exception as e:
            logger.error(f"Error searching YouTube: {e}")
        
        return results
    
    def _extract_channel_id(self, channel_url: str) -> str:
        """Extract channel ID from channel URL"""
        # Pattern: /@channelname or /channel/UCxxxxx
        if '/@' in channel_url:
            return channel_url.split('/@')[-1].split('?')[0]
        elif '/channel/' in channel_url:
            return channel_url.split('/channel/')[-1].split('?')[0]
        return channel_url.split('/')[-1].split('?')[0]
    
    async def scrape_channel_info(self, channel_url: str) -> Dict:
        """
        Scrape channel page for subscriber count, video count, and other metrics
        
        Args:
            channel_url: Full URL to channel
            
        Returns:
            Dictionary with channel information
        """
        info = {
            'subscriber_count': 0,
            'total_videos': 0,
            'created_at': None,
            'country': None,
            'description': ''
        }
        
        try:
            logger.info(f"Scraping channel: {channel_url}")
            await self.page.goto(channel_url, wait_until='domcontentloaded', timeout=30000)
            await self.random_delay(2, 3)
            
            # Wait for channel header
            await self.page.wait_for_selector('ytd-channel-name', timeout=10000)
            
            # Extract subscriber count
            try:
                sub_elem = await self.page.query_selector('#subscriber-count')
                if sub_elem:
                    sub_text = await sub_elem.inner_text()
                    info['subscriber_count'] = self._parse_count(sub_text)
            except Exception as e:
                logger.warning(f"Could not extract subscriber count: {e}")
            
            # Navigate to About tab to get more info
            try:
                about_tab = await self.page.query_selector('tp-yt-paper-tab:has-text("About")')
                if about_tab:
                    await about_tab.click()
                    await self.random_delay(1, 2)
                    
                    # Extract join date
                    join_elem = await self.page.query_selector('yt-formatted-string:has-text("Joined")')
                    if join_elem:
                        join_text = await join_elem.inner_text()
                        info['created_at'] = join_text.replace('Joined ', '').strip()
                    
                    # Extract country
                    country_elem = await self.page.query_selector('yt-formatted-string#country')
                    if country_elem:
                        info['country'] = await country_elem.inner_text()
                    
                    # Extract total views (we'll use this to approximate videos)
                    stats = await self.page.query_selector_all('yt-formatted-string.style-scope')
                    for stat in stats:
                        text = await stat.inner_text()
                        if 'videos' in text.lower():
                            info['total_videos'] = self._parse_count(text)
                        
            except Exception as e:
                logger.warning(f"Could not extract About tab info: {e}")
            
        except Exception as e:
            logger.error(f"Error scraping channel info: {e}")
        
        return info
    
    async def scrape_channel_videos(self, channel_url: str, max_videos: int = 20) -> List[VideoData]:
        """
        Scrape recent videos from channel
        
        Args:
            channel_url: Full URL to channel
            max_videos: Maximum number of recent videos to scrape
            
        Returns:
            List of VideoData objects
        """
        videos = []
        
        try:
            # Navigate to Videos tab
            videos_url = f"{channel_url.rstrip('/')}/videos"
            logger.info(f"Scraping videos from: {videos_url}")
            
            await self.page.goto(videos_url, wait_until='domcontentloaded', timeout=30000)
            await self.random_delay(2, 3)
            
            # Scroll to load videos
            for _ in range(2):
                await self.page.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                await self.random_delay(1, 2)
            
            # Wait for video grid
            await self.page.wait_for_selector('ytd-grid-video-renderer', timeout=10000)
            
            # Extract video elements
            video_elements = await self.page.query_selector_all('ytd-grid-video-renderer')
            
            for element in video_elements[:max_videos]:
                try:
                    # Title
                    title_elem = await element.query_selector('#video-title')
                    if not title_elem:
                        continue
                    
                    title = await title_elem.get_attribute('title')
                    url = await title_elem.get_attribute('href')
                    
                    if url and url.startswith('/'):
                        url = f"https://www.youtube.com{url}"
                    
                    # Views
                    views_elem = await element.query_selector('#metadata-line span:first-child')
                    views_text = await views_elem.inner_text() if views_elem else "0"
                    views = self._parse_count(views_text)
                    
                    # Upload date
                    time_elem = await element.query_selector('#metadata-line span:last-child')
                    upload_date = await time_elem.inner_text() if time_elem else ""
                    
                    videos.append(VideoData(
                        title=title.strip(),
                        url=url,
                        views=views,
                        upload_date=upload_date.strip()
                    ))
                    
                except Exception as e:
                    logger.warning(f"Error extracting video: {e}")
                    continue
            
            logger.info(f"Scraped {len(videos)} videos")
            
        except Exception as e:
            logger.error(f"Error scraping channel videos: {e}")
        
        return videos
    
    def _parse_count(self, text: str) -> int:
        """
        Parse count strings like '1.2K', '5M', '123' to integers
        
        Args:
            text: Text containing count (e.g., "1.2K subscribers")
            
        Returns:
            Integer count
        """
        if not text:
            return 0
        
        # Extract number part
        match = re.search(r'([\d.]+)\s*([KMB]?)', text.upper())
        if not match:
            return 0
        
        number = float(match.group(1))
        suffix = match.group(2)
        
        multipliers = {'K': 1000, 'M': 1000000, 'B': 1000000000}
        multiplier = multipliers.get(suffix, 1)
        
        return int(number * multiplier)
