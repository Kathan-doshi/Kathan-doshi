#!/usr/bin/env python3
"""
Test script for Yui AI Companion

Tests the basic functionality of all Yui components to ensure
they can be imported and initialized properly.
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test that all modules can be imported"""
    print("🧪 Testing Yui module imports...")

    try:
        # Test core modules
        from core.tts_engine import TTSEngine
        from core.stt_engine import STTEngine
        from core.llm_engine import LLMEngine
        from core.proactive_engine import ProactiveEngine
        from core.memory_manager import MemoryManager
        from core.emotion_core import EmotionalCore
        print("✅ Core modules imported successfully")

        # Test skills modules
        from skills.system_control import SystemControl
        from skills.media_control import MediaControl
        from skills.web_skills import WebSkills
        print("✅ Skills modules imported successfully")

        # Test vision modules
        from vision.webcam_manager import WebcamManager
        from vision.visual_analyzer import VisualAnalyzer
        from vision.emotion_detector import EmotionDetector
        print("✅ Vision modules imported successfully")

        return True

    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("🔧 Testing configuration...")

    try:
        config_path = Path("config.json")
        if not config_path.exists():
            print("⚠️  config.json not found - using template values")
            return True

        import json
        with open(config_path, 'r') as f:
            config = json.load(f)

        # Check required config sections
        required_sections = ["user", "apis", "models", "audio", "system", "vision", "skills"]
        for section in required_sections:
            if section not in config:
                print(f"❌ Missing config section: {section}")
                return False

        print("✅ Configuration loaded successfully")
        return True

    except Exception as e:
        print(f"❌ Config error: {e}")
        return False

def test_dependencies():
    """Test that required dependencies are available"""
    print("📦 Testing dependencies...")

    required_modules = [
        "cv2", "numpy", "PIL", "requests", "json",
        "asyncio", "logging", "os", "sys"
    ]

    missing_modules = []

    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)

    if missing_modules:
        print(f"❌ Missing dependencies: {', '.join(missing_modules)}")
        print("💡 Run: pip install -r requirements.txt")
        return False

    print("✅ All core dependencies available")
    return True

def test_yui_initialization():
    """Test Yui class initialization"""
    print("🚀 Testing Yui initialization...")

    try:
        # Mock config for testing
        test_config = {
            "user": {"name": "TestUser", "location": {"city": "TestCity"}},
            "apis": {"openweathermap": {"api_key": "test"}},
            "models": {
                "llm": {"provider": "ollama", "model": "llama3"},
                "vision": {"provider": "llava", "model": "llava:7b"},
                "emotion_recognition": {"model_path": "test"}
            },
            "audio": {
                "tts": {"provider": "piper", "voice": "test"},
                "stt": {"provider": "whisper", "model": "base"},
                "wake_word": {"model_path": "test"}
            },
            "system": {
                "memory": {
                    "conversational_journal_path": "test.json",
                    "key_facts_path": "test.json"
                },
                "proactive_rules": {}
            },
            "vision": {
                "webcam": {"device_id": 0},
                "screen_capture": {"buffer_seconds": 10}
            },
            "skills": {
                "system_control": {"enabled": True},
                "media_control": {"enabled": True},
                "web_skills": {"enabled": True}
            }
        }

        # Import and initialize core components
        from core.memory_manager import MemoryManager
        from core.emotion_core import EmotionalCore

        memory = MemoryManager(test_config)
        emotion_core = EmotionalCore(test_config)

        print("✅ Yui core components initialized successfully")
        return True

    except Exception as e:
        print(f"❌ Yui initialization error: {e}")
        return False

def main():
    """Run all tests"""
    print("🎀 Yui AI Companion - Test Suite")
    print("=" * 50)

    tests = [
        ("Dependencies", test_dependencies),
        ("Configuration", test_config),
        ("Module Imports", test_imports),
        ("Yui Initialization", test_yui_initialization)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        if test_func():
            passed += 1

    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Yui is ready to run.")
        print("\n🚀 Next steps:")
        print("1. Configure your API keys in config.json")
        print("2. Install required models (Ollama, Piper TTS, etc.)")
        print("3. Run: python main.py")
    else:
        print("⚠️  Some tests failed. Please fix the issues before running Yui.")
        return 1

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)