#!/bin/bash

# CV Evaluation System - Streamlit Web App Runner
# This script starts the Streamlit web application

echo "=========================================="
echo "CV Evaluation System - Web Application"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Error: Virtual environment not found. Please run setup.sh first."
    exit 1
fi

# Check if Streamlit is installed
if ! .venv/bin/python -c "import streamlit" &> /dev/null; then
    echo "Installing Streamlit..."
    .venv/bin/python -m pip install streamlit
fi

# Check if .env file exists and has API key
if [ ! -f ".env" ]; then
    echo "Error: .env file not found. Please create it with your OpenAI API key."
    exit 1
fi

if grep -q "your_openai_api_key_here" .env; then
    echo "Warning: Please update your OpenAI API key in the .env file."
    echo "Current .env content:"
    cat .env
    echo ""
    read -p "Do you want to continue anyway? (y/n): " continue_anyway
    if [[ ! $continue_anyway =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Starting Streamlit web application..."
echo "The app will be available at: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

# Start Streamlit app
.venv/bin/python -m streamlit run streamlit_app.py
