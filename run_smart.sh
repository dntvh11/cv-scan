#!/bin/bash

# CV Evaluation System - Smart Launcher
# Automatically detects API availability and launches appropriate version

echo "=========================================="
echo "CV Evaluation System - Smart Launcher"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Error: Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "Warning: .env file not found."
    echo "Starting in DEMO MODE (no API required)"
    echo ""
    echo "To use full AI evaluation:"
    echo "1. Create .env file with: OPENAI_API_KEY=your_key_here"
    echo "2. Add credits to your OpenAI account"
    echo ""
    echo "Starting demo application..."
    .venv/bin/python -m streamlit run demo_app.py --server.headless true --server.port 8501
    exit 0
fi

# Test OpenAI API availability
echo "Testing OpenAI API availability..."
API_TEST_RESULT=$(.venv/bin/python -c "
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('OPENAI_API_KEY')

if not api_key or api_key == 'your_openai_api_key_here':
    print('NO_API_KEY')
    exit()

try:
    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model='gpt-3.5-turbo',
        messages=[{'role': 'user', 'content': 'test'}],
        max_tokens=1
    )
    print('API_WORKING')
except Exception as e:
    if 'insufficient_quota' in str(e) or 'exceeded your current quota' in str(e):
        print('QUOTA_EXCEEDED')
    elif 'model_not_found' in str(e) or 'does not exist' in str(e):
        print('MODEL_NOT_AVAILABLE')
    else:
        print('API_ERROR')
" 2>/dev/null)

case $API_TEST_RESULT in
    "API_WORKING")
        echo "✅ OpenAI API is working!"
        echo "Starting FULL VERSION with AI evaluation..."
        echo ""
        echo "The app will be available at: http://localhost:8501"
        echo "Press Ctrl+C to stop"
        echo ""
        .venv/bin/python -m streamlit run streamlit_app.py --server.headless true --server.port 8501
        ;;
    "QUOTA_EXCEEDED")
        echo "❌ OpenAI API quota exceeded (insufficient credits)"
        echo ""
        echo "Your OpenAI account needs credits to use AI evaluation."
        echo "Please visit: https://platform.openai.com/account/billing"
        echo ""
        echo "Starting DEMO MODE instead..."
        echo "The demo app will be available at: http://localhost:8501"
        echo ""
        .venv/bin/python -m streamlit run demo_app.py --server.headless true --server.port 8501
        ;;
    "MODEL_NOT_AVAILABLE")
        echo "❌ OpenAI models not available with your API key"
        echo ""
        echo "Your API key may not have access to chat models."
        echo "Please check your OpenAI account permissions."
        echo ""
        echo "Starting DEMO MODE instead..."
        echo "The demo app will be available at: http://localhost:8501"
        echo ""
        .venv/bin/python -m streamlit run demo_app.py --server.headless true --server.port 8501
        ;;
    "NO_API_KEY")
        echo "❌ No OpenAI API key found in .env file"
        echo ""
        echo "Starting DEMO MODE (no API required)..."
        echo "The demo app will be available at: http://localhost:8501"
        echo ""
        .venv/bin/python -m streamlit run demo_app.py --server.headless true --server.port 8501
        ;;
    *)
        echo "❌ OpenAI API test failed"
        echo "Result: $API_TEST_RESULT"
        echo ""
        echo "Starting DEMO MODE as fallback..."
        echo "The demo app will be available at: http://localhost:8501"
        echo ""
        .venv/bin/python -m streamlit run demo_app.py --server.headless true --server.port 8501
        ;;
esac
