#!/usr/bin/env python3
"""
SignSpeak Feature Test Script
Tests all major features without requiring camera
"""

import sys
import os

print("🧪 SignSpeak Feature Test\n")
print("=" * 50)

# Test 1: Import all dependencies
print("\n1️⃣  Testing Dependencies...")
try:
    import numpy as np
    import cv2
    import tensorflow as tf
    import mediapipe as mp
    from PIL import Image
    import pyttsx3
    import speech_recognition as sr
    import enchant
    import googletrans
    from gtts import gTTS
    print("   ✅ All dependencies imported successfully")
except ImportError as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# Test 2: Check TensorFlow
print("\n2️⃣  Testing TensorFlow...")
try:
    print(f"   TensorFlow version: {tf.__version__}")
    print(f"   GPU available: {len(tf.config.list_physical_devices('GPU')) > 0}")
    print("   ✅ TensorFlow working")
except Exception as e:
    print(f"   ❌ TensorFlow error: {e}")

# Test 3: Check MediaPipe
print("\n3️⃣  Testing MediaPipe...")
try:
    if hasattr(mp, 'solutions'):
        print("   ✅ MediaPipe solutions available")
    else:
        print("   ⚠️  MediaPipe solutions not available (newer API)")
except Exception as e:
    print(f"   ❌ MediaPipe error: {e}")

# Test 4: Check Model File
print("\n4️⃣  Testing Model File...")
if os.path.exists('cnn8grps_rad1_model.h5'):
    size = os.path.getsize('cnn8grps_rad1_model.h5') / (1024*1024)
    print(f"   ✅ Model file found ({size:.2f} MB)")
    
    try:
        from keras.models import load_model
        model = load_model('cnn8grps_rad1_model.h5', compile=False)
        print(f"   ✅ Model loaded successfully")
        print(f"   Input shape: {model.input_shape}")
        print(f"   Output shape: {model.output_shape}")
    except Exception as e:
        print(f"   ❌ Model loading error: {e}")
else:
    print("   ❌ Model file not found")

# Test 5: Check Text-to-Speech
print("\n5️⃣  Testing Text-to-Speech...")
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    print(f"   ✅ TTS engine initialized ({len(voices)} voices available)")
except Exception as e:
    print(f"   ❌ TTS error: {e}")

# Test 6: Check Enchant Dictionary
print("\n6️⃣  Testing Spell Checker...")
try:
    d = enchant.Dict("en-US")
    test_word = "hello"
    suggestions = d.suggest(test_word)
    print(f"   ✅ Dictionary working ('{test_word}' -> {suggestions[:3]})")
except Exception as e:
    print(f"   ❌ Dictionary error: {e}")

# Test 7: Check Camera
print("\n7️⃣  Testing Camera Access...")
try:
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"   ✅ Camera working ({frame.shape[1]}x{frame.shape[0]})")
        else:
            print("   ⚠️  Camera opened but no frame captured")
        cap.release()
    else:
        print("   ❌ Camera not accessible (check permissions)")
except Exception as e:
    print(f"   ❌ Camera error: {e}")

# Test 8: Check Translation
print("\n8️⃣  Testing Translation...")
try:
    translator = googletrans.Translator()
    result = translator.translate("Hello", dest='es')
    print(f"   ✅ Translation working ('Hello' -> '{result.text}')")
except Exception as e:
    print(f"   ⚠️  Translation error (needs internet): {e}")

# Test 9: Test SignSpeak Module
print("\n9️⃣  Testing SignSpeak Module...")
try:
    import signspeak
    print("   ✅ SignSpeak module loads successfully")
except Exception as e:
    print(f"   ❌ SignSpeak error: {e}")

# Summary
print("\n" + "=" * 50)
print("🎉 Test Complete!")
print("\nTo run the application:")
print("   python3 signspeak.py")
print("\nOr use the start script:")
print("   ./start.sh")
print("\n⚠️  Important: Grant camera permission when prompted!")
