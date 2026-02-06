"""
Scoring system for ranking channels by affiliate marketing potential
"""
import logging
from models import ChannelData

logger = logging.getLogger(__name__)


class ChannelScorer:
    """Calculates affiliate relevance score (0-100) for channels"""
    
    def __init__(self, weights: dict = None):
        """
        Initialize scorer with weights
        
        Args:
            weights: Dictionary of scoring weights (must sum to 1.0)
        """
        self.weights = weights or {
            'affiliate_percentage': 0.40,
            'engagement_rate': 0.20,
            'upload_frequency': 0.15,
            'subscriber_range': 0.15,
            'content_quality': 0.10
        }
        
        # Validate weights sum to 1.0
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Weights sum to {total}, not 1.0. Normalizing...")
            for key in self.weights:
                self.weights[key] /= total
    
    def score_affiliate_percentage(self, percentage: float) -> float:
        """
        Score based on affiliate content percentage
        
        Args:
            percentage: 0-100
            
        Returns:
            Score contribution (weighted)
        """
        # Direct mapping: 70% = 70 points, 100% = 100 points
        raw_score = percentage
        return raw_score * self.weights['affiliate_percentage']
    
    def score_engagement_rate(self, engagement_rate: float) -> float:
        """
        Score based on engagement (views per subscriber)
        
        Args:
            engagement_rate: Percentage (0-100+)
            
        Returns:
            Score contribution (weighted)
        """
        # 5-20% engagement is optimal
        # Less than 5% = low score
        # More than 20% = excellent score
        if engagement_rate < 5:
            raw_score = engagement_rate * 10  # 0-50 points
        elif engagement_rate <= 20:
            raw_score = 50 + (engagement_rate - 5) * 3.33  # 50-100 points
        else:
            raw_score = 100  # Excellent
        
        return min(raw_score, 100) * self.weights['engagement_rate']
    
    def score_upload_frequency(self, videos_per_month: float) -> float:
        """
        Score based on upload frequency
        
        Args:
            videos_per_month: Videos uploaded per month
            
        Returns:
            Score contribution (weighted)
        """
        # 1-4 videos/month is optimal
        if videos_per_month < 1:
            raw_score = videos_per_month * 50  # 0-50 points
        elif videos_per_month <= 4:
            raw_score = 50 + (videos_per_month - 1) * 16.67  # 50-100 points
        else:
            raw_score = 100  # Very active
        
        return min(raw_score, 100) * self.weights['upload_frequency']
    
    def score_subscriber_range(self, subscribers: int) -> float:
        """
        Score based on subscriber count
        
        Args:
            subscribers: Total subscriber count
            
        Returns:
            Score contribution (weighted)
        """
        # Optimal range: 5K-50K (sweet spot for Fiverr affiliates)
        # Acceptable: 500-200K
        if subscribers < 500:
            raw_score = 0
        elif subscribers < 5000:
            # 500-5K: 0-70 points
            raw_score = ((subscribers - 500) / 4500) * 70
        elif subscribers <= 50000:
            # 5K-50K: 70-100 points (optimal range)
            raw_score = 70 + ((subscribers - 5000) / 45000) * 30
        elif subscribers <= 200000:
            # 50K-200K: 100-80 points (still good but less targeted)
            raw_score = 100 - ((subscribers - 50000) / 150000) * 20
        else:
            # Over 200K: 50 points (too large, less targeted)
            raw_score = 50
        
        return raw_score * self.weights['subscriber_range']
    
    def score_content_quality(self, channel: ChannelData) -> float:
        """
        Score based on overall content quality indicators
        
        Args:
            channel: ChannelData object
            
        Returns:
            Score contribution (weighted)
        """
        quality_score = 0
        
        # Factor 1: Channel has substantial content
        if channel.total_videos >= 50:
            quality_score += 40
        elif channel.total_videos >= 20:
            quality_score += 30
        elif channel.total_videos >= 10:
            quality_score += 20
        
        # Factor 2: Consistent viewership
        if channel.avg_views > 1000:
            quality_score += 30
        elif channel.avg_views > 500:
            quality_score += 20
        elif channel.avg_views > 100:
            quality_score += 10
        
        # Factor 3: Sample titles are descriptive
        avg_title_length = sum(len(t) for t in channel.sample_video_titles) / max(len(channel.sample_video_titles), 1)
        if avg_title_length > 40:  # Descriptive titles
            quality_score += 30
        elif avg_title_length > 20:
            quality_score += 20
        
        return min(quality_score, 100) * self.weights['content_quality']
    
    def calculate_total_score(self, channel: ChannelData) -> float:
        """
        Calculate total affiliate relevance score
        
        Args:
            channel: ChannelData object with all metrics
            
        Returns:
            Total score (0-100)
        """
        score = 0
        
        score += self.score_affiliate_percentage(channel.affiliate_percentage)
        score += self.score_engagement_rate(channel.engagement_rate)
        score += self.score_upload_frequency(channel.upload_frequency)
        score += self.score_subscriber_range(channel.subscriber_count)
        score += self.score_content_quality(channel)
        
        # Cap at 100
        final_score = min(score, 100.0)
        
        logger.debug(f"Channel '{channel.channel_name}' scored: {final_score:.2f}")
        
        return final_score
    
    def determine_suitability(self, channel: ChannelData) -> str:
        """
        Determine Fiverr affiliate suitability rating
        
        Args:
            channel: ChannelData object
            
        Returns:
            'YES', 'MAYBE', or 'NO'
        """
        score = channel.affiliate_score
        
        # Check disqualifying factors
        if channel.fiverr_mention_percentage > 30:
            return "NO"  # Too much Fiverr mentions = spam
        
        if channel.affiliate_percentage < 70:
            return "NO"  # Not enough affiliate content
        
        if channel.subscriber_count < 500:
            return "NO"  # Too small
        
        # Score-based suitability
        if score >= 70:
            return "YES"
        elif score >= 50:
            return "MAYBE"
        else:
            return "NO"
