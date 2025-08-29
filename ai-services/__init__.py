"""
Mobile Tailor AI Services Package

This package provides AI-powered services for body measurement extraction
and virtual try-on functionality.
"""

__version__ = "1.0.0"
__author__ = "Mobile Tailor Team"
__description__ = "AI services for body measurements and virtual try-on"

# Import main components for easy access
from .computer_vision import process_image_for_measurements, get_landmark_coordinates
from .measurement_processor import get_body_measurements, BodyMeasurementResult
from .virtual_tryon import perform_virtual_tryon, VirtualTryOnProcessor
from .api_server import app

# Export main functions and classes
__all__ = [
    'process_image_for_measurements',
    'get_landmark_coordinates',
    'get_body_measurements',
    'BodyMeasurementResult',
    'perform_virtual_tryon',
    'VirtualTryOnProcessor',
    'app'
]
