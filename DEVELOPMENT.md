# 🛠️ Yui Development Guide

This guide is for developers who want to extend, customize, or contribute to Yui.

## Project Architecture

Yui follows a modular architecture with clear separation of concerns:

```
┌─────────────────────────────────────────┐
│           main.py (Orchestrator)        │
│  - Manages application lifecycle        │
│  - Coordinates all modules               │
│  - Implements interaction loops          │
└─────────────────────────────────────────┘
                    ↓
        ┌──────────────────────┐
        │   Core Engines       │
        │  - LLM (Brain)       │
        │  - STT (Ears)        │
        │  - TTS (Voice)       │
        │  - Emotion (Heart)   │
        │  - Memory            │
        │  - Proactive         │
        └──────────────────────┘
                    ↓
    ┌───────────────┴───────────────┐
    ↓                               ↓
┌─────────┐                   ┌──────────┐
│ Skills  │                   │  Vision  │
│ - System│                   │ - Webcam │
│ - Media │                   │ - Screen │
│ - Web   │                   │ - Visual │
└─────────┘                   └──────────┘
```

## Adding New Skills

Skills are modular capabilities that Yui can use. Here's how to add a new skill:

### 1. Create the Skill Module

Create a new file in `skills/`:

```python
# skills/my_skill.py

class MySkill:
    """
    Description of what this skill does
    """
    
    def __init__(self, config_manager):
        """
        Initialize the skill with configuration
        
        Args:
            config_manager: ConfigManager instance for accessing config
        """
        self.config = config_manager
    
    def do_something(self, param: str) -> bool:
        """
        Perform the skill's main action
        
        Args:
            param: Description of parameter
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Your implementation here
            result = self._helper_method(param)
            return True
        except Exception as e:
            print(f"Error in MySkill: {e}")
            return False
    
    def _helper_method(self, param: str):
        """Private helper method"""
        pass
```

### 2. Register the Skill

Update `skills/__init__.py`:

```python
from .my_skill import MySkill

__all__ = ['SystemControl', 'MediaControl', 'WebSkills', 'MySkill']
```

### 3. Integrate in Main Application

In `main.py`, add the skill:

```python
# In __init__ method
from skills import MySkill
self.my_skill = MySkill(self.config)

# In _execute_actions method
def _execute_actions(self, text: str, response: str, context: Dict) -> Optional[Dict]:
    text_lower = text.lower()
    
    # Add your skill's trigger
    if "my trigger phrase" in text_lower:
        if self.my_skill.do_something(param):
            return {'response': 'Action completed!'}
```

## Customizing Personality

Yui's personality is defined primarily in the LLM's system prompt.

### Editing the System Prompt

File: `core/llm_engine.py`

```python
def _create_system_prompt(self) -> str:
    """Modify this method to change Yui's personality"""
    
    prompt = f"""You are Yui, an advanced AI companion...
    
    # Add your personality traits here
    CORE PERSONALITY TRAITS:
    - Your custom trait
    - Another trait
    
    SPEAKING STYLE:
    - Your custom speaking style
    """
    return prompt
```

### Adjusting Emotional Responses

File: `core/emotion_engine.py`

The `get_emotional_response_strategy` method defines how Yui responds to different emotions:

```python
def get_emotional_response_strategy(self, emotion: str) -> Dict[str, any]:
    strategies = {
        'custom_emotion': {
            'mode': 'your_mode',
            'priority': 'your_priority',
            'tone': 'your_tone',
            'suggestions': [
                "Your response 1",
                "Your response 2"
            ]
        }
    }
    return strategies.get(emotion, strategies['neutral'])
```

## Improving Emotion Recognition

### Using Better Models

Replace the placeholder methods in `core/emotion_engine.py`:

```python
def _analyze_vocal_tone(self, audio_path: str) -> Dict[str, float]:
    """Replace with real SER model"""
    
    # Example: Using transformers
    from transformers import pipeline
    
    emotion_classifier = pipeline(
        "audio-classification",
        model="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition"
    )
    
    result = emotion_classifier(audio_path)
    # Process and return emotion scores
```

### Facial Expression Recognition

In `vision/webcam_manager.py`:

```python
def _simple_emotion_estimation(self, face_roi: np.ndarray) -> Dict[str, float]:
    """Replace with real facial emotion recognition"""
    
    # Example: Using DeepFace
    from deepface import DeepFace
    
    result = DeepFace.analyze(face_roi, actions=['emotion'], enforce_detection=False)
    return result['emotion']
```

## Adding Vision Capabilities

### Object Detection

Extend `vision/visual_recognition.py`:

```python
def detect_custom_object(self, image: np.ndarray, object_class: str) -> List[Dict]:
    """Detect specific object class"""
    
    all_objects = self.detect_objects(image)
    return [obj for obj in all_objects if obj['class'] == object_class]
```

### Image Analysis

Add custom analysis methods:

```python
def analyze_document(self, image: np.ndarray) -> Dict:
    """Analyze a document image"""
    
    # Extract text
    text = self._extract_text_from_image(image)
    
    # Use LLM to understand document
    from core import LLMEngine
    llm = LLMEngine(self.config)
    
    analysis = llm.chat(f"Analyze this document: {text}")
    
    return {
        'text': text,
        'analysis': analysis
    }
```

## Extending Memory System

### Adding New Fact Categories

In `core/memory_engine.py`:

```python
def _load_facts(self) -> Dict[str, Any]:
    """Add custom categories"""
    return {
        'personal': {},
        'preferences': {},
        'habits': {},
        'custom_category': {},  # Your new category
        # ...
    }
```

### Custom Memory Retrieval

```python
def get_memories_by_topic(self, topic: str) -> List[Dict]:
    """Retrieve memories related to a specific topic"""
    
    relevant_entries = []
    for entry in self.journal:
        if topic.lower() in entry['summary'].lower():
            relevant_entries.append(entry)
    
    return relevant_entries
```

## Creating Proactive Rules

### Define New Rule Types

In `core/proactive_engine.py`:

```python
def _check_custom_trigger(self, rule: ProactiveRule, context: Dict) -> bool:
    """Add your custom trigger logic"""
    
    config = rule.trigger_config
    
    # Your trigger logic here
    if context.get('your_condition'):
        return True
    
    return False
```

### Suggesting Smart Rules

```python
def suggest_rule(self, context: Dict[str, Any]) -> Optional[Dict]:
    """Add intelligent rule suggestions"""
    
    # Analyze patterns and suggest new rules
    if context.get('pattern_detected'):
        return {
            'name': 'Your Rule Name',
            'description': 'What the rule does',
            'trigger_type': 'pattern',
            'trigger_config': {...},
            'action': 'your_action'
        }
```

## Testing

### Unit Testing

Create tests in a `tests/` directory:

```python
# tests/test_emotion_engine.py

import unittest
from core import EmotionEngine, ConfigManager

class TestEmotionEngine(unittest.TestCase):
    
    def setUp(self):
        self.config = ConfigManager()
        self.emotion = EmotionEngine(self.config)
    
    def test_text_sentiment_analysis(self):
        """Test text sentiment analysis"""
        
        result = self.emotion._analyze_text_sentiment("I'm so happy!")
        
        self.assertIn('happy', result)
        self.assertGreater(result['happy'], 0.5)

if __name__ == '__main__':
    unittest.main()
```

### Integration Testing

Test complete workflows:

```python
# tests/test_integration.py

def test_complete_interaction():
    """Test a complete user interaction"""
    
    yui = Yui()
    
    # Simulate user input
    text = "What's the weather?"
    metadata = {'audio_path': 'test.wav'}
    
    # Process command
    yui._process_command(text, metadata)
    
    # Verify response was generated
    assert len(yui.llm.conversation_history) > 0
```

## Performance Optimization

### Model Selection

Choose appropriate model sizes based on your hardware:

```python
# For low-end systems
WHISPER_MODEL = "tiny"    # ~39M params, fast
LLM_MODEL = "llama3:8b"   # Smaller, faster

# For high-end systems
WHISPER_MODEL = "large"   # ~1550M params, most accurate
LLM_MODEL = "llama3:70b"  # Larger, better responses
```

### Caching

Add caching to expensive operations:

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def expensive_operation(param: str) -> str:
    """This result will be cached"""
    # Expensive computation
    return result
```

### Async Operations

Use async for I/O-bound operations:

```python
import asyncio

async def fetch_multiple_apis(self):
    """Fetch from multiple APIs concurrently"""
    
    weather_task = asyncio.create_task(self.get_weather())
    news_task = asyncio.create_task(self.get_news())
    
    weather, news = await asyncio.gather(weather_task, news_task)
    
    return {'weather': weather, 'news': news}
```

## Best Practices

### 1. Error Handling

Always handle errors gracefully:

```python
def risky_operation(self):
    try:
        # Risky operation
        result = self.do_something()
        return result
    except SpecificException as e:
        print(f"Specific error: {e}")
        return default_value
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None
```

### 2. Logging

Use proper logging instead of print:

```python
import logging

logger = logging.getLogger(__name__)

def some_method(self):
    logger.info("Starting operation")
    logger.debug("Debug information")
    logger.error("Error occurred")
```

### 3. Configuration

Keep magic numbers in configuration:

```python
# Bad
if response_time > 5:
    ...

# Good
MAX_RESPONSE_TIME = self.config.get('performance.max_response_time', 5)
if response_time > MAX_RESPONSE_TIME:
    ...
```

### 4. Documentation

Document all public methods:

```python
def complex_method(self, param1: str, param2: int = 10) -> Dict[str, Any]:
    """
    Brief description of what the method does
    
    Args:
        param1: Description of param1
        param2: Description of param2 (default: 10)
    
    Returns:
        Dictionary containing:
            - key1: Description of key1
            - key2: Description of key2
    
    Raises:
        ValueError: When param1 is invalid
        
    Example:
        >>> result = obj.complex_method("test", 20)
        >>> print(result['key1'])
    """
```

## Contributing

### Code Style

Follow PEP 8 guidelines:

```bash
# Install formatting tools
pip install black flake8 mypy

# Format code
black .

# Check style
flake8 .

# Type checking
mypy .
```

### Git Workflow

1. Create a feature branch
2. Make your changes
3. Write tests
4. Update documentation
5. Submit pull request

### Commit Messages

Use clear, descriptive commit messages:

```
feat: Add Spotify playlist creation skill
fix: Resolve memory leak in screen buffer
docs: Update installation guide for macOS
refactor: Simplify emotion fusion logic
test: Add tests for web skills module
```

## Advanced Topics

### Multi-Language Support

To add support for other languages:

1. Update Whisper language setting
2. Add language-specific TTS models
3. Modify prompts for the target language
4. Update emotion keywords for sentiment analysis

### Voice Customization

To use a different voice:

1. Download alternative Piper voice from [Piper Voices](https://github.com/rhasspy/piper/blob/master/VOICES.md)
2. Update `config.json`:
   ```json
   "models": {
     "piper": {
       "model_path": "path/to/new/voice.onnx"
     }
   }
   ```

### Custom Wake Word

To use a custom wake word detection:

1. Integrate a wake word detection library (e.g., Porcupine, Snowboy)
2. Replace the wake word detection in `core/stt_engine.py`
3. Update configuration

## Resources

- [Ollama Documentation](https://github.com/ollama/ollama)
- [Whisper GitHub](https://github.com/openai/whisper)
- [Piper TTS](https://github.com/rhasspy/piper)
- [OpenCV Documentation](https://docs.opencv.org/)
- [PyAutoGUI Documentation](https://pyautogui.readthedocs.io/)

---

Happy coding! 🚀
