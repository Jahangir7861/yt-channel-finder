# Streamlit Cloud Deployment Guide

## 📦 Files for Deployment

Upload these files to your Streamlit Cloud app:

### Required Files
- `app.py` - Main application
- `requirements.txt` - Python dependencies  
- `packages.txt` - System dependencies for Playwright
- `config.yaml` - Configuration
- All module files:
  - `youtube_scraper.py`
  - `analyzer.py`
  - `scoring.py`
  - `filters.py`
  - `models.py`
  - `config.py`
  - `utils.py`

## ⚙️ Streamlit Cloud Configuration

### 1. Python Version
Set Python version to **3.11** (not 3.13) for better Playwright compatibility.

In your Streamlit Cloud app settings:
- Advanced Settings → Python version → **3.11**

### 2. Install Script
The `packages.txt` file will automatically install system dependencies.

Playwright browsers will be installed via the requirements.txt.

## 🚀 Deployment Steps

1. **Push to GitHub**:
   ```bash
   git add .
   git commit -m "YouTube channel finder app"
   git push
   ```

2. **Deploy on Streamlit Cloud**:
   - Go to https://share.streamlit.io/
   - Click "New app"
   - Select your repository
   - Main file: `app.py`
   - Python version: **3.11**
   - Click Deploy

3. **Wait for Installation** (takes 3-5 minutes):
   - Python packages installing...
   - System packages installing...
   - Playwright browsers downloading...
   - App starting...

## ⚠️ Known Issues

### Playwright on Streamlit Cloud
Streamlit Cloud has limited resources. If you encounter memory issues:

1. **Reduce concurrent operations**:
   - Lower `max_channels_per_category` to 10-20
   - Lower `max_videos_to_analyze` to 10

2. **Use headless mode** (already enabled by default)

3. **Search fewer categories** at once

### Alternative: Run Locally
For best performance, run the app locally on your computer:
```bash
streamlit run app.py
```

Local execution is **much faster** and has no resource limits.

## 📝 Notes

- First deployment takes 5-10 minutes
- Subsequent updates are faster
- Streamlit Cloud apps sleep after inactivity
- First load after sleep may be slow (browser installation)
