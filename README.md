# 🌸 Yui - Next-Generation AI Companion

<div align="center">

**A proactive, emotionally intelligent desktop AI companion with deep system integration**

*Inspired by Marin Kitagawa - cheerful, empathetic, and genuinely curious*

</div>

## 🎯 Overview

Yui is not just a task-based assistant—she's a true AI companion designed to:

- 🎭 **Understand your emotions** through voice tone, facial expressions, and text sentiment
- 💭 **Remember conversations** and learn your preferences over time
- ⚡ **Proactively help** with permission-based rules you can manage conversationally
- 🖥️ **Control your PC** with advanced automation capabilities
- 👁️ **See and understand** your screen and webcam feed
- 🎵 **Manage your media** across multiple platforms
- 🌐 **Fetch live data** from the internet (weather, news, etc.)

## 🏗️ Architecture

Yui uses a "Mixture of Experts" approach, orchestrating multiple specialized AI models:

- **The Brain** 🧠: LLaMA 3 (via Ollama) for reasoning and personality
- **The Ears** 👂: Whisper for high-accuracy speech-to-text
- **The Voice** 🗣️: Piper TTS for natural-sounding speech
- **The Eyes** 👁️: LLaVA for vision understanding + YOLO for object detection
- **The Heart** ❤️: Custom emotion recognition fusing multiple signals

## 📁 Project Structure

```
yui/
├── main.py                 # Main application entry point
├── config.template.json    # Configuration template
├── requirements.txt        # Python dependencies
│
├── core/                   # Core engine modules
│   ├── config_manager.py   # Configuration management
│   ├── tts_engine.py       # Text-to-Speech (Piper)
│   ├── stt_engine.py       # Speech-to-Text (Whisper)
│   ├── llm_engine.py       # LLM interface (Ollama)
│   ├── emotion_engine.py   # Hybrid emotion recognition
│   ├── memory_engine.py    # Memory systems
│   └── proactive_engine.py # Proactive behavior manager
│
├── skills/                 # Capability modules
│   ├── system_control.py   # PC control & automation
│   ├── media_control.py    # Media management
│   └── web_skills.py       # Live data integration
│
├── vision/                 # Vision capabilities
│   ├── webcam_manager.py   # Webcam & facial analysis
│   ├── screen_analyzer.py  # OCR & screen recording
│   └── visual_recognition.py # Object detection & VLM
│
├── assets/                 # Model files & resources
├── sounds/                 # Generated TTS sounds
└── data/
    └── memory/             # Conversation journal & facts
```

## 🚀 Setup & Installation

### 1. System Dependencies

**Linux (Ubuntu/Debian):**
```bash
# Install system packages
sudo apt update
sudo apt install -y \
    python3-pip \
    python3-dev \
    portaudio19-dev \
    tesseract-ocr \
    wmctrl \
    xdotool \
    playerctl \
    ffmpeg

# Install Piper TTS
wget https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz
tar xzf piper_amd64.tar.gz
sudo mv piper/piper /usr/local/bin/

# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Pull required models
ollama pull llama3
ollama pull llava
```

### 2. Python Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt

# Download Piper voice model
mkdir -p assets/models
cd assets/models
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
wget https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json
cd ../..
```

### 3. Configuration

```bash
# Copy template configuration
cp config.template.json config.json

# Edit with your settings
nano config.json
```

**Important configurations:**
- Add your OpenWeatherMap API key for weather features
- Add Spotify credentials for music integration
- Adjust audio settings (microphone index, energy threshold)
- Customize wake word and conversation triggers

### 4. Run Yui

```bash
python main.py
```

## 🎮 Usage

### Standard Mode

1. Say the wake word: **"Hey Yui"**
2. Give your command when she responds
3. She completes the task and goes back to sleep

### Conversation Mode

1. Say: **"Let's chat"**
2. Have a natural conversation (no wake word needed!)
3. Say: **"That's all"** to exit conversation mode

### Example Commands

```
"Hey Yui, what's the weather like?"
"Hey Yui, play some music"
"Hey Yui, take a screenshot"
"Hey Yui, what was that pop-up I just saw?"
"Hey Yui, remember that I prefer dark theme"
"Let's chat" → (enters conversation mode)
```

## 🎭 Key Features

### 1. Adaptive Empathy

Yui detects your emotional state by fusing:
- **Vocal tone** (pitch, energy, speaking rate)
- **Facial expression** (from webcam)
- **Word sentiment** (from what you say)

When she detects negative emotions, she prioritizes being a supportive **listener** before trying to solve problems.

### 2. Integrated Memory

- **Conversational Journal**: Summaries of every conversation
- **Key-Fact Database**: Permanent facts about your preferences, habits, and personal info
- Facts are automatically extracted and conversationally accessible

### 3. Proactive Rules Manager

Yui can suggest proactive behaviors, but **always asks permission first**:

```
Yui: "I noticed you've been working for over 2 hours. Would you like me 
      to remind you to take breaks in the future?"

You: "Yes, that would be helpful"

Yui: "Great! I'll remind you every 90 minutes. You can disable this 
      anytime by saying 'disable break reminders'"
```

Manage rules conversationally:
- "Show my rules"
- "Disable [rule name]"
- "Delete [rule name]"

### 4. Advanced PC Control

- **Window management**: Minimize, maximize, move between monitors
- **Application control**: Launch, close, check if running
- **Volume control**: System-wide and per-application
- **GUI Automation**: Can interact with any application's UI
- **Power management**: Shutdown, restart, sleep

### 5. Instant Replay

A rolling 10-second screen buffer captures everything on your screen:

```
"Hey Yui, what was that error message?"
"Hey Yui, did you see that notification?"
```

Yui analyzes the buffered video to find and report what happened.

### 6. Tiered Media Control

1. **Media Center**: Universal control (VLC, browser, etc.)
2. **The DJ**: Deep Spotify integration with search and recommendations
3. **The Curator**: Proactive recommendations based on your listening history

### 7. Live Data Integration

Yui doesn't rely on outdated LLM knowledge. She fetches:
- Real-time weather and air quality
- Current time and date
- News headlines (when configured)
- And more...

## 🔧 Customization

### Personality Tuning

Edit the system prompt in `core/llm_engine.py` to adjust Yui's personality, speaking style, and behavior patterns.

### Adding New Skills

Create a new module in the `skills/` directory:

```python
# skills/my_custom_skill.py

class MyCustomSkill:
    def __init__(self, config_manager):
        self.config = config_manager
    
    def do_something(self):
        # Your implementation
        pass
```

Then integrate it in `main.py`.

### Emotion Recognition

For better emotion recognition:

1. Install a pre-trained SER model in `core/emotion_engine.py`
2. Use models like:
   - wav2vec2-emotion
   - Speech Emotion Recognition (SER) from Hugging Face
   - Train your own on RAVDESS or CREMA-D datasets

### Vision Enhancement

For improved facial expression recognition:

1. Install DeepFace or FER library
2. Update `vision/webcam_manager.py` to use the model
3. Or train a custom facial expression classifier

## 📊 API Keys & Credentials

Required API keys (add to `config.json`):

- **OpenWeatherMap** (free): For weather and air quality
  - Get at: https://openweathermap.org/api

Optional API keys:

- **Spotify**: For music integration
  - Get at: https://developer.spotify.com/dashboard
- **News API**: For news headlines
  - Get at: https://newsapi.org/

## 🐛 Troubleshooting

### Whisper/PyAudio Issues
```bash
# Install PortAudio development files
sudo apt install portaudio19-dev

# Reinstall PyAudio
pip uninstall pyaudio
pip install pyaudio
```

### Piper TTS Not Found
```bash
# Check if Piper is in PATH
which piper

# If not found, add to PATH or specify full path in config.json
```

### Ollama Connection Error
```bash
# Start Ollama service
ollama serve

# Verify models are installed
ollama list
```

### Microphone Not Working
```bash
# List audio devices
python -c "import pyaudio; pa = pyaudio.PyAudio(); [print(f'{i}: {pa.get_device_info_by_index(i)[\"name\"]}') for i in range(pa.get_device_count())]"

# Update microphone_index in config.json with correct device
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Better emotion recognition models
- Additional skills and integrations
- Multi-language support
- Mobile companion app
- Voice customization
- And much more!

## 📜 License

This project is open source and available for educational and personal use.

## 🙏 Acknowledgments

- Inspired by Marin Kitagawa from "My Dress-Up Darling"
- Built with amazing open-source projects:
  - OpenAI Whisper
  - Ollama & LLaMA
  - Piper TTS
  - And many more!

---

<div align="center">

**Made with ❤️ for creating meaningful human-AI companionship**

*"The best AI companion is one that truly cares"*

</div>
