# 🚀 Complete Setup Guide for Yui

This guide will walk you through setting up Yui from scratch on a Linux system (Ubuntu/Debian).

## Prerequisites

- Ubuntu 20.04+ or Debian 11+ (or similar Linux distribution)
- Python 3.8 or higher
- At least 8GB RAM (16GB recommended)
- 10GB free disk space for models
- Microphone and webcam (optional but recommended)
- Internet connection

## Step-by-Step Installation

### Step 1: Update System

```bash
sudo apt update && sudo apt upgrade -y
```

### Step 2: Install System Dependencies

```bash
# Core development tools
sudo apt install -y \
    build-essential \
    python3-pip \
    python3-dev \
    python3-venv \
    git

# Audio dependencies
sudo apt install -y \
    portaudio19-dev \
    ffmpeg \
    alsa-utils \
    pulseaudio

# Vision dependencies
sudo apt install -y \
    tesseract-ocr \
    tesseract-ocr-eng \
    libopencv-dev \
    python3-opencv

# System control dependencies
sudo apt install -y \
    wmctrl \
    xdotool \
    playerctl \
    scrot

# Optional: GUI tools
sudo apt install -y \
    sox \
    libsox-fmt-all
```

### Step 3: Install Ollama

Ollama provides the LLM backend for Yui's brain.

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama service
ollama serve &

# Pull required models (this may take a while - ~4GB each)
ollama pull llama3
ollama pull llava

# Verify installation
ollama list
```

### Step 4: Install Piper TTS

Piper provides Yui's voice.

```bash
# Download Piper
cd /tmp
wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz

# Extract and install
tar xzf piper_amd64.tar.gz
sudo mv piper/piper /usr/local/bin/
sudo chmod +x /usr/local/bin/piper

# Verify installation
piper --version
```

### Step 5: Clone and Setup Yui

```bash
# Navigate to your projects directory
cd ~/projects  # or wherever you want to install Yui

# If you have the code in a git repo, clone it
# git clone <your-repo-url>
# cd yui

# Create Python virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install Python dependencies
pip install -r requirements.txt
```

### Step 6: Download AI Models

```bash
# Create model directories
mkdir -p assets/models

# Download Piper voice model
cd assets/models

# Download Lessac medium voice (female, American English)
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

# Return to project root
cd ../..

# Optional: Download YOLO model for object detection
# This will be auto-downloaded on first use, but you can pre-download:
# pip install ultralytics
# python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

### Step 7: Configure Yui

```bash
# Copy configuration template
cp config.template.json config.json

# Edit configuration
nano config.json  # or use your preferred editor
```

**Important settings to configure:**

1. **User Information**:
   ```json
   "user": {
     "name": "YourName",
     "location": "Your City, Country",
     "timezone": "Your/Timezone"
   }
   ```

2. **API Keys** (optional but recommended):
   ```json
   "api_keys": {
     "openweathermap": "your_api_key_here"
   }
   ```

3. **Audio Settings**:
   - Find your microphone index:
   ```bash
   python -c "import pyaudio; pa = pyaudio.PyAudio(); [print(f'{i}: {pa.get_device_info_by_index(i)[\"name\"]}') for i in range(pa.get_device_count())]"
   ```
   - Update `audio.microphone_index` in config.json

4. **Wake Word** (customize if desired):
   ```json
   "audio": {
     "wake_word": "hey yui",
     "conversation_trigger": "let's chat"
   }
   ```

### Step 8: Get API Keys (Optional)

#### OpenWeatherMap (Free - Recommended)

1. Go to https://openweathermap.org/api
2. Sign up for a free account
3. Generate an API key
4. Add to `config.json` under `api_keys.openweathermap`

#### Spotify (Optional)

1. Go to https://developer.spotify.com/dashboard
2. Create an app
3. Copy Client ID and Client Secret
4. Add to `config.json` under `api_keys`

### Step 9: Test Installation

```bash
# Activate virtual environment (if not already active)
source venv/bin/activate

# Test individual components
python -c "import whisper; print('Whisper OK')"
python -c "import cv2; print('OpenCV OK')"
python -c "import pytesseract; print('Tesseract OK')"
python -c "import pyautogui; print('PyAutoGUI OK')"

# Test Ollama connection
curl http://localhost:11434/api/tags

# Test Piper
echo "Hello, this is a test" | piper --model assets/models/en_US-lessac-medium.onnx --output_file test.wav
aplay test.wav  # Play test audio
rm test.wav
```

### Step 10: Run Yui!

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run Yui
python main.py
```

## First Run Checklist

When you first run Yui, verify:

- ✅ She greets you with TTS
- ✅ Wake word detection works ("Hey Yui")
- ✅ Speech transcription works (speak a command)
- ✅ She responds appropriately
- ✅ Conversation mode activates ("Let's chat")

## Common Issues & Solutions

### Issue: "No module named 'pyaudio'"

**Solution:**
```bash
sudo apt install portaudio19-dev
pip install --upgrade pyaudio
```

### Issue: "Ollama connection refused"

**Solution:**
```bash
# Start Ollama service
ollama serve &

# Or set it to start automatically
sudo systemctl enable ollama
sudo systemctl start ollama
```

### Issue: "Piper not found"

**Solution:**
```bash
# Check if piper is in PATH
which piper

# If not, either:
# 1. Add to PATH:
export PATH=$PATH:/usr/local/bin

# 2. Or specify full path in config.json:
"models": {
  "piper": {
    "model_path": "/full/path/to/en_US-lessac-medium.onnx"
  }
}
```

### Issue: Microphone not working

**Solution:**
```bash
# Test microphone
arecord -d 3 test.wav
aplay test.wav

# List audio devices
python -c "import pyaudio; pa = pyaudio.PyAudio(); [print(f'{i}: {pa.get_device_info_by_index(i)[\"name\"]}') for i in range(pa.get_device_count())]"

# Update microphone_index in config.json
```

### Issue: "Whisper model loading is slow"

**Solution:**
- First time loading is slow (downloads model)
- Subsequent loads are faster
- Use smaller model for faster loading:
  ```json
  "models": {
    "whisper": {
      "model_size": "tiny"  # or "base" (default), "small", "medium", "large"
    }
  }
  ```

### Issue: High CPU/Memory usage

**Solution:**
- Use smaller models (Whisper: "base" or "tiny")
- Disable screen buffer if not needed
- Adjust vision FPS in config:
  ```json
  "vision": {
    "fps": 1  # Lower FPS = less resource usage
  }
  ```

## Performance Optimization

### For Low-End Systems

```json
{
  "models": {
    "whisper": {
      "model_size": "tiny"
    }
  },
  "vision": {
    "fps": 1,
    "screen_buffer_seconds": 5
  }
}
```

### For High-End Systems

```json
{
  "models": {
    "whisper": {
      "model_size": "medium"
    },
    "ollama": {
      "model": "llama3:70b"  # Larger model for better responses
    }
  },
  "vision": {
    "fps": 5,
    "screen_buffer_seconds": 30
  }
}
```

## Running as a Service (Optional)

To run Yui automatically on system startup:

```bash
# Create systemd service file
sudo nano /etc/systemd/system/yui.service
```

Add:
```ini
[Unit]
Description=Yui AI Companion
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/yui
ExecStart=/path/to/yui/venv/bin/python /path/to/yui/main.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable yui
sudo systemctl start yui

# Check status
sudo systemctl status yui
```

## Next Steps

Once Yui is running:

1. **Test all features**: Try different commands, conversation mode, media control, etc.
2. **Customize personality**: Edit `core/llm_engine.py` to adjust Yui's personality
3. **Add skills**: Create custom skills in the `skills/` directory
4. **Configure proactive rules**: Let Yui learn your patterns and suggest helpful automations
5. **Explore vision features**: Try the instant replay, OCR, and visual recognition

## Getting Help

If you encounter issues:

1. Check the logs/error messages
2. Review this guide and the main README
3. Verify all dependencies are installed
4. Test individual components separately
5. Check the GitHub issues (if available)

---

**Enjoy your new AI companion! 🌸**
