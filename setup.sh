#!/bin/bash

# Setup script for Clipped Video Service

echo "=========================================="
echo "Clipped Video Service - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if python3-venv is installed
echo ""
echo "Checking python3-venv..."
if python3 -m venv --help &> /dev/null
then
    echo "✓ python3-venv is installed"
else
    echo "✗ python3-venv not found!"
    echo "Please install python3-venv:"
    echo "  Ubuntu/Debian: sudo apt install python3.12-venv"
    echo "  (or use your Python version: sudo apt install python3-venv)"
    exit 1
fi

# Check if ffmpeg is installed
echo ""
echo "Checking ffmpeg..."
if command -v ffmpeg &> /dev/null
then
    ffmpeg_version=$(ffmpeg -version | head -n1)
    echo "✓ ffmpeg found: $ffmpeg_version"
else
    echo "✗ ffmpeg not found!"
    echo "Please install ffmpeg:"
    echo "  Ubuntu/Debian: sudo apt install ffmpeg"
    echo "  macOS: brew install ffmpeg"
    echo "  Windows: Download from https://ffmpeg.org/download.html"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo ""
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Setup .env file
echo ""
echo "Setting up environment file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✓ .env file created from .env.example"
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env file and add your Gemini API key!"
    echo "   Get your API key from: https://makersuite.google.com/app/apikey"
else
    echo "✓ .env file already exists"
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p downloads temp output
echo "✓ Directories created"

echo ""
echo "=========================================="
echo "✓ Setup complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your GEMINI_API_KEY"
echo "2. Activate virtual environment: source venv/bin/activate"
echo "3. Run the service:"
echo "   python main.py --url 'YOUR_YOUTUBE_URL'"
echo ""
