# 🌸 Yui Installation Guide 🌸

This guide will help you set up Yui, your cheerful AI companion, step by step.

## 📋 Prerequisites

### System Requirements
- **Operating System**: Windows 10+, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python**: 3.8 or higher
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 10GB free space for models and data
- **Microphone**: For voice interaction
- **Webcam**: Optional, for facial emotion recognition
- **Internet**: Required for initial setup and some features

### Required Software

1. **Python 3.8+**
   - Download from [python.org](https://python.org)
   - Ensure `pip` is installed

2. **Git**
   - Download from [git-scm.com](https://git-scm.com)

## 🚀 Step-by-Step Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/yui-ai-companion.git
cd yui-ai-companion
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv yui-env

# Activate it
# On Windows:
yui-env\Scripts\activate
# On macOS/Linux:
source yui-env/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Ollama (for LLM)

#### Windows
1. Download Ollama from [ollama.ai](https://ollama.ai)
2. Run the installer
3. Open Command Prompt and run:
```bash
ollama pull llama3
```

#### macOS
```bash
# Install via Homebrew
brew install ollama

# Or download from ollama.ai
# Then pull the model
ollama pull llama3
```

#### Linux
```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull Llama 3 model
ollama pull llama3
```

### Step 5: Install Piper TTS

#### Option 1: Pre-built Binaries (Recommended)
1. Download Piper from [GitHub releases](https://github.com/rhasspy/piper/releases)
2. Extract to a directory in your PATH
3. Download a voice model:
   ```bash
   # Create voice directory
   mkdir -p assets/voices
   
   # Download English voice (example)
   wget -O assets/voices/en_US-lessac-medium.onnx \
     https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
   ```

#### Option 2: Build from Source
```bash
git clone https://github.com/rhasspy/piper.git
cd piper
# Follow build instructions in their README
```

### Step 6: Install Tesseract OCR

#### Windows
1. Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)
2. Install and add to PATH
3. Set environment variable: `TESSDATA_PREFIX=C:\Program Files\Tesseract-OCR\tessdata`

#### macOS
```bash
brew install tesseract
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-eng
```

### Step 7: Configure Yui

1. **Copy configuration template:**
   ```bash
   cp config.template.json config.json
   ```

2. **Edit config.json:**
   ```json
   {
     "user": {
       "name": "YourName",
       "location": "Your City, Country",
       "preferred_address": ["master", "sir", "YourName"]
     },
     "api_keys": {
       "openweather_api_key": "get_from_openweathermap.org",
       "spotify_client_id": "optional_for_music",
       "spotify_client_secret": "optional_for_music"
     }
   }
   ```

3. **Get API Keys (Optional but Recommended):**
   - **Weather**: Sign up at [OpenWeatherMap](https://openweathermap.org/api)
   - **Spotify**: Create app at [Spotify Developer](https://developer.spotify.com/)

### Step 8: Test Installation

```bash
# Start Ollama service (if not running)
ollama serve

# In another terminal, test Yui
python main.py
```

## 🔧 Platform-Specific Setup

### Windows Additional Steps

1. **Install Visual C++ Redistributables** (for some Python packages)
2. **Windows Defender**: Add yui folder to exclusions for better performance
3. **Microphone Permissions**: Ensure Python has microphone access

### macOS Additional Steps

1. **Xcode Command Line Tools**:
   ```bash
   xcode-select --install
   ```

2. **Permissions**: Grant microphone and camera access to Terminal/Python

### Linux Additional Steps

1. **Audio Dependencies**:
   ```bash
   sudo apt install portaudio19-dev python3-pyaudio
   sudo apt install alsa-utils pulseaudio
   ```

2. **Camera Dependencies**:
   ```bash
   sudo apt install v4l-utils
   ```

## 🎯 Verification

### Test Each Component

1. **Test Ollama**:
   ```bash
   curl http://localhost:11434/api/tags
   ```

2. **Test Piper TTS**:
   ```bash
   echo "Hello, this is a test" | piper --model assets/voices/en_US-lessac-medium.onnx --output_file test.wav
   ```

3. **Test Tesseract**:
   ```bash
   tesseract --version
   ```

4. **Test Python Dependencies**:
   ```bash
   python -c "import whisper, cv2, pyaudio, pygame; print('All imports successful!')"
   ```

## 🐛 Common Issues & Solutions

### Issue: "ModuleNotFoundError"
**Solution**: Ensure virtual environment is activated and all dependencies installed:
```bash
pip install -r requirements.txt
```

### Issue: Ollama connection failed
**Solution**: 
1. Check if Ollama is running: `ollama serve`
2. Verify model is installed: `ollama list`
3. Test connection: `curl http://localhost:11434/api/tags`

### Issue: No audio output
**Solution**:
1. Check audio devices: `python -c "import pygame; pygame.mixer.init(); print('Audio OK')"`
2. Verify Piper installation and voice model path
3. Check system audio settings

### Issue: Microphone not working
**Solution**:
1. Test microphone: `python -c "import pyaudio; p=pyaudio.PyAudio(); print('Mic OK')"`
2. Check system permissions
3. Verify correct microphone device in config

### Issue: Webcam not detected
**Solution**:
1. Test camera: `python -c "import cv2; cap=cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"`
2. Check camera permissions
3. Try different device indices (0, 1, 2...)

### Issue: OCR not working
**Solution**:
1. Verify Tesseract installation: `tesseract --version`
2. Check TESSDATA_PREFIX environment variable
3. Install language packs if needed

## 🔄 Updates

To update Yui:

```bash
git pull origin main
pip install -r requirements.txt --upgrade
```

## 🆘 Getting Help

If you encounter issues:

1. **Check the logs**: Look at `yui.log` for error messages
2. **GitHub Issues**: [Report bugs](https://github.com/yourusername/yui-ai-companion/issues)
3. **Discord Community**: [Join our Discord](https://discord.gg/yui-companion)
4. **Documentation**: [Wiki](https://github.com/yourusername/yui-ai-companion/wiki)

## 🎉 Success!

Once everything is installed, you should be able to:

1. Say "Hey Yui" and get a response
2. Ask about the weather
3. Control your system with voice commands
4. Have natural conversations

Welcome to your new AI companion! Yui is excited to meet you! 🌸