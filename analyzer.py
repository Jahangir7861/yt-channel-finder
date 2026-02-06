"""
Content analyzer for detecting affiliate intent and calculating metrics
"""
import re
from typing import List
from datetime import datetime
from dateutil.relativedelta import relativedelta
import logging

from models import VideoData, ChannelData
from config import AFFILIATE_KEYWORDS, NEGATIVE_KEYWORDS

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """Analyzes channel content for affiliate marketing potential"""
    
    def __init__(self):
        self.affiliate_keywords = AFFILIATE_KEYWORDS
        self.negative_keywords = NEGATIVE_KEYWORDS
    
    def detect_affiliate_keywords(self, text: str) -> bool:
        """
        Check if text contains affiliate intent keywords
        
        Args:
            text: Title or description to check
            
        Returns:
            True if affiliate keywords found
        """
        if not text:
            return False
        
        text_lower = text.lower()
        
        # Check for negative keywords (Fiverr spam)
        for keyword in self.negative_keywords:
            if keyword.lower() in text_lower:
                return False
        
        # Check for affiliate keywords
        for keyword in self.affiliate_keywords:
            if keyword.lower() in text_lower:
                return True
        
        return False
    
    def calculate_affiliate_percentage(self, videos: List[VideoData]) -> float:
        """
        Calculate percentage of videos with affiliate intent
        
        Args:
            videos: List of VideoData objects
            
        Returns:
            Percentage (0-100)
        """
        if not videos:
            return 0.0
        
        affiliate_count = 0
        
        for video in videos:
            if self.detect_affiliate_keywords(video.title):
                video.has_affiliate_keywords = True
                affiliate_count += 1
        
        percentage = (affiliate_count / len(videos)) * 100
        logger.debug(f"Affiliate percentage: {percentage:.2f}% ({affiliate_count}/{len(videos)})")
        
        return percentage
    
    def detect_fiverr_mentions(self, videos: List[VideoData]) -> float:
        """
        Calculate percentage of videos mentioning Fiverr
        
        Args:
            videos: List of VideoData objects
            
        Returns:
            Percentage (0-100)
        """
        if not videos:
            return 0.0
        
        fiverr_count = 0
        
        for video in videos:
            if 'fiverr' in video.title.lower():
                fiverr_count += 1
        
        percentage = (fiverr_count / len(videos)) * 100
        logger.debug(f"Fiverr mention percentage: {percentage:.2f}% ({fiverr_count}/{len(videos)})")
        
        return percentage
    
    def calculate_engagement_rate(self, avg_views: float, subscribers: int) -> float:
        """
        Calculate engagement rate (views per subscriber)
        
        Args:
            avg_views: Average views per video
            subscribers: Total subscriber count
            
        Returns:
            Engagement rate as percentage
        """
        if subscribers == 0:
            return 0.0
        
        rate = (avg_views / subscribers) * 100
        return min(rate, 100.0)  # Cap at 100%
    
    def calculate_upload_frequency(self, total_videos: int, channel_age_months: int) -> float:
        """
        Calculate upload frequency (videos per month)
        
        Args:
            total_videos: Total number of videos
            channel_age_months: Age of channel in months
            
        Returns:
            Videos per month
        """
        if channel_age_months == 0:
            return 0.0
        
        return total_videos / channel_age_months
    
    def parse_channel_age(self, created_at: str) -> int:
        """
        Parse channel creation date and calculate age in months
        
        Args:
            created_at: Date string (e.g., "Jan 1, 2020")
            
        Returns:
            Age in months
        """
        if not created_at:
            return 0
        
        try:
            # Try to parse date
            # Format: "Jan 1, 2020" or "Joined Jan 1, 2020"
            date_str = created_at.replace('Joined', '').strip()
            
            # Try different date formats
            for fmt in ['%b %d, %Y', '%B %d, %Y', '%Y']:
                try:
                    created_date = datetime.strptime(date_str, fmt)
                    delta = relativedelta(datetime.now(), created_date)
                    months = delta.years * 12 + delta.months
                    return max(months, 1)  # Minimum 1 month
                except ValueError:
                    continue
            
            # If all formats fail, try to extract year
            year_match = re.search(r'\d{4}', date_str)
            if year_match:
                year = int(year_match.group())
                years_old = datetime.now().year - year
                return years_old * 12
            
        except Exception as e:
            logger.warning(f"Could not parse channel age: {e}")
        
        return 12  # Default to 12 months if parsing fails
    
    def analyze_channel(self, channel_data: ChannelData, videos: List[VideoData]) -> ChannelData:
        """
        Perform complete analysis on channel
        
        Args:
            channel_data: ChannelData object with basic info
            videos: List of VideoData objects
            
        Returns:
            Updated ChannelData with analysis
        """
        # Calculate average views
        if videos:
            total_views = sum(v.views for v in videos)
            channel_data.avg_views = total_views / len(videos)
        
        # Calculate affiliate percentage
        channel_data.affiliate_percentage = self.calculate_affiliate_percentage(videos)
        
        # Calculate Fiverr mentions
        channel_data.fiverr_mention_percentage = self.detect_fiverr_mentions(videos)
        
        # Calculate engagement rate
        channel_data.engagement_rate = self.calculate_engagement_rate(
            channel_data.avg_views,
            channel_data.subscriber_count
        )
        
        # Calculate upload frequency
        channel_age_months = self.parse_channel_age(channel_data.created_at)
        channel_data.upload_frequency = self.calculate_upload_frequency(
            channel_data.total_videos,
            channel_age_months
        )
        
        # Store sample titles
        channel_data.sample_video_titles = [v.title for v in videos[:5]]
        channel_data.recent_videos = videos
        
        return channel_data
