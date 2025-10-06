#!/usr/bin/env python3
"""
Yui AI Companion Setup Script

Helps users set up and configure Yui with all necessary components.
"""

import os
import sys
import json
import subprocess
import platform
from pathlib import Path

def print_header():
    """Print setup header"""
    print("🎀 Yui AI Companion Setup")
    print("=" * 50)
    print("Welcome to the Yui setup process!")
    print("This script will help you configure and prepare Yui for first use.")

def check_python_version():
    """Check if Python version is compatible"""
    print("\n🔍 Checking Python version...")

    if sys.version_info < (3, 8):
        print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor} detected")
        print("💡 Yui requires Python 3.8 or higher")
        return False

    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} - Compatible")
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("\n📦 Installing Python dependencies...")

    try:
        # Check if requirements.txt exists
        if not Path("requirements.txt").exists():
            print("⚠️  requirements.txt not found")
            return False

        # Install requirements
        print("Running: pip install -r requirements.txt")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)

        if result.returncode == 0:
            print("✅ Dependencies installed successfully")
            return True
        else:
            print(f"❌ Installation failed: {result.stderr}")
            return False

    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def setup_directories():
    """Create necessary directories"""
    print("\n📁 Setting up directories...")

    directories = [
        "data",
        "logs",
        "assets/models",
        "assets/voices",
        "sounds"
    ]

    try:
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print(f"✅ Created directory: {directory}")

        return True

    except Exception as e:
        print(f"❌ Error creating directories: {e}")
        return False

def configure_api_keys():
    """Help user configure API keys"""
    print("\n🔑 API Configuration")
    print("Yui can integrate with various APIs for enhanced functionality.")
    print("You can configure these now or skip and set them up later.")

    config_path = Path("config.json")
    if not config_path.exists():
        print("❌ config.json not found")
        return False

    try:
        with open(config_path, 'r') as f:
            config = json.load(f)

        # Weather API
        print("\n🌤️  OpenWeatherMap API (for weather information)")
        weather_key = input("Enter your OpenWeatherMap API key (or press Enter to skip): ").strip()
        if weather_key:
            config["apis"]["openweathermap"]["api_key"] = weather_key
            print("✅ Weather API key configured")

        # Spotify API
        print("\n🎵 Spotify API (for music control)")
        spotify_id = input("Enter your Spotify Client ID (or press Enter to skip): ").strip()
        if spotify_id:
            config["apis"]["spotify"]["client_id"] = spotify_id

            spotify_secret = input("Enter your Spotify Client Secret: ").strip()
            if spotify_secret:
                config["apis"]["spotify"]["client_secret"] = spotify_secret
                print("✅ Spotify API credentials configured")

        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)

        print("✅ Configuration saved")
        return True

    except Exception as e:
        print(f"❌ Error configuring APIs: {e}")
        return False

def download_models():
    """Guide user through model downloads"""
    print("\n🤖 Model Setup")
    print("Yui uses several AI models for different functions.")

    models_to_download = [
        ("Ollama (LLM)", "ollama pull llama3", "https://ollama.ai"),
        ("Piper TTS Voice", "Download en_US-amy-medium.onnx", "https://github.com/rhasspy/piper"),
        ("Whisper (STT)", "pip install openai-whisper", "https://github.com/openai/whisper"),
    ]

    print("\n📥 Recommended model downloads:")
    for name, command, url in models_to_download:
        print(f"\n🔗 {name}:")
        print(f"   Command: {command}")
        print(f"   More info: {url}")

    print("\n💡 Note: Some models require manual download and placement in assets/ directories")

    input("\nPress Enter when you've set up the models you want to use...")

def setup_camera():
    """Test camera setup"""
    print("\n📷 Camera Setup")

    try:
        import cv2

        # Test camera access
        print("Testing camera access...")
        cap = cv2.VideoCapture(0)

        if cap.isOpened():
            # Get camera properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            print(f"✅ Camera detected: {width}x{height}")

            # Test frame capture
            ret, frame = cap.read()
            if ret:
                print("✅ Camera frame capture successful")
            else:
                print("⚠️  Camera opened but frame capture failed")

            cap.release()
            return True
        else:
            print("⚠️  No camera detected or camera not accessible")
            print("💡 Make sure your camera is connected and not in use by other applications")
            return False

    except ImportError:
        print("⚠️  OpenCV not installed - camera features will be limited")
        return False
    except Exception as e:
        print(f"❌ Camera setup error: {e}")
        return False

def run_tests():
    """Run the test suite"""
    print("\n🧪 Running tests...")

    try:
        result = subprocess.run([sys.executable, "test_yui.py"], capture_output=True, text=True)

        # Print test output
        if result.stdout:
            print(result.stdout)

        if result.returncode == 0:
            print("✅ All tests passed!")
            return True
        else:
            print("❌ Some tests failed")
            print("💡 Check the test output above for details")
            return False

    except Exception as e:
        print(f"❌ Error running tests: {e}")
        return False

def print_final_instructions():
    """Print final setup instructions"""
    print("\n🎉 Yui Setup Complete!")
    print("=" * 50)

    print("\n🚀 To start Yui:")
    print("   python main.py")

    print("\n⚙️  Configuration:")
    print("   • Edit config.json to customize Yui's behavior")
    print("   • Add your API keys for full functionality")
    print("   • Download required models to assets/ directories")

    print("\n🎯 Key Features:")
    print("   • Say 'Yui' to activate standard mode")
    print("   • Say 'Let's chat' to enter conversational mode")
    print("   • Yui will proactively help based on your permissions")

    print("\n📚 For more information:")
    print("   • Read README.md for detailed documentation")
    print("   • Check config.template.json for all configuration options")

    print("\n💖 Enjoy your cheerful AI companion!")
    print("   Yui: 'Hello there! I'm Yui, ready to brighten your day!'")

def main():
    """Main setup process"""
    print_header()

    if not check_python_version():
        print("\n❌ Setup cannot continue due to Python version incompatibility")
        return 1

    steps = [
        ("Install Dependencies", install_dependencies),
        ("Create Directories", setup_directories),
        ("Configure API Keys", configure_api_keys),
        ("Download Models", download_models),
        ("Setup Camera", setup_camera),
        ("Run Tests", run_tests)
    ]

    print("\n📋 Setup Steps:")
    for i, (step_name, _) in enumerate(steps, 1):
        print(f"   {i}. {step_name}")

    print("\n" + "=" * 50)

    # Run setup steps
    for step_name, step_func in steps:
        print(f"\n🔄 Running: {step_name}")
        if not step_func():
            print(f"\n⚠️  {step_name} completed with warnings")
            print("💡 You can continue with setup, but some features may not work")
            if input("Continue with setup? (y/N): ").lower() != 'y':
                print("Setup cancelled by user")
                return 1

    print_final_instructions()
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n👋 Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error during setup: {e}")
        sys.exit(1)