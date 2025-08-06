#!/bin/bash

# CV Evaluation System Setup Script
# This script sets up the environment for the CV evaluation system

echo "=========================================="
echo "CV Evaluation System Setup"
echo "=========================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(sys.version_info[:2])")
echo "Python version: $python_version"

# Create virtual environment (optional but recommended)
read -p "Do you want to create a virtual environment? (y/n): " create_venv
if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "Creating virtual environment..."
    python3 -m venv cv_eval_env
    source cv_eval_env/bin/activate
    echo "Virtual environment created and activated."
fi

# Install required packages
echo "Installing required packages..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ All packages installed successfully!"
else
    echo "❌ Error installing packages. Please check your internet connection and try again."
    exit 1
fi

# Check if cv_files directory exists
if [ ! -d "cv_files" ]; then
    mkdir cv_files
    echo "📁 Created cv_files directory"
fi

# Check .env file
if [ ! -f ".env" ]; then
    echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
    echo "📝 Created .env file"
fi

echo ""
echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Add your OpenAI API key to the .env file"
echo "2. Place your CV PDF files in the cv_files/ directory"
echo "3. Run the script: python cv_evaluator.py"
echo ""
echo "For detailed instructions, see README.md"
