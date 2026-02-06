"""
Data models for YouTube Channel Finder
"""
from dataclasses import dataclass, field, asdict
from typing import List, Optional
from datetime import datetime


@dataclass
class VideoData:
    """Represents a single YouTube video"""
    title: str
    url: str
    views: int = 0
    upload_date: Optional[str] = None
    duration_seconds: int = 0
    has_affiliate_keywords: bool = False
    
    
@dataclass
class ChannelData:
    """Represents a YouTube channel with analysis"""
    channel_id: str
    channel_name: str
    channel_url: str
    subscriber_count: int = 0
    total_videos: int = 0
    created_at: Optional[str] = None
    country: Optional[str] = None
    
    # Calculated metrics
    avg_views: float = 0.0
    engagement_rate: float = 0.0  # avg_views / subscribers
    upload_frequency: float = 0.0  # videos per month
    affiliate_percentage: float = 0.0  # % of videos with affiliate intent
    fiverr_mention_percentage: float = 0.0  # % of videos mentioning Fiverr
    
    # Scoring
    affiliate_score: float = 0.0  # 0-100
    fiverr_suitability: str = "UNKNOWN"  # YES/MAYBE/NO
    primary_category: str = ""
    
    # Sample data
    sample_video_titles: List[str] = field(default_factory=list)
    recent_videos: List[VideoData] = field(default_factory=list)
    
    # Metadata
    scraped_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        """Convert to dictionary for export"""
        data = asdict(self)
        # Convert video objects to titles only for sample
        data['sample_video_titles'] = [v.title for v in self.recent_videos[:5]]
        data['recent_videos'] = [asdict(v) for v in self.recent_videos]
        return data
    
    def to_flat_dict(self):
        """Convert to flat dictionary for CSV export"""
        return {
            'channel_id': self.channel_id,
            'channel_name': self.channel_name,
            'channel_url': self.channel_url,
            'subscriber_count': self.subscriber_count,
            'total_videos': self.total_videos,
            'created_at': self.created_at,
            'country': self.country,
            'avg_views': round(self.avg_views, 2),
            'engagement_rate': round(self.engagement_rate, 2),
            'upload_frequency': round(self.upload_frequency, 2),
            'affiliate_percentage': round(self.affiliate_percentage, 2),
            'fiverr_mention_percentage': round(self.fiverr_mention_percentage, 2),
            'affiliate_score': round(self.affiliate_score, 2),
            'fiverr_suitability': self.fiverr_suitability,
            'primary_category': self.primary_category,
            'sample_titles': ' | '.join(self.sample_video_titles[:3]),
            'scraped_at': self.scraped_at
        }


@dataclass
class SearchResult:
    """Represents a search result from YouTube"""
    video_title: str
    video_url: str
    channel_name: str
    channel_url: str
    channel_id: str
    views: str = "0"
    upload_time: str = ""
