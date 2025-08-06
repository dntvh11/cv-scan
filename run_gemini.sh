#!/bin/bash

# CV Evaluation System - Google Gemini Version
# This script starts the Gemini-powered CV evaluation web app

echo "🤖 CV Evaluation System - Google Gemini Edition"
echo "================================================"

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Check if Google Generative AI is installed
if ! .venv/bin/python -c "import google.generativeai" &> /dev/null; then
    echo "📦 Installing Google Generative AI..."
    .venv/bin/python -m pip install google-generativeai
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please create it with your Google API key."
    exit 1
fi

# Check if Google API key is set
if grep -q "your_google_api_key_here" .env; then
    echo "⚠️  Please update your Google API key in the .env file."
    echo ""
    echo "🆓 To get your FREE Google Gemini API key:"
    echo "1. Go to: https://makersuite.google.com/app/apikey"
    echo "2. Sign in with Google account"
    echo "3. Click 'Create API Key'"
    echo "4. Copy and paste it in the .env file"
    echo ""
    read -p "Do you want to continue anyway? (y/n): " continue_anyway
    if [[ ! $continue_anyway =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "🚀 Starting Google Gemini CV Evaluator..."
echo "📱 The app will be available at: http://localhost:8501"
echo ""
echo "✨ Features:"
echo "   • Real AI analysis (not fake data!)"
echo "   • FREE Google Gemini API"
echo "   • Analyze your actual PDF CVs"
echo "   • Detailed scoring and feedback"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

# Start the Gemini app
.venv/bin/python -m streamlit run gemini_app.py
