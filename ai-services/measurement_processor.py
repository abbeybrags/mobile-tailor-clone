import cv2
import numpy as np
from typing import Dict, Any, Tuple
import math
from .computer_vision import process_image_for_measurements, get_landmark_coordinates

class MeasurementProcessor:
    def __init__(self):
        """Initialize measurement processor"""
        # Reference measurements (in cm) for calibration
        self.reference_measurements = {
            'shoulder_width': 40.0,  # Average shoulder width
            'height': 170.0,         # Average height
        }
        
        # MediaPipe landmark indices for key body points
        self.landmark_indices = {
            'left_shoulder': 11,
            'right_shoulder': 12,
            'left_hip': 23,
            'right_hip': 24,
            'left_elbow': 13,
            'right_elbow': 14,
            'left_wrist': 15,
            'right_wrist': 16,
            'left_knee': 25,
            'right_knee': 26,
            'left_ankle': 27,
            'right_ankle': 28,
            'nose': 0,
            'left_eye': 2,
            'right_eye': 5,
        }

    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """
        Calculate Euclidean distance between two points
        
        Args:
            point1: (x1, y1)
            point2: (x2, y2)
            
        Returns:
            Distance in pixels
        """
        return math.sqrt((point2[0] - point1[0])**2 + (point2[1] - point1[1])**2)

    def estimate_real_world_measurements(self, 
                                      pose_results: Any, 
                                      image_shape: Tuple[int, int],
                                      reference_height_cm: float = 170.0) -> Dict[str, float]:
        """
        Estimate real-world body measurements from pose landmarks
        
        Args:
            pose_results: Pose detection results
            image_shape: (height, width) of the image
            reference_height_cm: Reference height in cm for calibration
            
        Returns:
            Dictionary of estimated measurements in cm
        """
        if not pose_results.pose_landmarks:
            return {}
        
        landmarks = get_landmark_coordinates(pose_results, image_shape)
        
        if not landmarks:
            return {}
        
        # Get key landmarks
        left_shoulder = landmarks.get(f"landmark_{self.landmark_indices['left_shoulder']}")
        right_shoulder = landmarks.get(f"landmark_{self.landmark_indices['right_shoulder']}")
        left_hip = landmarks.get(f"landmark_{self.landmark_indices['left_hip']}")
        right_hip = landmarks.get(f"landmark_{self.landmark_indices['right_hip']}")
        left_elbow = landmarks.get(f"landmark_{self.landmark_indices['left_elbow']}")
        right_elbow = landmarks.get(f"landmark_{self.landmark_indices['right_elbow']}")
        left_wrist = landmarks.get(f"landmark_{self.landmark_indices['left_wrist']}")
        right_wrist = landmarks.get(f"landmark_{self.landmark_indices['right_wrist']}")
        left_knee = landmarks.get(f"landmark_{self.landmark_indices['left_knee']}")
        right_knee = landmarks.get(f"landmark_{self.landmark_indices['right_knee']}")
        left_ankle = landmarks.get(f"landmark_{self.landmark_indices['left_ankle']}")
        right_ankle = landmarks.get(f"landmark_{self.landmark_indices['right_ankle']}")
        nose = landmarks.get(f"landmark_{self.landmark_indices['nose']}")
        
        if not all([left_shoulder, right_shoulder, left_hip, right_hip, nose]):
            return {}
        
        # Calculate pixel distances
        shoulder_width_px = self.calculate_distance(left_shoulder, right_shoulder)
        hip_width_px = self.calculate_distance(left_hip, right_hip)
        height_px = abs(nose[1] - min(left_ankle[1] if left_ankle else 0, 
                                    right_ankle[1] if right_ankle else 0))
        
        # Calculate conversion factor (cm per pixel)
        if height_px > 0:
            cm_per_pixel = reference_height_cm / height_px
        else:
            cm_per_pixel = 0.1  # Default fallback
        
        # Calculate measurements
        measurements = {}
        
        # Upper body measurements
        if shoulder_width_px > 0:
            measurements['shoulder_width'] = shoulder_width_px * cm_per_pixel
        
        if hip_width_px > 0:
            measurements['hip_width'] = hip_width_px * cm_per_pixel
        
        # Estimate chest circumference (based on shoulder width)
        if 'shoulder_width' in measurements:
            measurements['chest'] = measurements['shoulder_width'] * 1.2
        
        # Estimate waist circumference (based on hip width)
        if 'hip_width' in measurements:
            measurements['waist'] = measurements['hip_width'] * 0.9
        
        # Estimate sleeve length if elbow and wrist landmarks are available
        if left_elbow and left_wrist:
            upper_arm_px = self.calculate_distance(left_shoulder, left_elbow)
            forearm_px = self.calculate_distance(left_elbow, left_wrist)
            sleeve_length_px = upper_arm_px + forearm_px
            measurements['sleeve_length'] = sleeve_length_px * cm_per_pixel
        
        # Estimate inseam if knee and ankle landmarks are available
        if left_knee and left_ankle:
            thigh_px = self.calculate_distance(left_hip, left_knee)
            calf_px = self.calculate_distance(left_knee, left_ankle)
            inseam_px = thigh_px + calf_px
            measurements['inseam'] = inseam_px * cm_per_pixel
        
        # Round measurements to 1 decimal place
        measurements = {k: round(v, 1) for k, v in measurements.items()}
        
        return measurements

    def process_body_measurements(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Process image and return body measurements
        
        Args:
            image: Input image in BGR format
            
        Returns:
            Dictionary containing measurements and processing results
        """
        try:
            # Process image for pose detection
            pose_results, holistic_results = process_image_for_measurements(image)
            
            if not pose_results.pose_landmarks:
                return {
                    "success": False,
                    "error": "No pose landmarks detected",
                    "measurements": {}
                }
            
            # Estimate measurements
            measurements = self.estimate_real_world_measurements(
                pose_results, 
                image.shape,
                self.reference_measurements['height']
            )
            
            # Draw landmarks on image for visualization
            annotated_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            return {
                "success": True,
                "measurements": measurements,
                "landmarks_detected": True,
                "image_shape": image.shape,
                "processed_at": np.datetime64('now')
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "measurements": {}
            }

# Global instance for the service
measurement_processor = MeasurementProcessor()

def get_body_measurements(image: np.ndarray) -> Dict[str, Any]:
    """
    Get body measurements from image
    
    Args:
        image: Input image in BGR format
        
    Returns:
        Dictionary with measurement results
    """
    return measurement_processor.process_body_measurements(image)
