from typing import Dict, Any
from .palm_classifier import calculate_distance

class PalmGeometry:
    def extract_metrics(self, hand_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extracts geometric metrics from hand landmarks.
        """
        landmarks = hand_data["landmarks"]
        
        palm_width = calculate_distance(landmarks[5], landmarks[17])
        palm_height = calculate_distance(landmarks[0], landmarks[9])
        
        palm_ratio = palm_width / (palm_height + 1e-5)
        
        # Thumb openness heuristic: distance between thumb tip and index MCP
        thumb_openness_dist = calculate_distance(landmarks[4], landmarks[5])
        if thumb_openness_dist > 0.15:
            thumb_openness = "wide"
        elif thumb_openness_dist > 0.1:
            thumb_openness = "medium"
        else:
            thumb_openness = "tight"
            
        # Finger spacing: average distance between adjacent fingertips
        spacing_dist = (
            calculate_distance(landmarks[8], landmarks[12]) +
            calculate_distance(landmarks[12], landmarks[16]) +
            calculate_distance(landmarks[16], landmarks[20])
        ) / 3
        
        if spacing_dist > 0.08:
            finger_spacing = "wide"
        else:
            finger_spacing = "close"
            
        # Symmetry score (fake heuristic for demo, a real one would compare left/right hands or internal proportions)
        symmetry_score = 85 + int(palm_ratio * 10) % 15 
        
        return {
            "palm_ratio": round(palm_ratio, 2),
            "thumb_openness": thumb_openness,
            "finger_spacing": finger_spacing,
            "symmetry_score": min(100, symmetry_score)
        }
