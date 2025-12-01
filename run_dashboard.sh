#!/bin/bash

# Florida Universities Social Media Analytics Dashboard Launcher

echo "🚀 Starting Florida Universities Social Media Analytics Dashboard..."
echo ""

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing requirements..."
    pip3 install -r requirements.txt
fi

# Run the dashboard
streamlit run dashboard.py

