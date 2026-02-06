"""
Utility functions for data export, logging, etc.
"""
import pandas as pd
import json
import logging
from pathlib import Path
from typing import List
from datetime import datetime

from models import ChannelData


def setup_logging(level=logging.INFO):
    """Configure logging"""
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )


def export_to_csv(channels: List[ChannelData], filepath: str):
    """
    Export channels to CSV
    
    Args:
        channels: List of ChannelData objects
        filepath: Output file path
    """
    if not channels:
        logging.warning("No channels to export")
        return
    
    # Convert to flat dictionaries
    data = [ch.to_flat_dict() for ch in channels]
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Sort by score descending
    df = df.sort_values('affiliate_score', ascending=False)
    
    # Save to CSV
    df.to_csv(filepath, index=False)
    logging.info(f"Exported {len(channels)} channels to CSV: {filepath}")


def export_to_json(channels: List[ChannelData], filepath: str):
    """
    Export channels to JSON (with full details)
    
    Args:
        channels: List of ChannelData objects
        filepath: Output file path
    """
    if not channels:
        logging.warning("No channels to export")
        return
    
    # Convert to dictionaries
    data = [ch.to_dict() for ch in channels]
    
    # Sort by score
    data.sort(key=lambda x: x['affiliate_score'], reverse=True)
    
    # Save to JSON
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    logging.info(f"Exported {len(channels)} channels to JSON: {filepath}")


def create_output_directory(base_dir: str = "./results") -> Path:
    """
    Create output directory with timestamp
    
    Args:
        base_dir: Base directory for results
        
    Returns:
        Path to output directory
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path(base_dir) / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logging.info(f"Created output directory: {output_dir}")
    return output_dir


def format_number(num: int) -> str:
    """
    Format number with K/M suffix
    
    Args:
        num: Number to format
        
    Returns:
        Formatted string
    """
    if num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}K"
    else:
        return str(num)
