import cv2
import numpy as np
import mediapipe as mp
from typing import Tuple, Dict, Any

class ComputerVisionProcessor:
    def __init__(self):
        """Initialize MediaPipe solutions for pose and holistic detection"""
        self.mp_pose = mp.solutions.pose
        self.mp_holistic = mp.solutions.holistic
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize models with appropriate configuration
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.5
        )
        
        self.holistic = self.mp_holistic.Holistic(
            static_image_mode=True,
            model_complexity=2,
            min_detection_confidence=0.5
        )

    def process_image(self, image: np.ndarray) -> Tuple[Any, Any]:
        """
        Process image for pose and holistic detection
        
        Args:
            image: Input image in BGR format
            
        Returns:
            Tuple of (pose_results, holistic_results)
        """
        # Convert BGR to RGB
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Process with pose detection
        pose_results = self.pose.process(image_rgb)
        
        # Process with holistic detection
        holistic_results = self.holistic.process(image_rgb)
        
        return pose_results, holistic_results

    def draw_landmarks(self, image: np.ndarray, pose_results: Any, holistic_results: Any) -> np.ndarray:
        """
        Draw detected landmarks on the image
        
        Args:
            image: Original image
            pose_results: Pose detection results
            holistic_results: Holistic detection results
            
        Returns:
            Image with landmarks drawn
        """
        annotated_image = image.copy()
        
        # Draw pose landmarks
        if pose_results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                pose_results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
            )
        
        # Draw holistic landmarks
        if holistic_results.pose_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                holistic_results.pose_landmarks,
                self.mp_holistic.POSE_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
            )
        
        if holistic_results.face_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                holistic_results.face_landmarks,
                self.mp_holistic.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style()
            )
        
        if holistic_results.left_hand_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                holistic_results.left_hand_landmarks,
                self.mp_holistic.HAND_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_hand_landmarks_style(),
                connection_drawing_spec=self.mp_drawing_styles.get_default_hand_connections_style()
            )
        
        if holistic_results.right_hand_landmarks:
            self.mp_drawing.draw_landmarks(
                annotated_image,
                holistic_results.right_hand_landmarks,
                self.mp_holistic.HAND_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_hand_landmarks_style(),
                connection_drawing_spec=self.mp_drawing_styles.get_default_hand_connections_style()
            )
        
        return annotated_image

    def get_landmark_coordinates(self, pose_results: Any, image_shape: Tuple[int, int]) -> Dict[str, Tuple[float, float]]:
        """
        Extract normalized landmark coordinates
        
        Args:
            pose_results: Pose detection results
            image_shape: (height, width) of the image
            
        Returns:
            Dictionary of landmark coordinates
        """
        if not pose_results.pose_landmarks:
            return {}
        
        landmarks = {}
        height, width = image_shape[:2]
        
        for idx, landmark in enumerate(pose_results.pose_landmarks.landmark):
            # Convert normalized coordinates to pixel coordinates
            x = int(landmark.x * width)
            y = int(landmark.y * height)
            landmarks[f"landmark_{idx}"] = (x, y)
        
        return landmarks

    def release(self):
        """Release resources"""
        self.pose.close()
        self.holistic.close()

# Global instance for the service
cv_processor = ComputerVisionProcessor()

def process_image_for_measurements(image: np.ndarray):
    """
    Process image and return pose and holistic results
    
    Args:
        image: Input image in BGR format
        
    Returns:
        Tuple of (pose_results, holistic_results)
    """
    return cv_processor.process_image(image)

def draw_landmarks_on_image(image: np.ndarray, pose_results: Any, holistic_results: Any):
    """
    Draw landmarks on image
    
    Args:
        image: Original image
        pose_results: Pose detection results
        holistic_results: Holistic detection results
        
    Returns:
        Image with landmarks drawn
    """
    return cv_processor.draw_landmarks(image, pose_results, holistic_results)

def get_landmark_coordinates(pose_results: Any, image_shape: Tuple[int, int]):
    """
    Get landmark coordinates
    
    Args:
        pose_results: Pose detection results
        image_shape: Image shape (height, width)
        
    Returns:
        Dictionary of landmark coordinates
    """
    return cv_processor.get_landmark_coordinates(pose_results, image_shape)
