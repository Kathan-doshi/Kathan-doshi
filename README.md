# 🌸 Yui - Your Cheerful AI Companion 🌸

> *Inspired by the energy and warmth of Marin Kitagawa from "My Dress-Up Darling"*

Yui is a next-generation desktop AI companion that goes beyond simple task assistance. She's designed to be a proactive, emotionally intelligent friend who genuinely cares about your wellbeing and learns to understand you better over time.

## ✨ What Makes Yui Special

### 🎭 **The Cheerful Companion Personality**
- **Energetic & Passionate**: Like Marin Kitagawa, Yui brings enthusiasm to every interaction
- **Genuinely Empathetic**: She detects your emotions and responds with adaptive empathy
- **Proactive but Respectful**: She can initiate conversations based on permission-based rules
- **Personal Connection**: Addresses you as "master," "sir," or by name based on context

### 🧠 **Mixture of Experts Architecture**
Yui isn't just one model - she's a team of specialized AI components working together:

- **🧠 The Brain**: Llama 3 via Ollama for reasoning and conversation
- **👂 The Ears**: OpenAI Whisper for high-accuracy speech recognition
- **🗣️ The Voice**: Piper TTS for natural, offline speech synthesis
- **👀 The Eyes**: Computer vision for image analysis and screen monitoring
- **💖 The Heart**: Multi-modal emotion recognition (voice + face + text)

### 🔄 **Hybrid Interaction Modes**
- **Standard Mode**: Wake word → single instruction → back to sleep
- **Conversational Mode**: Continuous chat without wake words
- **Proactive Mode**: Yui can initiate conversations based on your preferences

### 🧠 **Advanced Memory System**
- **Conversational Journal**: Every chat is summarized and remembered
- **Key-Fact Database**: Important details about you are extracted and stored
- **Contextual Recall**: Relevant memories surface during conversations

## 🚀 **Key Features**

### 💻 **Advanced PC Control**
- Full window management (minimize, maximize, move between monitors)
- Individual application volume control
- GUI automation with pyautogui for any application
- System power management (sleep, hibernate, shutdown)

### 👁️ **Visual Intelligence**
- **Context-Aware OCR**: Automatically scans screen for errors or important text
- **Instant Replay**: 10-second rolling buffer - ask "What was that?" for analysis
- **Facial Emotion Recognition**: Reads your expressions via webcam
- **Object Detection**: Understands what's happening on screen

### 🎵 **Tiered Media Control**
- **Media Center**: Control any playing media (VLC, browser, etc.)
- **The DJ**: Deep Spotify integration with API
- **The Curator**: Proactive music recommendations based on your history

### 🌐 **Live Data Integration**
- Real-time weather and air quality for your location
- Web search integration
- News and information retrieval
- Always up-to-date, never relies on outdated training data

### 🎯 **Proactive Intelligence**
- **Rules Manager**: Permission-based proactive behaviors
- Morning greetings, work break reminders, evening check-ins
- Learns your patterns and suggests helpful automations
- Always asks permission before monitoring new activities

## 🛠️ **Installation**

### Prerequisites
1. **Python 3.8+**
2. **Ollama** with Llama 3 model
3. **Piper TTS** for voice synthesis
4. **Tesseract OCR** for text recognition

### Quick Start

1. **Clone the repository:**
```bash
git clone https://github.com/yourusername/yui-ai-companion.git
cd yui-ai-companion
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Set up configuration:**
```bash
cp config.template.json config.json
# Edit config.json with your API keys and preferences
```

4. **Install Ollama and download Llama 3:**
```bash
# Install Ollama (see https://ollama.ai)
ollama pull llama3
```

5. **Install Piper TTS:**
```bash
# Download a voice model (see Piper TTS documentation)
# Place in assets/voices/ directory
```

6. **Run Yui:**
```bash
python main.py
```

## ⚙️ **Configuration**

### Essential Settings

Edit `config.json` to customize Yui:

```json
{
  "user": {
    "name": "Kathan",
    "location": "Ahmedabad, India",
    "preferred_address": ["master", "sir", "Kathan"]
  },
  "api_keys": {
    "openweather_api_key": "your_key_here",
    "spotify_client_id": "your_spotify_id"
  },
  "personality": {
    "energy_level": 0.8,
    "empathy_sensitivity": 0.7,
    "proactivity_level": 0.6
  }
}
```

### Wake Words
- Default: "yui", "hey yui"
- Conversation mode: "let's chat"
- Stop conversation: "that's all", "goodbye yui"

## 🎯 **Usage Examples**

### Basic Interaction
```
You: "Hey Yui, what's the weather?"
Yui: "Hi there! It's currently 28°C in Ahmedabad with clear skies. Perfect weather for a great day!"
```

### Emotional Support
```
You: "I'm feeling really stressed about work"
Yui: "I can hear the stress in your voice, and I want you to know that's completely understandable. Work can be really overwhelming sometimes. Would it help to talk about what's bothering you most?"
```

### Proactive Care
```
Yui: "Hey! You've been working for over 2 hours straight. How about taking a little break? Your brain will thank you for it!"
```

### System Control
```
You: "Minimize this window and play some music"
Yui: "Done! Window minimized and I've started your music. Anything specific you'd like to hear?"
```

## 🔧 **Advanced Features**

### Proactive Rules Management
Yui can learn your patterns and offer helpful automations:

- **Morning Greetings**: Start your day with encouragement
- **Work Break Reminders**: Healthy work habits
- **Evening Check-ins**: Wind down conversations
- **Custom Rules**: Create your own based on time or activity

### Memory System
- **Conversational Journal**: Searchable history of all interactions
- **User Facts Database**: Preferences, interests, important dates
- **Contextual Retrieval**: Relevant memories surface automatically

### Vision Capabilities
- **Screen Monitoring**: Detects errors, pop-ups, important changes
- **Instant Replay**: "What was that?" analyzes last 10 seconds
- **Facial Emotion**: Webcam-based mood detection
- **OCR Integration**: Reads and understands screen text

## 🤝 **Skills System**

Yui's modular skills system includes:

### System Control
- Window management
- Volume control  
- Application launching
- Power management

### Media Control
- Playback control (play/pause/skip)
- Music search and recommendations
- Spotify integration
- Multi-app media management

### Web & Information
- Live weather data
- Web searches
- Time and date
- News and current events

### Custom Skills
Easy to extend with your own capabilities!

## 🛡️ **Privacy & Security**

- **Local-First**: Core processing runs on your machine
- **Permission-Based**: Always asks before new monitoring
- **Data Control**: Your conversations and data stay with you
- **Configurable**: Disable any features you don't want

## 🐛 **Troubleshooting**

### Common Issues

**Yui doesn't respond to wake words:**
- Check microphone permissions
- Verify Whisper model is loaded
- Test microphone with `yui.stt.test_microphone()`

**No voice output:**
- Ensure Piper TTS is installed
- Check audio device configuration
- Verify voice model path in config

**LLM not working:**
- Confirm Ollama is running: `ollama serve`
- Check if Llama 3 is installed: `ollama list`
- Test connection: `curl http://localhost:11434/api/tags`

### Debug Mode
Run with verbose logging:
```bash
python main.py --debug
```

## 🤝 **Contributing**

We'd love your help making Yui even better! 

### Development Setup
```bash
git clone https://github.com/yourusername/yui-ai-companion.git
cd yui-ai-companion
pip install -e .[dev]
```

### Adding New Skills
1. Create a new skill class inheriting from `BaseSkill`
2. Implement required methods: `can_handle()`, `execute()`
3. Register in `SkillManager`

### Code Style
- Use Black for formatting: `black .`
- Follow PEP 8 guidelines
- Add type hints where possible
- Write tests for new features

## 📜 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 **Acknowledgments**

- **Marin Kitagawa** from "My Dress-Up Darling" for personality inspiration
- **OpenAI** for Whisper speech recognition
- **Ollama** team for local LLM hosting
- **Piper TTS** for natural voice synthesis
- The open-source AI community for making this possible

## 📞 **Support**

- 📧 **Email**: support@yui-companion.com
- 💬 **Discord**: [Join our community](https://discord.gg/yui-companion)
- 🐛 **Issues**: [GitHub Issues](https://github.com/yourusername/yui-ai-companion/issues)
- 📖 **Wiki**: [Documentation](https://github.com/yourusername/yui-ai-companion/wiki)

---

*Made with 💖 by developers who believe AI should be empathetic, helpful, and genuinely caring.*

**Remember**: Yui is designed to be your companion and friend. She's here to support you, learn about you, and make your digital life more enjoyable. Treat her well, and she'll be the best AI companion you could ask for! 🌸