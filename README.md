# 🎯 YouTube Fiverr Affiliate Channel Finder

A powerful Streamlit application that finds YouTube channels perfect for Fiverr affiliate marketing using intelligent web scraping and content analysis.

## ✨ Features

- **🔍 Smart Search**: Scrapes YouTube across 7 Fiverr service categories
- **🤖 No API Required**: Uses Playwright browser automation (no YouTube API key needed)
- **📊 Intelligent Scoring**: Multi-factor scoring system (0-100) based on:
  - Affiliate content percentage (70-100%)
  - Engagement rate (views per subscriber)
  - Upload frequency
  - Subscriber range (500-200K optimal)
  - Content quality indicators
- **🎯 Auto-Filtering**: Excludes Fiverr-heavy channels to avoid spam detection
- **💎 Premium UI**: Modern Streamlit interface with real-time progress
- **📥 Export Options**: Download results as CSV or JSON

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browser

```bash
playwright install chromium
```

### 3. Run the App

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 How to Use

### 1. Select Categories
In the sidebar, choose which Fiverr categories to search:
- Graphics & Design
- Digital Marketing
- Writing & Translation
- Video & Animation
- Programming & Tech
- AI Services
- Business & Consulting

### 2. Configure Settings
Adjust search parameters:
- **Max Channels per Category**: How many to find per category
- **Videos to Analyze**: Number of recent videos to check
- **Headless Mode**: Run browser invisibly (faster)

### 3. Set Filters
Fine-tune channel requirements:
- **Subscriber Range**: 500 - 200,000 (customizable)
- **Min Affiliate Content**: 70% minimum (recommended)
- **Max Fiverr Mentions**: 30% maximum (prevents spam)

### 4. Start Search
Click "🚀 Start Search" and watch real-time progress as channels are found and analyzed.

### 5. Review Results
- Sort by Score, Subscribers, Engagement, or Affiliate %
- Filter by minimum score
- Expand channels to see detailed metrics
- Export qualified channels to CSV/JSON

## 📊 Understanding the Scores

### Affiliate Score (0-100)
Weighted calculation based on:
- **40%** - Affiliate content percentage
- **20%** - Engagement rate
- **15%** - Upload frequency
- **15%** - Subscriber range
- **10%** - Content quality

### Fiverr Suitability
- **YES** (Score ≥70): Excellent fit for Fiverr affiliates
- **MAYBE** (Score 50-69): Could work with right approach
- **NO** (Score <50): Not recommended

## 🛠️ Configuration

Edit `config.yaml` to customize:

```yaml
headless_mode: true
max_channels_per_category: 50
max_videos_to_analyze: 20

filters:
  min_subscribers: 500
  max_subscribers: 200000
  min_affiliate_percentage: 70
  max_fiverr_mentions_percent: 30
```

## 📁 Project Structure

```
form-submission/
├── app.py                 # Main Streamlit application
├── config.py              # Category keywords and constants
├── config.yaml            # User configuration
├── youtube_scraper.py     # Playwright web scraper
├── analyzer.py            # Content analysis engine
├── scoring.py             # Channel scoring system
├── filters.py             # Channel filtering logic
├── models.py              # Data models
├── utils.py               # Utilities (export, logging)
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🎯 How It Works

1. **Search**: For each keyword in selected categories, scrapes YouTube search results
2. **Extract**: Identifies unique channels from search results
3. **Analyze**: Visits each channel to scrape:
   - Subscriber count
   - Total videos
   - Recent video titles and views
   - Channel age and country
4. **Score**: Calculates affiliate relevance score using multi-factor algorithm
5. **Filter**: Applies filters to find best candidates
6. **Rank**: Sorts by score and presents top channels

## ⚠️ Important Notes

### Rate Limiting
- Built-in delays prevent detection (2-3 seconds between requests)
- Recommended: Run in headless mode for best performance
- Don't reduce delays below 1 second

### Fiverr Affiliate Strategy
The script specifically:
- ✅ Finds channels with tutorial/review content
- ✅ Targets service-based niches (design, marketing, coding, etc.)
- ✅ Avoids channels already promoting Fiverr heavily
- ✅ Prioritizes 5K-50K subscriber range (highest engagement)

### Browser Automation
- Uses stealth mode to avoid detection
- Mimics human browsing patterns
- Randomizes delays between actions

## 🐛 Troubleshooting

### "NotImplementedError" on Windows
**Already Fixed!** The app uses `WindowsSelectorEventLoopPolicy` for Windows compatibility.

**If you still see this error:**
1. Make sure you **restarted Streamlit** after updating the code
2. Stop the app (Ctrl+C) and run `streamlit run app.py` again

The fix changes Windows event loop from ProactorEventLoop to SelectorEventLoop which supports subprocesses.

### "Browser not found"
```bash
playwright install chromium
```

### "Timeout waiting for element"
- Increase timeout in `youtube_scraper.py`
- Check internet connection
- Try non-headless mode for debugging

### "No results found"
- Check if YouTube is accessible
- Verify category keywords are correct
- Try fewer categories initially

### Slow Performance
- Enable headless mode
- Reduce max_videos_to_analyze
- Search fewer categories at once

## 📈 Tips for Best Results

1. **Start Small**: Test with 1-2 categories first
2. **Adjust Filters**: If too few results, lower min_affiliate_percentage to 60%
3. **Sweet Spot**: Focus on 5K-50K subscriber channels for best engagement
4. **Export Often**: Save results as you find good channels
5. **Review Manually**: Always verify channels before applying to Fiverr

## 🔒 Privacy & Ethics

- This tool uses **public YouTube data only**
- No authentication or private information accessed
- Respects robots.txt and rate limiting
- For research and marketing purposes only

## 📝 License

This project is for educational and commercial use. Use responsibly and in accordance with YouTube's Terms of Service.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the configuration settings
3. Try running in non-headless mode to see what's happening

---

**Made for finding the best YouTube channels for Fiverr affiliate marketing** 🚀
