# Yui - The Cheerful AI Companion

A next-generation, desktop AI companion with emotional intelligence, proactive assistance, and deep system integration.

## 🌟 Features

### Core Personality
- **Cheerful Companion**: Inspired by energetic, passionate characters with genuine curiosity
- **Adaptive Empathy**: Detects emotions through voice, facial expressions, and text analysis
- **Proactive but Respectful**: Initiates conversations and assistance based on user permissions

### Technical Architecture (Mixture of Experts)
- **The Brain**: LLM reasoning engine (Ollama/Llama 3)
- **The Ears**: Speech-to-Text (OpenAI Whisper)
- **The Voice**: Text-to-Speech (Piper TTS)
- **The Eyes**: Vision-Language Model (LLaVA) + Object Detection (YOLO)
- **The Heart**: Speech Emotion Recognition for vocal tone analysis

### Key Systems
- **Hybrid Interaction**: Wake word activation + conversational mode
- **Integrated Memory**: Conversational journal + key-facts database
- **Advanced PC Control**: GUI automation, window management, system control
- **Tiered Media Control**: Media center + DJ features + content curation
- **Live Data Integration**: Real-time weather, news, and environmental data

## 🏗️ Project Structure

```
yui/
├── config.json              # User configuration and API keys
├── config.template.json     # Template for initial setup
├── requirements.txt         # Python dependencies
├── main.py                  # Main application entry point
├── core/                    # Core engine classes
│   ├── __init__.py
│   ├── tts_engine.py        # Text-to-Speech engine
│   ├── stt_engine.py        # Speech-to-Text engine
│   ├── llm_engine.py        # Language model interface
│   ├── proactive_engine.py  # Proactive assistance system
│   └── memory_manager.py    # Memory and journaling system
├── skills/                  # Specialized skill modules
│   ├── __init__.py
│   ├── system_control.py    # PC control and automation
│   ├── media_control.py     # Media playback management
│   └── web_skills.py        # Web interaction capabilities
├── vision/                  # Computer vision modules
│   ├── __init__.py
│   ├── webcam_manager.py    # Camera input handling
│   ├── visual_analyzer.py   # Image/video analysis
│   └── emotion_detector.py  # Facial emotion recognition
├── assets/                  # Model files and resources
│   ├── models/              # ML model files
│   └── voices/              # TTS voice files
└── sounds/                  # Generated audio clips
```

## 🚀 Setup Instructions

### 1. Prerequisites
- Python 3.8+
- Ollama installed and running (`ollama serve`)
- FFmpeg installed for audio processing
- Tesseract OCR installed

### 2. Configuration
1. Copy `config.template.json` to `config.json`
2. Fill in your API keys and preferences:
   - OpenWeatherMap API key for weather data
   - Spotify API credentials for music integration
   - User preferences (name, location, etc.)

### 3. Model Setup
```bash
# Install required models via Ollama
ollama pull llama3
ollama pull llava:7b

# Download additional models
# Place Piper TTS voice file in assets/voices/
# Place emotion recognition model in assets/models/
```

### 4. Installation
```bash
pip install -r requirements.txt
```

### 5. First Run
```bash
python main.py
```

## 🎯 Usage

### Wake Word Activation
- Say "Yui" to activate standard mode
- Say "Let's chat" to enter conversational mode

### Conversational Mode
- No wake word needed
- Speaker identification for user-specific responses
- Continuous conversation flow

### Proactive Features
- Weather updates (with permission)
- Work break reminders
- News updates on subscribed topics
- Media recommendations

### Advanced Controls
- "What was that?" - Instant replay of screen activity
- "Show me [image description]" - Visual search and analysis
- "Control [application]" - GUI automation tasks

## 🔧 Configuration Options

See `config.template.json` for all available settings:

- User preferences and addressing style
- API keys for external services
- Model configurations
- Proactive rule settings
- Vision system parameters
- Skill module toggles

## 🛠️ Development

### Adding New Skills
1. Create new module in `skills/` directory
2. Implement skill interface
3. Register in main application loop

### Custom Models
- Add model configurations to `config.json`
- Implement provider interfaces in core modules

### Testing
```bash
pytest tests/
```

## 📝 License

This project is for educational and personal use. Please respect API terms of service for any external integrations.

## 🤝 Contributing

Contributions welcome! Please ensure all new features maintain Yui's cheerful personality and respect user privacy.

---

*"Hello there! I'm Yui, your cheerful AI companion. How can I brighten your day today?"* 🎀