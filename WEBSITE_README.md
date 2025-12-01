# Florida Universities Social Media Analytics - Website

A beautiful, interactive website for analyzing social media performance across 12 Florida state universities.

## 🌐 Quick Start

### Option 1: Run Locally (Testing)

**Using Python:**
```bash
python3 server.py
```
Then open http://localhost:8000 in your browser

### Option 2: Host Online (Free Options)

- **Netlify**: Drag & drop folder.
- **GitHub Pages**: Upload files & enable Pages.
- **Vercel**: Import project.

## ✨ New Features (v2.0)

- **🌙 Dark Mode**: Toggle between light and dark themes with a click.
- **🎨 Modern UI**: Glassmorphism design, refined typography, and smooth transitions.
- **📱 Responsive**: Optimized for mobile, tablet, and desktop.

## 📁 Files Required

- `index.html` - Main HTML file
- `app.js` - JavaScript application
- `data.json` - Data file (generated from CSV)

## 🔄 Updating Data

To update the data:
1. Update your CSV file
2. Run the Python script to regenerate JSON:
```bash
python3 -c "from data_processor import get_clean_dataframe; import json; df = get_clean_dataframe('Florida Universities SM Tracking - Sheet1 (2).csv'); df.to_json('data.json', orient='records', indent=2)"
```
3. Upload the new `data.json` file

## 🎨 Customization

### Change Colors
Edit the CSS variables in `index.html`'s `<style>` section:
```css
:root {
    --accent-color: #3498db;
    /* ... */
}
```

### Add More Charts
Edit `app.js` and add new chart functions following the existing pattern.

## 🐛 Troubleshooting

**Charts looking weird in Dark Mode?**
- Refresh the page. Chart.js sometimes needs a refresh to pick up font color changes completely if the theme is switched rapidly.

**Data not loading?**
- Make sure you're running a local server (python3 server.py) and not just opening the HTML file directly.

## 📝 Notes

- The website uses Chart.js (loaded from CDN)
- No external dependencies required
- All code is in plain HTML/CSS/JavaScript
