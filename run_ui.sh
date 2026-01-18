#!/bin/bash

# Quick start script for Prompt Optimizer UI
# This script checks dependencies and launches the Streamlit app

echo "🚀 Prompt Optimizer - Quick Start"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not installed. Please install pip3."
    exit 1
fi

echo "✓ pip3 found"

# Check if Streamlit is installed
if ! python3 -c "import streamlit" 2>/dev/null; then
    echo "⚠️  Streamlit not found. Installing dependencies..."
    pip3 install streamlit dspy-ai openai python-dotenv
else
    echo "✓ Streamlit found"
fi

# Check if other dependencies are installed
echo ""
echo "Checking dependencies..."

for package in dspy openai; do
    if python3 -c "import $package" 2>/dev/null; then
        echo "✓ $package installed"
    else
        echo "⚠️  $package not found. Installing..."
        if [ "$package" == "dspy" ]; then
            pip3 install dspy-ai
        else
            pip3 install $package
        fi
    fi
done

echo ""
echo "=================================="
echo "✓ All dependencies ready!"
echo ""
echo "Starting Streamlit app..."
echo "The app will open in your default browser at http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=================================="
echo ""

# Launch Streamlit
streamlit run app.py
