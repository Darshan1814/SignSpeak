#!/bin/bash

cd "$(dirname "$0")"

echo "=== SignSpeak - Sign Language Translator ==="
echo ""

# Install system dependencies
echo "Installing system dependencies..."
brew install python-tk@3.11 enchant 2>/dev/null || true

# Check Python version
if ! command -v python3.11 &> /dev/null; then
    echo "Error: Python 3.11 is not installed"
    echo "Install with: brew install python@3.11"
    exit 1
fi

echo "Python version: $(python3.11 --version)"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment with Python 3.11..."
    python3.11 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip -q

echo "Installing core packages..."
pip install numpy opencv-python opencv-contrib-python pillow -q
pip install mediapipe -q
pip install pyttsx3 SpeechRecognition -q
pip install gTTS -q
pip install googletrans==3.1.0a0 -q
pip install tensorflow keras -q
pip install pyenchant -q

echo "Dependencies installed!"

# Check required files
if [ ! -f "cnn8grps_rad1_model.h5" ]; then
    echo "Warning: Model file 'cnn8grps_rad1_model.h5' not found"
fi

echo ""
echo "=== IMPORTANT ==="
echo "The application requires camera access."
echo "Please grant camera permission when prompted."
echo ""
echo "🚀 Starting SignSpeak application..."
python3 signspeak.py
