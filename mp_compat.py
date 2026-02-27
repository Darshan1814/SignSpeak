"""
Mediapipe compatibility wrapper for newer versions
"""
import sys
import mediapipe as mp_new

# Create a fake solutions module
class Solutions:
    class Hands:
        def __init__(self, static_image_mode=False, max_num_hands=2, model_complexity=1,
                     min_detection_confidence=0.5, min_tracking_confidence=0.5):
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            
            # Use the new API
            base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
            options = vision.HandLandmarkerOptions(
                base_options=base_options,
                num_hands=max_num_hands,
                min_hand_detection_confidence=min_detection_confidence,
                min_tracking_confidence=min_tracking_confidence
            )
            self.detector = vision.HandLandmarker.create_from_options(options)
            self.results = None
            
        def process(self, image):
            # Convert to mediapipe Image format
            mp_image = mp_new.Image(image_format=mp_new.ImageFormat.SRGB, data=image)
            detection_result = self.detector.detect(mp_image)
            
            # Convert new format to old format
            class Results:
                def __init__(self):
                    self.multi_hand_landmarks = None
                    self.multi_handedness = None
                    
            results = Results()
            
            if detection_result.hand_landmarks:
                # Convert to old format
                results.multi_hand_landmarks = []
                results.multi_handedness = []
                
                for hand_landmarks, handedness in zip(detection_result.hand_landmarks, detection_result.handedness):
                    # Create landmark list
                    class HandLandmarks:
                        def __init__(self, landmarks):
                            self.landmark = landmarks
                    
                    class Landmark:
                        def __init__(self, x, y, z):
                            self.x = x
                            self.y = y
                            self.z = z
                    
                    landmarks = [Landmark(lm.x, lm.y, lm.z) for lm in hand_landmarks]
                    results.multi_hand_landmarks.append(HandLandmarks(landmarks))
                    
                    # Create handedness
                    class Handedness:
                        def __init__(self, label):
                            self.classification = [type('obj', (object,), {'label': label})()]
                    
                    results.multi_handedness.append(Handedness(handedness[0].category_name))
            
            return results
    
    class DrawingUtils:
        HAND_CONNECTIONS = []
        
        @staticmethod
        def draw_landmarks(image, landmarks, connections):
            pass
    
    hands = Hands
    drawing_utils = DrawingUtils()

# Monkey patch mediapipe
mp_new.solutions = Solutions()
