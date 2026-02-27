# SignSpeak ✋

Real-time Sign Language Translation using Computer Vision and Deep Learning

## Overview

SignSpeak is a desktop application that translates American Sign Language (ASL) hand gestures into text and speech in real-time. It uses MediaPipe for hand detection, CNN for gesture recognition, and provides text-to-speech and multi-language translation features.

## Features

- 📹 Real-time hand detection and tracking
- 🤖 CNN-based sign language recognition (A-Z)
- 🔊 Text-to-speech conversion
- 🌐 Multi-language translation (100+ languages)
- 💡 Smart word suggestions
- 🎨 Modern dark-themed UI

## Requirements

- Python 3.10.5 or 3.11
- Webcam
- macOS/Linux/Windows

## Installation

### Quick Start

```bash
chmod +x start.sh
./start.sh
```

### Manual Installation

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python3 signspeak.py
```

## Usage

1. Launch the application
2. Grant camera permissions when prompted
3. Show ASL hand signs (A-Z) to the camera
4. Watch text appear in real-time
5. Use suggestions to correct words
6. Click "Speak" to hear the text
7. Select language and translate

## Project Structure

```
SignSpeak/
├── signspeak.py          # Main application (modern UI)
├── main.py               # Alternative UI version
├── test_features.py      # Feature testing script
├── cnn8grps_rad1_model.h5    # Primary CNN model (13 MB)
├── hand_sign_model.h5        # Hand sign model (7.9 MB)
├── sign_language_model.h5    # Sign language model (19 MB)
├── dataset/              # ASL training images (A-Z)
├── Images/               # UI assets
├── requirements.txt      # Python dependencies
├── start.sh             # Automated setup script
└── PROJECT_STATUS.md    # Detailed project status

```

## Models

- **cnn8grps_rad1_model.h5**: Primary model for gesture classification
- **hand_sign_model.h5**: Hand sign recognition model
- **sign_language_model.h5**: Extended sign language model

## Dependencies

- TensorFlow 2.19.0
- MediaPipe 0.10.21
- OpenCV 4.11.0.86
- Keras 3.9.1
- gTTS 2.5.4
- googletrans 4.0.2
- PyEnchant 3.2.2
- pyttsx3 2.98

## Testing

```bash
python3 test_features.py
```

## Camera Permissions

**macOS**: System Preferences → Security & Privacy → Camera → Allow Terminal/IDE

**Linux**: Ensure user is in `video` group

**Windows**: Grant camera access when prompted

## Performance

- Detection: ~30 FPS
- Latency: <100ms
- Memory: ~500MB RAM
- CPU: 20-40%

## Known Issues

- Model outputs 8 classes (simplified from 26)
- MediaPipe API compatibility handled via wrapper
- Internet required for translation and gTTS

## Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Open pull request

## License

MIT License

## Author

Darshan Patil

## Acknowledgments

- MediaPipe for hand tracking
- TensorFlow/Keras for deep learning
- ASL dataset contributors
