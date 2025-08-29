from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import cv2
import numpy as np
import io
from PIL import Image
import base64
import logging
from datetime import datetime

from .computer_vision import process_image_for_measurements
from .measurement_processor import get_body_measurements
from .virtual_tryon import perform_virtual_tryon

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def bytes_to_image(image_bytes: bytes) -> np.ndarray:
    """
    Convert bytes to OpenCV image
    
    Args:
        image_bytes: Image bytes
        
    Returns:
        OpenCV image in BGR format
    """
    try:
        # Convert bytes to PIL Image
        pil_image = Image.open(io.BytesIO(image_bytes))
        
        # Convert to numpy array
        image = np.array(pil_image)
        
        # Convert RGB to BGR for OpenCV
        if image.shape[2] == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        return image
        
    except Exception as e:
        logger.error(f"Failed to convert bytes to image: {str(e)}")
        raise

def image_to_bytes(image: np.ndarray, format: str = 'jpg') -> bytes:
    """
    Convert OpenCV image to bytes
    
    Args:
        image: OpenCV image
        format: Output format ('jpg', 'png')
        
    Returns:
        Image bytes
    """
    try:
        # Convert BGR to RGB for PIL
        if len(image.shape) == 3 and image.shape[2] == 3:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            image_rgb = image
        
        # Convert to PIL Image
        pil_image = Image.fromarray(image_rgb)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        pil_image.save(img_byte_arr, format=format.upper())
        img_byte_arr.seek(0)
        
        return img_byte_arr.getvalue()
        
    except Exception as e:
        logger.error(f"Failed to convert image to bytes: {str(e)}")
        raise

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "Mobile Tailor AI Services"
    })

@app.route('/api/measurements', methods=['POST'])
def get_measurements():
    """
    Process image and return body measurements
    
    Expected input:
    - Multipart form with 'image' file
    - Optional: 'reference_height' (cm) for calibration
    
    Returns:
    - JSON with measurements and processing results
    """
    try:
        # Check if image is provided
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image file provided"
            }), 400
        
        image_file = request.files['image']
        
        # Read image bytes
        image_bytes = image_file.read()
        if not image_bytes:
            return jsonify({
                "success": False,
                "error": "Empty image file"
            }), 400
        
        # Convert to OpenCV image
        image = bytes_to_image(image_bytes)
        
        # Get optional reference height
        reference_height = request.form.get('reference_height')
        if reference_height:
            try:
                reference_height = float(reference_height)
            except ValueError:
                return jsonify({
                    "success": False,
                    "error": "Invalid reference_height format"
                }), 400
        
        # Process measurements
        result = get_body_measurements(image)
        
        # Add additional metadata
        result["processed_at"] = datetime.now().isoformat()
        result["image_dimensions"] = {
            "height": image.shape[0],
            "width": image.shape[1],
            "channels": image.shape[2] if len(image.shape) == 3 else 1
        }
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Measurement processing error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/api/virtual-tryon', methods=['POST'])
def virtual_tryon():
    """
    Perform virtual try-on
    
    Expected input:
    - Multipart form with:
        * 'body_image': Body image file
        * 'garment_image': Garment image file
        * 'garment_type': Type of garment ('shirt', 'pants')
    
    Returns:
    - JSON with result image and metadata
    """
    try:
        # Check required files
        required_files = ['body_image', 'garment_image', 'garment_type']
        for file_field in required_files:
            if file_field not in request.form and file_field not in request.files:
                return jsonify({
                    "success": False,
                    "error": f"Missing required field: {file_field}"
                }), 400
        
        # Get body image
        if 'body_image' in request.files:
            body_image_file = request.files['body_image']
            body_image_bytes = body_image_file.read()
        else:
            body_image_bytes = request.form['body_image'].encode()
        
        # Get garment image
        if 'garment_image' in request.files:
            garment_image_file = request.files['garment_image']
            garment_image_bytes = garment_image_file.read()
        else:
            garment_image_bytes = request.form['garment_image'].encode()
        
        # Get garment type
        garment_type = request.form['garment_type']
        
        # Validate garment type
        if garment_type not in ['shirt', 'pants']:
            return jsonify({
                "success": False,
                "error": "Invalid garment_type. Supported values: 'shirt', 'pants'"
            }), 400
        
        # Convert body image to OpenCV format
        body_image = bytes_to_image(body_image_bytes)
        
        # Perform virtual try-on
        result = perform_virtual_tryon(body_image, garment_image_bytes, garment_type)
        
        if result["success"]:
            # Convert result image to base64 for JSON response
            if result["result_image"]:
                result_image_base64 = base64.b64encode(result["result_image"]).decode('utf-8')
                result["result_image_base64"] = result_image_base64
                # Remove raw bytes from response
                del result["result_image"]
            
            # Add metadata
            result["processed_at"] = datetime.now().isoformat()
            result["garment_type"] = garment_type
            
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Virtual try-on error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/api/landmarks', methods=['POST'])
def get_landmarks():
    """
    Extract body landmarks from image
    
    Expected input:
    - Multipart form with 'image' file
    
    Returns:
    - JSON with landmark coordinates
    """
    try:
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image file provided"
            }), 400
        
        image_file = request.files['image']
        image_bytes = image_file.read()
        
        if not image_bytes:
            return jsonify({
                "success": False,
                "error": "Empty image file"
            }), 400
        
        # Convert to OpenCV image
        image = bytes_to_image(image_bytes)
        
        # Process image for landmarks
        pose_results, holistic_results = process_image_for_measurements(image)
        
        if not pose_results.pose_landmarks:
            return jsonify({
                "success": False,
                "error": "No pose landmarks detected"
            }), 400
        
        # Extract landmark coordinates
        from .computer_vision import get_landmark_coordinates
        landmarks = get_landmark_coordinates(pose_results, image.shape)
        
        # Draw landmarks on image for visualization
        annotated_image = image.copy()
        if pose_results.pose_landmarks:
            # You could add drawing logic here if needed
            pass
        
        # Convert annotated image to bytes
        annotated_bytes = image_to_bytes(annotated_image)
        annotated_base64 = base64.b64encode(annotated_bytes).decode('utf-8')
        
        return jsonify({
            "success": True,
            "landmarks": landmarks,
            "annotated_image": annotated_base64,
            "total_landmarks": len(landmarks),
            "processed_at": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Landmark extraction error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.route('/api/process-image', methods=['POST'])
def process_image():
    """
    General image processing endpoint
    
    Expected input:
    - Multipart form with 'image' file
    
    Returns:
    - JSON with processing results
    """
    try:
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "No image file provided"
            }), 400
        
        image_file = request.files['image']
        image_bytes = image_file.read()
        
        if not image_bytes:
            return jsonify({
                "success": False,
                "error": "Empty image file"
            }), 400
        
        # Convert to OpenCV image
        image = bytes_to_image(image_bytes)
        
        # Process image
        pose_results, holistic_results = process_image_for_measurements(image)
        
        has_pose = pose_results.pose_landmarks is not None
        has_holistic = holistic_results is not None
        
        return jsonify({
            "success": True,
            "pose_detected": has_pose,
            "holistic_detected": has_holistic,
            "image_dimensions": {
                "height": image.shape[0],
                "width": image.shape[1],
                "channels": image.shape[2] if len(image.shape) == 3 else 1
            },
            "processed_at": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Image processing error: {str(e)}")
        return jsonify({
            "success": False,
            "error": f"Internal server error: {str(e)}"
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Endpoint not found"
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500

if __name__ == '__main__':
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
