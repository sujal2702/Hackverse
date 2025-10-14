import cv2
import mediapipe as mp
import numpy as np
from typing import Tuple, Dict, Any

class EyeTracker:
    def __init__(self):
        """Initialize the eye tracker with MediaPipe Face Mesh."""
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Eye landmarks (MediaPipe Face Mesh)
        self.LEFT_EYE = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        self.RIGHT_EYE = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        
        # Blink detection
        self.eye_ar_thresh = 0.25  # Threshold for eye aspect ratio to detect blink
        self.eye_ar_consec_frames = 2  # Number of frames for blink confirmation
        self.eye_ar_history = []
        self.blink_count = 0
        
    def calculate_ear(self, eye_landmarks, landmarks) -> float:
        """Calculate Eye Aspect Ratio (EAR) for blink detection."""
        # Get the coordinates of the eye landmarks
        eye_points = np.array([(landmarks.landmark[point].x, landmarks.landmark[point].y) 
                             for point in eye_landmarks])
        
        # Compute the euclidean distances between the vertical eye landmarks
        A = np.linalg.norm(eye_points[1] - eye_points[5])
        B = np.linalg.norm(eye_points[2] - eye_points[4])
        
        # Compute the euclidean distance between the horizontal eye landmarks
        C = np.linalg.norm(eye_points[0] - eye_points[3])
        
        # Calculate the eye aspect ratio
        ear = (A + B) / (2.0 * C)
        return ear
    
    def process_frame(self, frame: np.ndarray) -> Tuple[bool, Dict[str, Any]]:
        """Process a single frame for eye tracking and blink detection."""
        results = {
            'blink_detected': False,
            'eye_landmarks': None,
            'ear': 0.0,
            'blink_count': self.blink_count,
            'gaze_direction': None
        }
        
        # Convert the BGR image to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame with MediaPipe Face Mesh
        output = self.face_mesh.process(rgb_frame)
        
        if output.multi_face_landmarks:
            landmarks = output.multi_face_landmarks[0]
            results['eye_landmarks'] = landmarks
            
            # Calculate EAR for both eyes
            left_ear = self.calculate_ear(self.LEFT_EYE, landmarks)
            right_ear = self.calculate_ear(self.RIGHT_EYE, landmarks)
            avg_ear = (left_ear + right_ear) / 2.0
            results['ear'] = avg_ear
            
            # Detect blinks
            self.eye_ar_history.append(avg_ear)
            if len(self.eye_ar_history) > self.eye_ar_consec_frames:
                self.eye_ar_history.pop(0)
                
                # Check for blink (EAR below threshold for consecutive frames)
                if all(ear < self.eye_ar_thresh for ear in self.eye_ar_history):
                    if not results['blink_detected']:  # Only count new blinks
                        self.blink_count += 1
                        results['blink_count'] = self.blink_count
                        results['blink_detected'] = True
            
            # Simple gaze detection (left/right based on eye landmarks)
            left_eye_center = np.mean([(landmarks.landmark[point].x, landmarks.landmark[point].y) 
                                     for point in self.LEFT_EYE], axis=0)
            right_eye_center = np.mean([(landmarks.landmark[point].x, landmarks.landmark[point].y) 
                                      for point in self.RIGHT_EYE], axis=0)
            
            # Calculate horizontal distance between eyes
            eye_distance = np.linalg.norm(left_eye_center - right_eye_center)
            
            # Simple gaze direction (left/right)
            if left_eye_center[0] < right_eye_center[0] - 0.1 * eye_distance:
                results['gaze_direction'] = 'left'
            elif right_eye_center[0] < left_eye_center[0] - 0.1 * eye_distance:
                results['gaze_direction'] = 'right'
            else:
                results['gaze_direction'] = 'center'
        
        return results
    
    def reset(self):
        """Reset the tracker state."""
        self.eye_ar_history = []
        self.blink_count = 0
