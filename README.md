# Florida Universities Social Media Analytics Dashboard

A comprehensive, industry-ready dashboard for analyzing social media performance across 12 Florida state universities.

## Features

- **Multi-Platform Analysis**: Track Instagram, Facebook, and LinkedIn performance
- **Weekly Tracking**: Monitor stats across 7+ weeks of data
- **University Comparison**: Compare all 12 universities side-by-side
- **Top 3 Rankings**: Identify top performers by likes, engagement, and more
- **Growth Trends**: Visualize follower growth, engagement trends over time
- **Key Metrics**: Total followers, likes, posts, comments, and engagement rates
- **Interactive Filters**: Filter by platform, university, and week range

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

Run the dashboard:
```bash
streamlit run dashboard.py
```

The dashboard will open in your default web browser at `http://localhost:8501`

## Data Structure

The dashboard expects a CSV file with the following structure:
- Row 2: Headers with INSTAGRAM, FACEBOOK, LINKEDIN and university names
- Subsequent rows: Week data with followers, posts, likes, and comments

## Features Overview

### Key Performance Indicators
- Total followers across all platforms
- Total likes, posts, and comments
- Engagement rates

### Top 3 Rankings
- Top 3 universities by total likes per platform
- Top 3 universities by engagement rate per platform

### Growth Trends
- Follower growth over time
- Post frequency trends
- Engagement rate comparisons

### Detailed Comparison Table
- Side-by-side comparison of all universities
- Platform-specific metrics
- Average engagement rates

## Requirements

- Python 3.8+
- Streamlit
- Pandas
- NumPy
- Plotly

## Notes

- The dashboard automatically loads data from `Florida Universities SM Tracking - Sheet1 (2).csv`
- If that file doesn't exist, it will try `Florida Universities SM Tracking - Sheet1 (1).csv`
- Data is cached for better performance

