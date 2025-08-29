import cv2
import numpy as np
from typing import Dict, Any, List, Tuple
import math
from PIL import Image
import io
from .computer_vision import process_image_for_measurements, get_landmark_coordinates

class VirtualTryOnProcessor:
    def __init__(self):
        """Initialize virtual try-on processor"""
        # Landmark indices for garment placement
        self.garment_landmarks = {
            'shirt': {
                'shoulder_left': 11,
                'shoulder_right': 12,
                'chest_left': 11,
                'chest_right': 12,
                'waist_left': 23,
                'waist_right': 24,
                'hip_left': 23,
                'hip_right': 24
            },
            'pants': {
                'waist_left': 23,
                'waist_right': 24,
                'hip_left': 23,
                'hip_right': 24,
                'knee_left': 25,
                'knee_right': 26,
                'ankle_left': 27,
                'ankle_right': 28
            }
        }

    def load_garment_image(self, garment_data: bytes, garment_type: str) -> np.ndarray:
        """
        Load garment image from bytes
        
        Args:
            garment_data: Garment image bytes
            garment_type: Type of garment ('shirt', 'pants', etc.)
            
        Returns:
            Garment image as numpy array
        """
        try:
            # Convert bytes to PIL Image
            pil_image = Image.open(io.BytesIO(garment_data))
            
            # Convert to numpy array (BGR format for OpenCV)
            image = np.array(pil_image)
            
            # Convert RGB to BGR if needed
            if image.shape[2] == 3:
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            
            # Add alpha channel if not present
            if image.shape[2] == 3:
                alpha_channel = np.ones((image.shape[0], image.shape[1]), dtype=image.dtype) * 255
                image = cv2.merge([image, alpha_channel])
            
            return image
            
        except Exception as e:
            raise ValueError(f"Failed to load garment image: {str(e)}")

    def calculate_garment_transform(self, 
                                 body_landmarks: Dict[str, Tuple[float, float]], 
                                 garment_type: str,
                                 garment_image: np.ndarray) -> Dict[str, Any]:
        """
        Calculate transformation parameters for garment placement
        
        Args:
            body_landmarks: Dictionary of body landmark coordinates
            garment_type: Type of garment
            garment_image: Garment image
            
        Returns:
            Transformation parameters
        """
        if garment_type not in self.garment_landmarks:
            raise ValueError(f"Unsupported garment type: {garment_type}")
        
        required_landmarks = self.garment_landmarks[garment_type]
        available_landmarks = {}
        
        # Check if required landmarks are available
        for landmark_name, landmark_idx in required_landmarks.items():
            landmark_key = f"landmark_{landmark_idx}"
            if landmark_key in body_landmarks:
                available_landmarks[landmark_name] = body_landmarks[landmark_key]
        
        if len(available_landmarks) < 2:
            raise ValueError("Insufficient landmarks for garment placement")
        
        # Calculate scaling and positioning based on garment type
        if garment_type == 'shirt':
            return self._calculate_shirt_transform(available_landmarks, garment_image)
        elif garment_type == 'pants':
            return self._calculate_pants_transform(available_landmarks, garment_image)
        else:
            raise ValueError(f"Unsupported garment type: {garment_type}")

    def _calculate_shirt_transform(self, 
                                landmarks: Dict[str, Tuple[float, float]], 
                                garment_image: np.ndarray) -> Dict[str, Any]:
        """
        Calculate transformation for shirt placement
        
        Args:
            landmarks: Available body landmarks
            garment_image: Shirt image
            
        Returns:
            Transformation parameters
        """
        transform = {}
        
        # Calculate shoulder width for scaling
        if 'shoulder_left' in landmarks and 'shoulder_right' in landmarks:
            shoulder_width = math.sqrt(
                (landmarks['shoulder_right'][0] - landmarks['shoulder_left'][0])**2 +
                (landmarks['shoulder_right'][1] - landmarks['shoulder_left'][1])**2
            )
            
            # Scale garment to match shoulder width (with some padding)
            garment_width = garment_image.shape[1]
            scale_factor = (shoulder_width * 1.2) / garment_width
            transform['scale'] = scale_factor
        
        # Calculate position (center between shoulders)
        if 'shoulder_left' in landmarks and 'shoulder_right' in landmarks:
            center_x = (landmarks['shoulder_left'][0] + landmarks['shoulder_right'][0]) / 2
            center_y = (landmarks['shoulder_left'][1] + landmarks['shoulder_right'][1]) / 2
            
            # Adjust for garment height
            if 'scale' in transform:
                garment_height = garment_image.shape[0] * transform['scale']
                position_y = center_y - garment_height * 0.3  # Position above shoulders
            else:
                position_y = center_y
            
            transform['position'] = (int(center_x), int(position_y))
        
        return transform

    def _calculate_pants_transform(self, 
                                landmarks: Dict[str, Tuple[float, float]], 
                                garment_image: np.ndarray) -> Dict[str, Any]:
        """
        Calculate transformation for pants placement
        
        Args:
            landmarks: Available body landmarks
            garment_image: Pants image
            
        Returns:
            Transformation parameters
        """
        transform = {}
        
        # Calculate hip width for scaling
        if 'hip_left' in landmarks and 'hip_right' in landmarks:
            hip_width = math.sqrt(
                (landmarks['hip_right'][0] - landmarks['hip_left'][0])**2 +
                (landmarks['hip_right'][1] - landmarks['hip_left'][1])**2
            )
            
            # Scale garment to match hip width
            garment_width = garment_image.shape[1]
            scale_factor = (hip_width * 1.1) / garment_width
            transform['scale'] = scale_factor
        
        # Calculate position (center between hips)
        if 'hip_left' in landmarks and 'hip_right' in landmarks:
            center_x = (landmarks['hip_left'][0] + landmarks['hip_right'][0]) / 2
            center_y = (landmarks['hip_left'][1] + landmarks['hip_right'][1]) / 2
            
            transform['position'] = (int(center_x), int(center_y))
        
        return transform

    def apply_garment_to_image(self, 
                             body_image: np.ndarray, 
                             garment_image: np.ndarray, 
                             transform: Dict[str, Any]) -> np.ndarray:
        """
        Apply garment to body image with transformation
        
        Args:
            body_image: Body image
            garment_image: Garment image with alpha channel
            transform: Transformation parameters
            
        Returns:
            Composite image with garment applied
        """
        result_image = body_image.copy()
        
        if 'scale' in transform:
            # Scale garment
            scale = transform['scale']
            new_width = int(garment_image.shape[1] * scale)
            new_height = int(garment_image.shape[0] * scale)
            
            if new_width > 0 and new_height > 0:
                garment_resized = cv2.resize(garment_image, (new_width, new_height), 
                                           interpolation=cv2.INTER_LINEAR)
            else:
                garment_resized = garment_image
        else:
            garment_resized = garment_image
        
        if 'position' in transform:
            pos_x, pos_y = transform['position']
            
            # Calculate placement coordinates
            garment_height, garment_width = garment_resized.shape[:2]
            start_x = max(0, pos_x - garment_width // 2)
            start_y = max(0, pos_y - garment_height // 2)
            
            end_x = min(body_image.shape[1], start_x + garment_width)
            end_y = min(body_image.shape[0], start_y + garment_height)
            
            # Adjust garment coordinates if it goes out of bounds
            garment_start_x = max(0, -start_x)
            garment_start_y = max(0, -start_y)
            
            garment_end_x = min(garment_width, body_image.shape[1] - start_x)
            garment_end_y = min(garment_height, body_image.shape[0] - start_y)
            
            # Extract alpha channel and apply blending
            if garment_resized.shape[2] == 4:  # Has alpha channel
                garment_rgb = garment_resized[garment_start_y:garment_end_y, 
                                            garment_start_x:garment_end_x, :3]
                garment_alpha = garment_resized[garment_start_y:garment_end_y, 
                                              garment_start_x:garment_end_x, 3:] / 255.0
                
                # Blend images
                body_region = result_image[start_y:start_y + (garment_end_y - garment_start_y),
                                         start_x:start_x + (garment_end_x - garment_start_x)]
                
                blended = body_region * (1 - garment_alpha) + garment_rgb * garment_alpha
                result_image[start_y:start_y + (garment_end_y - garment_start_y),
                           start_x:start_x + (garment_end_x - garment_start_x)] = blended.astype(np.uint8)
        
        return result_image

    def virtual_try_on(self, 
                     body_image: np.ndarray, 
                     garment_data: bytes, 
                     garment_type: str) -> Dict[str, Any]:
        """
        Perform virtual try-on
        
        Args:
            body_image: Body image in BGR format
            garment_data: Garment image bytes
            garment_type: Type of garment ('shirt', 'pants')
            
        Returns:
            Dictionary with results
        """
        try:
            # Process body image for landmarks
            pose_results, _ = process_image_for_measurements(body_image)
            
            if not pose_results.pose_landmarks:
                return {
                    "success": False,
                    "error": "No pose landmarks detected",
                    "result_image": None
                }
            
            # Get landmark coordinates
            landmarks = get_landmark_coordinates(pose_results, body_image.shape)
            
            if not landmarks:
                return {
                    "success": False,
                    "error": "Could not extract landmark coordinates",
                    "result_image": None
                }
            
            # Load garment image
            garment_image = self.load_garment_image(garment_data, garment_type)
            
            # Calculate transformation
            transform = self.calculate_garment_transform(landmarks, garment_type, garment_image)
            
            # Apply garment to body image
            result_image = self.apply_garment_to_image(body_image, garment_image, transform)
            
            # Convert back to bytes for response
            _, encoded_image = cv2.imencode('.jpg', result_image)
            result_bytes = encoded_image.tobytes()
            
            return {
                "success": True,
                "result_image": result_bytes,
                "transform_parameters": transform,
                "garment_type": garment_type
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "result_image": None
            }

# Global instance for the service
virtual_tryon_processor = VirtualTryOnProcessor()

def perform_virtual_tryon(body_image: np.ndarray, 
                        garment_data: bytes, 
                        garment_type: str) -> Dict[str, Any]:
    """
    Perform virtual try-on
    
    Args:
        body_image: Body image
        garment_data: Garment image bytes
        garment_type: Type of garment
        
    Returns:
        Dictionary with results
    """
    return virtual_tryon_processor.virtual_try_on(body_image, garment_data, garment_type)
