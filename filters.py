"""
Filter module for channel validation
"""
import logging
from models import ChannelData

logger = logging.getLogger(__name__)


class ChannelFilter:
    """Filters channels based on criteria"""
    
    def __init__(self, filters: dict):
        """
        Initialize filter with criteria
        
        Args:
            filters: Dictionary of filter criteria
        """
        self.min_subscribers = filters.get('min_subscribers', 500)
        self.max_subscribers = filters.get('max_subscribers', 200000)
        self.min_view_rate_percent = filters.get('min_view_rate_percent', 5)
        self.min_affiliate_percentage = filters.get('min_affiliate_percentage', 70)
        self.max_fiverr_mentions_percent = filters.get('max_fiverr_mentions_percent', 30)
        self.min_videos_count = filters.get('min_videos_count', 10)
        self.min_channel_age_months = filters.get('min_channel_age_months', 3)
        
    def passes_filters(self, channel: ChannelData) -> tuple[bool, str]:
        """
        Check if channel passes all filters
        
        Args:
            channel: ChannelData object
            
        Returns:
            Tuple of (passes: bool, reason: str)
        """
        # Subscriber count range
        if channel.subscriber_count < self.min_subscribers:
            return False, f"Too few subscribers ({channel.subscriber_count} < {self.min_subscribers})"
        
        if channel.subscriber_count > self.max_subscribers:
            return False, f"Too many subscribers ({channel.subscriber_count} > {self.max_subscribers})"
        
        # Engagement rate (views per subscriber)
        if channel.engagement_rate < self.min_view_rate_percent:
            return False, f"Low engagement rate ({channel.engagement_rate:.1f}% < {self.min_view_rate_percent}%)"
        
        # Affiliate content percentage
        if channel.affiliate_percentage < self.min_affiliate_percentage:
            return False, f"Low affiliate content ({channel.affiliate_percentage:.1f}% < {self.min_affiliate_percentage}%)"
        
        # Fiverr mentions (spam check)
        if channel.fiverr_mention_percentage > self.max_fiverr_mentions_percent:
            return False, f"Too many Fiverr mentions ({channel.fiverr_mention_percentage:.1f}% > {self.max_fiverr_mentions_percent}%)"
        
        # Minimum video count
        if channel.total_videos < self.min_videos_count:
            return False, f"Too few videos ({channel.total_videos} < {self.min_videos_count})"
        
        # All checks passed
        return True, "Passed all filters"
    
    def filter_channels(self, channels: list[ChannelData]) -> tuple[list[ChannelData], list[tuple[ChannelData, str]]]:
        """
        Filter a list of channels
        
        Args:
            channels: List of ChannelData objects
            
        Returns:
            Tuple of (passed_channels, rejected_channels_with_reasons)
        """
        passed = []
        rejected = []
        
        for channel in channels:
            passes, reason = self.passes_filters(channel)
            
            if passes:
                passed.append(channel)
                logger.debug(f"✓ Channel '{channel.channel_name}' passed filters")
            else:
                rejected.append((channel, reason))
                logger.debug(f"✗ Channel '{channel.channel_name}' rejected: {reason}")
        
        logger.info(f"Filter results: {len(passed)} passed, {len(rejected)} rejected")
        
        return passed, rejected
