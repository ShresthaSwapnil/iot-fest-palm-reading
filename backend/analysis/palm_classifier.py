import math
from typing import Dict, Any, List

def calculate_distance(p1: Dict[str, float], p2: Dict[str, float]) -> float:
    return math.sqrt((p1["x"] - p2["x"])**2 + (p1["y"] - p2["y"])**2)

class PalmClassifier:
    def classify(self, hand_data: Dict[str, Any]) -> str:
        """
        Classifies hand shape into fire, water, earth, or air.
        """
        landmarks = hand_data["landmarks"]
        
        # 0: WRIST
        # 5: INDEX_FINGER_MCP
        # 9: MIDDLE_FINGER_MCP
        # 13: RING_FINGER_MCP
        # 17: PINKY_MCP
        # 8: INDEX_FINGER_TIP
        # 12: MIDDLE_FINGER_TIP
        # 16: RING_FINGER_TIP
        # 20: PINKY_TIP

        # Palm measurements
        palm_width = calculate_distance(landmarks[5], landmarks[17])
        palm_height = calculate_distance(landmarks[0], landmarks[9])
        
        # Finger measurements (using middle finger as representative length)
        finger_length = calculate_distance(landmarks[9], landmarks[12])
        
        # Shape heuristics
        is_square_palm = 0.85 < (palm_width / palm_height) < 1.15
        are_short_fingers = finger_length < palm_height * 0.8
        
        if is_square_palm and are_short_fingers:
            return "earth"
        elif is_square_palm and not are_short_fingers:
            return "air"
        elif not is_square_palm and are_short_fingers:
            return "fire"
        else:
            return "water"
