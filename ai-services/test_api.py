#!/usr/bin/env python3
"""
Test script for the Mobile Tailor AI Services API

This script provides examples of how to use the API endpoints
for testing and development purposes.
"""

import requests
import json
import base64
import cv2
import numpy as np
from PIL import Image
import io
import os

# API base URL
BASE_URL = "http://localhost:5000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_process_image(image_path):
    """Test image processing endpoint"""
    print(f"Testing image processing with {image_path}...")
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BASE_URL}/api/process-image", files=files)
        
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"Image processing failed: {e}")
        return False

def test_get_landmarks(image_path):
    """Test landmark extraction endpoint"""
    print(f"Testing landmark extraction with {image_path}...")
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            response = requests.post(f"{BASE_URL}/api/landmarks", files=files)
        
        print(f"Status: {response.status_code}")
        result = response.json()
        
        if result.get('success'):
            print(f"Found {result.get('total_landmarks', 0)} landmarks")
            # Save annotated image if available
            if 'annotated_image' in result:
                img_data = base64.b64decode(result['annotated_image'])
                img = Image.open(io.BytesIO(img_data))
                output_path = f"landmarks_{os.path.basename(image_path)}"
                img.save(output_path)
                print(f"Annotated image saved to {output_path}")
        else:
            print(f"Error: {result.get('error', 'Unknown error')}")
        
        return result.get('success', False)
    except Exception as e:
        print(f"Landmark extraction failed: {e}")
        return False

def test_get_measurements(image_path, reference_height=None):
    """Test body measurements endpoint"""
    print(f"Testing measurements with {image_path}...")
    try:
        with open(image_path, 'rb') as f:
            files = {'image': f}
            data = {}
            if reference_height:
                data['reference_height'] = str(reference_height)
            
            response = requests.post(f"{BASE_URL}/api/measurements", files=files, data=data)
        
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"Measurements failed: {e}")
        return False

def test_virtual_tryon(body_image_path, garment_image_path, garment_type):
    """Test virtual try-on endpoint"""
    print(f"Testing virtual try-on with body: {body_image_path}, garment: {garment_image_path}...")
    try:
        with open(body_image_path, 'rb') as body_f, open(garment_image_path, 'rb') as garment_f:
            files = {
                'body_image': body_f,
                'garment_image': garment_f
            }
            data = {'garment_type': garment_type}
            
            response = requests.post(f"{BASE_URL}/api/virtual-tryon", files=files, data=data)
        
        print(f"Status: {response.status_code}")
        result = response.json()
        
        if result.get('success') and 'result_image_base64' in result:
            # Save the result image
            img_data = base64.b64decode(result['result_image_base64'])
            output_path = f"tryon_result_{garment_type}_{os.path.basename(body_image_path)}"
            with open(output_path, 'wb') as f:
                f.write(img_data)
            print(f"Try-on result saved to {output_path}")
        
        print(f"Response: {json.dumps({k: v for k, v in result.items() if k != 'result_image_base64'}, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"Virtual try-on failed: {e}")
        return False

def create_test_image(width=640, height=480):
    """Create a simple test image for testing"""
    # Create a gradient image
    image = np.zeros((height, width, 3), dtype=np.uint8)
    for i in range(width):
        color = int(255 * i / width)
        image[:, i, :] = [color, color, color]
    
    # Add some simple shapes for testing
    cv2.rectangle(image, (100, 100), (200, 200), (0, 255, 0), 2)
    cv2.circle(image, (320, 240), 50, (255, 0, 0), 2)
    
    return image

def save_test_image(image_path="test_image.jpg"):
    """Save a test image"""
    image = create_test_image()
    cv2.imwrite(image_path, image)
    print(f"Test image saved to {image_path}")
    return image_path

def main():
    """Main test function"""
    print("Mobile Tailor AI Services API Test")
    print("=" * 50)
    
    # Test health check first
    if not test_health_check():
        print("Health check failed. Is the server running?")
        return
    
    # Create a test image if none exists
    test_image_path = "test_image.jpg"
    if not os.path.exists(test_image_path):
        save_test_image(test_image_path)
    
    # Test endpoints
    print("\n" + "="*50)
    test_process_image(test_image_path)
    
    print("\n" + "="*50)
    test_get_landmarks(test_image_path)
    
    print("\n" + "="*50)
    test_get_measurements(test_image_path, reference_height=170.0)
    
    # For virtual try-on, we need a garment image
    # Create a simple garment image
    garment_image_path = "test_garment.jpg"
    if not os.path.exists(garment_image_path):
        garment_image = np.zeros((200, 150, 3), dtype=np.uint8)
        garment_image[:, :] = [255, 0, 0]  # Red garment
        cv2.imwrite(garment_image_path, garment_image)
        print(f"Test garment image saved to {garment_image_path}")
    
    print("\n" + "="*50)
    test_virtual_tryon(test_image_path, garment_image_path, "shirt")
    
    print("\n" + "="*50)
    print("Test completed!")

if __name__ == "__main__":
    main()
