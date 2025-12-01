# Quick Start Guide

## 🚀 Getting Started

### Option 1: Using the Shell Script (Easiest)
```bash
./run_dashboard.sh
```

### Option 2: Manual Start
```bash
# Install dependencies (first time only)
pip3 install -r requirements.txt

# Run the dashboard
streamlit run dashboard.py
```

The dashboard will automatically open in your browser at `http://localhost:8501`

## 📊 Dashboard Features

### 1. **Key Performance Indicators (KPIs)**
   - Total Followers across all platforms
   - Total Likes, Posts, and Comments
   - Real-time metrics based on your filters

### 2. **Top 3 Rankings**
   - Top 3 universities by total likes per platform
   - Top 3 universities by engagement rate per platform
   - Updated based on selected filters

### 3. **Growth Trends & Analysis**
   - **Growth Trends Tab**: Follower, post, likes, and comments growth over time
   - **Comparisons Tab**: Side-by-side comparisons of universities
   - **Heatmap Tab**: Visual heatmaps showing performance across weeks
   - **Engagement Tab**: Engagement rate analysis and trends

### 4. **Detailed Comparison Table**
   - Complete breakdown by platform and university
   - All key metrics in one view
   - Sortable and filterable

### 5. **Key Insights & Recommendations**
   - Performance highlights
   - Strategic recommendations
   - Growth analysis

### 6. **Export Functionality**
   - Download comparison data as CSV
   - Download raw filtered data as CSV

## 🎯 How to Use

1. **Select Platforms**: Choose which social media platforms to analyze (Instagram, Facebook, LinkedIn)
2. **Select Universities**: Pick which universities to compare (default: all 12)
3. **Select Weeks**: Choose the time period to analyze (default: first 7 weeks)
4. **Explore**: Navigate through different tabs and visualizations
5. **Export**: Download data for further analysis or reporting

## 📈 Tips for Best Results

- **Weekly Tracking**: Use the week filter to focus on specific time periods
- **Platform Comparison**: Compare performance across different platforms
- **Top 3 Analysis**: Use the rankings to identify best practices
- **Heatmaps**: Identify patterns and trends across weeks
- **Engagement Rates**: Focus on engagement rates for quality metrics, not just volume

## 🔧 Troubleshooting

**Dashboard won't start?**
- Make sure all dependencies are installed: `pip3 install -r requirements.txt`
- Check that Python 3.8+ is installed: `python3 --version`

**No data showing?**
- Verify the CSV file exists: `Florida Universities SM Tracking - Sheet1 (2).csv`
- Check that filters aren't too restrictive
- Ensure the CSV file format matches the expected structure

**Charts not displaying?**
- Check browser console for errors
- Try refreshing the page
- Clear browser cache if needed

## 📝 Notes

- Data is automatically cached for better performance
- The dashboard updates in real-time as you change filters
- All visualizations are interactive - hover for details, click legends to filter

