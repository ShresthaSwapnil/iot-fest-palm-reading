import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, Any, Optional, Tuple

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

class HandDetector:
    def __init__(self):
        self.hands = mp_hands.Hands(
            static_image_mode=True,
            max_num_hands=1,
            min_detection_confidence=0.7
        )

    def detect(self, image: np.ndarray) -> Tuple[Optional[Dict[str, Any]], np.ndarray]:
        """
        Detects a hand in the given OpenCV BGR image.
        Returns a tuple of (hand_data, annotated_image).
        """
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.hands.process(image_rgb)

        annotated_image = image.copy()
        hand_data = None

        if results.multi_hand_landmarks and results.multi_handedness:
            # We only process the first detected hand
            hand_landmarks = results.multi_hand_landmarks[0]
            handedness = results.multi_handedness[0].classification[0].label # 'Left' or 'Right'
            
            # Draw landmarks on the annotated image
            mp_drawing.draw_landmarks(
                annotated_image,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(0, 212, 170), thickness=2, circle_radius=2), # Emerald green
                mp_drawing.DrawingSpec(color=(255, 215, 0), thickness=2, circle_radius=2)  # Gold connections
            )

            # Extract normalized coordinates
            landmarks = []
            h, w, c = image.shape
            pixel_landmarks = []
            
            for lm in hand_landmarks.landmark:
                landmarks.append({"x": lm.x, "y": lm.y, "z": lm.z})
                pixel_landmarks.append((int(lm.x * w), int(lm.y * h)))

            hand_data = {
                "handedness": handedness.lower(),
                "landmarks": landmarks,
                "pixel_landmarks": pixel_landmarks,
                "confidence": results.multi_handedness[0].classification[0].score
            }

        return hand_data, annotated_image
