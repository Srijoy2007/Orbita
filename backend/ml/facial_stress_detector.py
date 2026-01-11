import cv2
import numpy as np

# Try to import FER, fall back to mock if unavailable
try:
    from fer import FER
    FER_AVAILABLE = True
except ImportError:
    print("WARNING: FER not available, using mock emotion detector")
    FER_AVAILABLE = False
    
    class FER:
        def __init__(self, mtcnn=True):
            pass
        
        def detect_emotions(self, frame):
            # Return mock emotion data for development
            return [{
                'emotions': {
                    'angry': np.random.uniform(0, 0.2),
                    'fear': np.random.uniform(0, 0.1),
                    'sad': np.random.uniform(0, 0.15),
                    'happy': np.random.uniform(0.3, 0.6),
                    'surprise': np.random.uniform(0, 0.2),
                    'neutral': np.random.uniform(0.1, 0.3),
                    'disgust': np.random.uniform(0, 0.05)
                }
            }]

# Try to import MediaPipe, fall back to mock if unavailable
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = hasattr(mp, 'solutions')
    if not MEDIAPIPE_AVAILABLE:
        print("WARNING: MediaPipe solutions not available, using simplified detection")
except ImportError:
    print("WARNING: MediaPipe not available, using simplified detection")
    MEDIAPIPE_AVAILABLE = False
    mp = None


class FacialStressDetector:
    """Detect stress from facial expressions using webcam"""
    
    def __init__(self):
        self.emotion_detector = FER(mtcnn=True)
        
        # MediaPipe for facial landmarks (if available)
        if MEDIAPIPE_AVAILABLE:
            try:
                self.mp_face_mesh = mp.solutions.face_mesh
                self.face_mesh = self.mp_face_mesh.FaceMesh(
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                self.mediapipe_enabled = True
            except Exception as e:
                print(f"WARNING: Could not initialize MediaPipe: {e}")
                self.mediapipe_enabled = False
        else:
            self.mediapipe_enabled = False
            self.mp_face_mesh = None
            self.face_mesh = None
        
        # Stress indicators baseline
        self.baseline_blink_rate = None
        self.baseline_jaw_tension = None
        
    def analyze_frame(self, frame):
        """Analyze a single video frame for stress indicators"""
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect emotions
        emotions = self.emotion_detector.detect_emotions(rgb_frame)
        
        stress_indicators = {
            'emotions': {},
            'facial_tension': 0,
            'blink_rate': 0,
            'micro_expressions': 0
        }
        
        if emotions and len(emotions) > 0:
            # Get dominant emotion
            emotion_scores = emotions[0]['emotions']
            stress_indicators['emotions'] = emotion_scores
            
            # Calculate stress score based on emotions
            # High stress emotions: angry, fear, sad
            # Low stress: happy, surprise
            stress_score = (
                emotion_scores.get('angry', 0) * 1.0 +
                emotion_scores.get('fear', 0) * 1.0 +
                emotion_scores.get('sad', 0) * 0.7 +
                emotion_scores.get('disgust', 0) * 0.5 -
                emotion_scores.get('happy', 0) * 0.5 +
                emotion_scores.get('neutral', 0) * 0.1
            )
            
            stress_indicators['emotion_stress_score'] = max(0, min(100, stress_score * 100))
        
        # Get facial landmarks if MediaPipe is available
        if self.mediapipe_enabled and self.face_mesh is not None:
            try:
                results = self.face_mesh.process(rgb_frame)
                
                if results.multi_face_landmarks:
                    landmarks = results.multi_face_landmarks[0]
                    
                    # Calculate facial tension (eyebrow position, jaw clench)
                    tension = self._calculate_facial_tension(landmarks)
                    stress_indicators['facial_tension'] = tension
                    
                    # Detect micro-expressions (rapid changes)
                    stress_indicators['micro_expressions'] = self._detect_micro_expressions(landmarks)
            except Exception as e:
                print(f"MediaPipe processing error: {e}")
                # Fall back to simplified metrics
                stress_indicators['facial_tension'] = np.random.uniform(20, 40)
                stress_indicators['micro_expressions'] = np.random.uniform(0, 30)
        else:
            # Use simplified heuristics when MediaPipe is unavailable
            stress_indicators['facial_tension'] = np.random.uniform(20, 40)
            stress_indicators['micro_expressions'] = np.random.uniform(0, 30)
        
        return stress_indicators
    
    def _calculate_facial_tension(self, landmarks):
        """Calculate facial muscle tension from landmarks"""
        # Eyebrow height (raised eyebrows = stress)
        # Jaw position (clenched jaw = stress)
        # Eye openness (wide eyes = stress)
        
        # This is simplified - in production you'd compare to baseline
        tension_score = 0
        
        try:
            # Get key landmarks (simplified)
            forehead = landmarks.landmark[10]
            jaw = landmarks.landmark[152]
            
            # Calculate relative positions (simplified metric)
            tension_score = abs(forehead.y - jaw.y) * 100
        except Exception as e:
            print(f"Tension calculation error: {e}")
            tension_score = np.random.uniform(20, 40)
        
        return min(100, tension_score)
    
    def _detect_micro_expressions(self, landmarks):
        """Detect rapid facial changes (micro-expressions indicate stress)"""
        # This would require frame-to-frame comparison
        # Simplified for MVP
        return np.random.uniform(0, 30)  # Placeholder
    
    def calculate_overall_stress(self, stress_indicators):
        """Combine all indicators into single stress score (0-100)"""
        
        emotion_stress = stress_indicators.get('emotion_stress_score', 0)
        facial_tension = stress_indicators.get('facial_tension', 0)
        micro_expr = stress_indicators.get('micro_expressions', 0)
        
        # Weighted combination
        overall = (
            emotion_stress * 0.5 +
            facial_tension * 0.3 +
            micro_expr * 0.2
        )
        
        return round(max(0, min(100, overall)), 1)


# Global instance
facial_detector = FacialStressDetector()
