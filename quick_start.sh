#!/bin/bash

# Yui Quick Start Script
# This script helps set up and run Yui for the first time

set -e

echo "🌸 Yui AI Companion - Quick Start Setup 🌸"
echo "=========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo -e "${YELLOW}Warning: This script is designed for Linux. Some features may not work on other systems.${NC}"
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

echo "Step 1: Checking system dependencies..."
echo "----------------------------------------"

# Check Python
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    echo -e "${GREEN}✓${NC} Python 3 found: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Check pip
if command_exists pip3; then
    echo -e "${GREEN}✓${NC} pip3 found"
else
    echo -e "${RED}✗${NC} pip3 not found. Please install python3-pip."
    exit 1
fi

# Check Ollama
if command_exists ollama; then
    echo -e "${GREEN}✓${NC} Ollama found"
else
    echo -e "${YELLOW}!${NC} Ollama not found. Installing..."
    curl -fsSL https://ollama.ai/install.sh | sh
fi

# Check Piper
if command_exists piper; then
    echo -e "${GREEN}✓${NC} Piper TTS found"
else
    echo -e "${YELLOW}!${NC} Piper TTS not found."
    echo "  Please install Piper manually from: https://github.com/rhasspy/piper"
    echo "  Or run: wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz"
fi

echo ""
echo "Step 2: Setting up Python environment..."
echo "----------------------------------------"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
else
    echo -e "${GREEN}✓${NC} Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install requirements
echo "Installing Python dependencies (this may take a while)..."
pip install -r requirements.txt --quiet
echo -e "${GREEN}✓${NC} Python dependencies installed"

echo ""
echo "Step 3: Downloading AI models..."
echo "--------------------------------"

# Create model directory
mkdir -p assets/models

# Check if Piper model exists
if [ ! -f "assets/models/en_US-lessac-medium.onnx" ]; then
    echo "Downloading Piper voice model (~50MB)..."
    cd assets/models
    wget -q https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
    wget -q https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
    cd ../..
    echo -e "${GREEN}✓${NC} Piper voice model downloaded"
else
    echo -e "${GREEN}✓${NC} Piper voice model already exists"
fi

# Check Ollama models
echo "Checking Ollama models..."
if ! ollama list | grep -q "llama3"; then
    echo "Pulling llama3 model (this may take a while - ~4GB)..."
    ollama pull llama3
    echo -e "${GREEN}✓${NC} llama3 model downloaded"
else
    echo -e "${GREEN}✓${NC} llama3 model already exists"
fi

if ! ollama list | grep -q "llava"; then
    echo "Pulling llava model (this may take a while - ~4GB)..."
    ollama pull llava
    echo -e "${GREEN}✓${NC} llava model downloaded"
else
    echo -e "${GREEN}✓${NC} llava model already exists"
fi

echo ""
echo "Step 4: Configuration..."
echo "------------------------"

# Create config if it doesn't exist
if [ ! -f "config.json" ]; then
    echo "Creating configuration file from template..."
    cp config.template.json config.json
    echo -e "${GREEN}✓${NC} config.json created"
    echo ""
    echo -e "${YELLOW}IMPORTANT:${NC} Please edit config.json and add your:"
    echo "  - Name and location"
    echo "  - OpenWeatherMap API key (get free at: https://openweathermap.org/api)"
    echo "  - Adjust microphone settings if needed"
    echo ""
    read -p "Press Enter to continue after editing config.json, or press Enter to skip for now..."
else
    echo -e "${GREEN}✓${NC} config.json already exists"
fi

echo ""
echo "Step 5: Testing installation..."
echo "-------------------------------"

# Test imports
echo "Testing Python modules..."
python3 -c "import whisper; print('✓ Whisper')"
python3 -c "import cv2; print('✓ OpenCV')"
python3 -c "import pytesseract; print('✓ Tesseract')"
python3 -c "import pyautogui; print('✓ PyAutoGUI')"

# Test Ollama
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Ollama is running"
else
    echo -e "${YELLOW}!${NC} Ollama is not running. Starting..."
    ollama serve > /dev/null 2>&1 &
    sleep 2
fi

echo ""
echo "=========================================="
echo -e "${GREEN}Setup complete! 🎉${NC}"
echo "=========================================="
echo ""
echo "To start Yui, run:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""
echo "Or simply run: ./run.sh"
echo ""
echo "For detailed usage instructions, see README.md"
echo ""
