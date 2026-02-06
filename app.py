"""
Streamlit App for Finding YouTube Channels for Fiverr Affiliate Marketing
"""
import streamlit as st
import asyncio
import sys
import yaml
import pandas as pd
from pathlib import Path
import logging
from datetime import datetime

# Fix for Windows - Use SelectorEventLoop instead of ProactorEventLoop
# This is required for subprocess support (Playwright browser automation)
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from config import CATEGORY_KEYWORDS
from youtube_scraper import YouTubeScraper
from analyzer import ContentAnalyzer
from scoring import ChannelScorer
from filters import ChannelFilter
from models import ChannelData
from utils import export_to_csv, export_to_json, format_number, setup_logging

# Page config
st.set_page_config(
    page_title="YouTube Affiliate Channel Finder",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    .channel-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
    }
    .success-badge {
        background: #10b981;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    .warning-badge {
        background: #f59e0b;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
    }
    .info-badge {
        background: #3b82f6;
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.875rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = []
if 'is_running' not in st.session_state:
    st.session_state.is_running = False
if 'config' not in st.session_state:
    # Load config
    try:
        with open('config.yaml', 'r') as f:
            st.session_state.config = yaml.safe_load(f)
    except:
        st.session_state.config = {
            'headless_mode': True,
            'max_channels_per_category': 50,
            'max_videos_to_analyze': 20,
            'search_results_per_keyword': 30,
            'filters': {
                'min_subscribers': 500,
                'max_subscribers': 200000,
                'min_view_rate_percent': 5,
                'min_affiliate_percentage': 70,
                'max_fiverr_mentions_percent': 30,
                'min_videos_count': 10
            },
            'scoring_weights': {
                'affiliate_percentage': 0.40,
                'engagement_rate': 0.20,
                'upload_frequency': 0.15,
                'subscriber_range': 0.15,
                'content_quality': 0.10
            }
        }

# Setup logging
setup_logging(logging.WARNING)  # Only show warnings/errors in Streamlit


# Header
st.markdown('<h1 class="main-header">🎯 YouTube Fiverr Affiliate Channel Finder</h1>', unsafe_allow_html=True)
st.markdown("Find high-quality YouTube channels perfect for Fiverr affiliate marketing")

# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Category selection
    st.subheader("Categories to Search")
    selected_categories = []
    for category in CATEGORY_KEYWORDS.keys():
        if st.checkbox(category, value=True, key=f"cat_{category}"):
            selected_categories.append(category)
    
    st.divider()
    
    # Search settings
    st.subheader("Search Settings")
    max_channels = st.number_input(
        "Max Channels per Category",
        min_value=5,
        max_value=100,
        value=st.session_state.config['max_channels_per_category'],
        step=5
    )
    
    max_videos = st.number_input(
        "Videos to Analyze",
        min_value=10,
        max_value=50,
        value=st.session_state.config['max_videos_to_analyze'],
        step=5
    )
    
    headless_mode = st.checkbox(
        "Headless Mode (Faster)",
        value=st.session_state.config['headless_mode']
    )
    
    st.divider()
    
    # Filters
    st.subheader("Channel Filters")
    
    min_subs = st.number_input(
        "Min Subscribers",
        min_value=100,
        max_value=10000,
        value=st.session_state.config['filters']['min_subscribers'],
        step=100
    )
    
    max_subs = st.number_input(
        "Max Subscribers",
        min_value=10000,
        max_value=1000000,
        value=st.session_state.config['filters']['max_subscribers'],
        step=10000
    )
    
    min_affiliate_pct = st.slider(
        "Min Affiliate Content %",
        min_value=50,
        max_value=100,
        value=st.session_state.config['filters']['min_affiliate_percentage'],
        step=5
    )
    
    max_fiverr_pct = st.slider(
        "Max Fiverr Mentions %",
        min_value=0,
        max_value=50,
        value=st.session_state.config['filters']['max_fiverr_mentions_percent'],
        step=5
    )


# Main content
if not selected_categories:
    st.warning("⚠️ Please select at least one category from the sidebar")
else:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Selected Categories", len(selected_categories))
    with col2:
        st.metric("Total Keywords", sum(len(CATEGORY_KEYWORDS[cat]) for cat in selected_categories))
    with col3:
        st.metric("Found Channels", len(st.session_state.results))
    
    st.divider()
    
    # Start button
    if not st.session_state.is_running:
        if st.button("🚀 Start Search", type="primary", use_container_width=True):
            st.session_state.is_running = True
            st.session_state.results = []
            st.rerun()
    else:
        if st.button("⏸️ Stop Search", type="secondary", use_container_width=True):
            st.session_state.is_running = False
            st.rerun()


# Search execution
if st.session_state.is_running:
    st.info("🔍 Search in progress... This may take several minutes.")
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    results_container = st.container()
    
    async def run_search():
        """Execute the search asynchronously"""
        all_channels = []
        
        # Initialize components
        analyzer = ContentAnalyzer()
        scorer = ChannelScorer(weights=st.session_state.config['scoring_weights'])
        channel_filter = ChannelFilter(filters={
            'min_subscribers': min_subs,
            'max_subscribers': max_subs,
            'min_view_rate_percent': st.session_state.config['filters']['min_view_rate_percent'],
            'min_affiliate_percentage': min_affiliate_pct,
            'max_fiverr_mentions_percent': max_fiverr_pct,
            'min_videos_count': st.session_state.config['filters']['min_videos_count']
        })
        
        # Calculate total keywords
        total_keywords = sum(len(CATEGORY_KEYWORDS[cat]) for cat in selected_categories)
        processed_keywords = 0
        
        async with YouTubeScraper(headless=headless_mode) as scraper:
            for category in selected_categories:
                keywords = CATEGORY_KEYWORDS[category]
                
                for keyword in keywords:
                    status_text.text(f"🔎 Searching: {keyword}")
                    
                    # Search YouTube
                    search_results = await scraper.search_youtube(
                        keyword,
                        max_results=st.session_state.config['search_results_per_keyword']
                    )
                    
                    # Extract unique channels
                    seen_channels = set()
                    channel_urls = []
                    
                    for result in search_results:
                        if result.channel_id not in seen_channels:
                            seen_channels.add(result.channel_id)
                            channel_urls.append((result.channel_url, result.channel_name, result.channel_id))
                    
                    # Analyze each channel
                    for channel_url, channel_name, channel_id in channel_urls[:max_channels]:
                        try:
                            status_text.text(f"📊 Analyzing: {channel_name}")
                            
                            # Scrape channel info
                            channel_info = await scraper.scrape_channel_info(channel_url)
                            
                            # Skip if not enough subscribers
                            if channel_info['subscriber_count'] < min_subs:
                                continue
                            
                            # Scrape recent videos
                            videos = await scraper.scrape_channel_videos(channel_url, max_videos)
                            
                            if not videos:
                                continue
                            
                            # Create channel data object
                            channel_data = ChannelData(
                                channel_id=channel_id,
                                channel_name=channel_name,
                                channel_url=channel_url,
                                subscriber_count=channel_info['subscriber_count'],
                                total_videos=channel_info['total_videos'],
                                created_at=channel_info['created_at'],
                                country=channel_info['country'],
                                primary_category=category
                            )
                            
                            # Analyze content
                            channel_data = analyzer.analyze_channel(channel_data, videos)
                            
                            # Calculate score
                            channel_data.affiliate_score = scorer.calculate_total_score(channel_data)
                            channel_data.fiverr_suitability = scorer.determine_suitability(channel_data)
                            
                            # Check filters
                            passes, reason = channel_filter.passes_filters(channel_data)
                            
                            if passes:
                                all_channels.append(channel_data)
                                st.session_state.results = all_channels
                                
                        except Exception as e:
                            logging.error(f"Error analyzing channel {channel_name}: {e}")
                            continue
                    
                    # Update progress
                    processed_keywords += 1
                    progress_bar.progress(processed_keywords / total_keywords)
        
        return all_channels
    
    # Run async search with proper event loop handling for Windows
    try:
        # Create new event loop with proper policy
        if sys.platform == 'win32':
            # On Windows, create a new event loop with SelectorEventLoop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            try:
                results = loop.run_until_complete(run_search())
            finally:
                loop.close()
        else:
            # On other platforms, use asyncio.run normally
            results = asyncio.run(run_search())
            
        st.session_state.is_running = False
        st.success(f"✅ Search complete! Found {len(results)} qualifying channels.")
        st.rerun()
    except Exception as e:
        st.error(f"❌ Error during search: {e}")
        import traceback
        st.code(traceback.format_exc(), language="python")
        st.session_state.is_running = False



# Display results
if st.session_state.results:
    st.header("📊 Results")
    
    # Sort options
    col1, col2 = st.columns([3, 1])
    with col1:
        sort_by = st.selectbox(
            "Sort by",
            ["Affiliate Score", "Subscribers", "Engagement Rate", "Affiliate %"],
            key="sort_by"
        )
    with col2:
        min_score = st.number_input("Min Score", min_value=0, max_value=100, value=50, step=10)
    
    # Filter and sort results
    filtered_results = [ch for ch in st.session_state.results if ch.affiliate_score >= min_score]
    
    if sort_by == "Affiliate Score":
        filtered_results.sort(key=lambda x: x.affiliate_score, reverse=True)
    elif sort_by == "Subscribers":
        filtered_results.sort(key=lambda x: x.subscriber_count, reverse=True)
    elif sort_by == "Engagement Rate":
        filtered_results.sort(key=lambda x: x.engagement_rate, reverse=True)
    else:
        filtered_results.sort(key=lambda x: x.affiliate_percentage, reverse=True)
    
    # Export buttons
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📥 Export to CSV", use_container_width=True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"results_{timestamp}.csv"
            export_to_csv(filtered_results, filepath)
            st.success(f"Exported to {filepath}")
    
    with col2:
        if st.button("📥 Export to JSON", use_container_width=True):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filepath = f"results_{timestamp}.json"
            export_to_json(filtered_results, filepath)
            st.success(f"Exported to {filepath}")
    
    st.divider()
    
    # Display channels
    for idx, channel in enumerate(filtered_results, 1):
        with st.expander(
            f"#{idx} | {channel.channel_name} | Score: {channel.affiliate_score:.1f} | {format_number(channel.subscriber_count)} subs",
            expanded=(idx <= 5)
        ):
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Affiliate Score", f"{channel.affiliate_score:.1f}/100")
            with col2:
                st.metric("Subscribers", format_number(channel.subscriber_count))
            with col3:
                st.metric("Engagement", f"{channel.engagement_rate:.1f}%")
            with col4:
                suitability_color = {
                    "YES": "success-badge",
                    "MAYBE": "warning-badge",
                    "NO": "info-badge"
                }.get(channel.fiverr_suitability, "info-badge")
                st.markdown(f'<span class="{suitability_color}">{channel.fiverr_suitability}</span>', unsafe_allow_html=True)
            
            st.write(f"**Category:** {channel.primary_category}")
            st.write(f"**Channel URL:** [{channel.channel_url}]({channel.channel_url})")
            st.write(f"**Affiliate Content:** {channel.affiliate_percentage:.1f}%")
            st.write(f"**Fiverr Mentions:** {channel.fiverr_mention_percentage:.1f}%")
            st.write(f"**Upload Frequency:** {channel.upload_frequency:.1f} videos/month")
            
            if channel.sample_video_titles:
                st.write("**Sample Video Titles:**")
                for title in channel.sample_video_titles[:3]:
                    st.write(f"- {title}")

else:
    st.info("👆 Configure settings in the sidebar and click 'Start Search' to begin")
