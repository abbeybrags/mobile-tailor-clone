# Mobile Tailor AI Services

A comprehensive AI-powered service for body measurement extraction and virtual try-on functionality.

## Overview

This package provides RESTful API endpoints for:
- Body landmark detection using MediaPipe
- Body measurement extraction
- Virtual garment try-on simulation
- Image processing and analysis

## Features

- **Body Measurement Extraction**: Automatically extract body measurements from images
- **Virtual Try-On**: Simulate garment fitting on body images
- **Real-time Processing**: Fast image processing with OpenCV and MediaPipe
- **RESTful API**: Easy integration with web and mobile applications
- **Docker Support**: Containerized deployment

## Installation

### Prerequisites

- Python 3.8+
- OpenCV
- MediaPipe
- Flask
- Docker (optional)

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Using Docker

```bash
# Build the Docker image
docker build -t mobile-tailor-ai .

# Run the container
docker run -p 5000:5000 mobile-tailor-ai
```

## API Endpoints

### Health Check
- `GET /health` - Service health status

### Image Processing
- `POST /api/process-image` - Basic image processing
- `POST /api/landmarks` - Extract body landmarks
- `POST /api/measurements` - Get body measurements
- `POST /api/virtual-tryon` - Perform virtual try-on

## Usage

### Starting the Server

```bash
python -m ai-services.api_server
```

The server will start on `http://localhost:5000`

### Testing the API

```bash
python ai-services/test_api.py
```

### Example API Calls

#### Get Body Measurements

```python
import requests

with open('body_image.jpg', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/api/measurements',
        files={'image': f},
        data={'reference_height': '170.0'}
    )

print(response.json())
```

#### Virtual Try-On

```python
import requests

with open('body_image.jpg', 'rb') as body_f, open('shirt_image.jpg', 'rb') as garment_f:
    response = requests.post(
        'http://localhost:5000/api/virtual-tryon',
        files={
            'body_image': body_f,
            'garment_image': garment_f
        },
        data={'garment_type': 'shirt'}
    )

print(response.json())
```

## File Structure

```
ai-services/
├── __init__.py          # Package initialization
├── api_server.py        # Flask API server
├── computer_vision.py   # MediaPipe integration
├── measurement_processor.py # Measurement extraction logic
├── virtual_tryon.py     # Virtual try-on functionality
├── test_api.py          # API testing script
├── requirements.txt     # Python dependencies
├── Dockerfile          # Docker configuration
└── README.md           # This file
```

## Dependencies

- Flask: Web framework
- Flask-CORS: Cross-origin resource sharing
- OpenCV: Image processing
- MediaPipe: Body landmark detection
- NumPy: Numerical computing
- Pillow: Image handling

## Configuration

The server can be configured using environment variables:

- `PORT`: Server port (default: 5000)
- `HOST`: Server host (default: 0.0.0.0)
- `DEBUG`: Debug mode (default: False)

## Development

### Adding New Features

1. Add new functionality to the appropriate module
2. Create corresponding API endpoints in `api_server.py`
3. Update `__init__.py` exports
4. Add tests to `test_api.py`

### Testing

Run the test suite:

```bash
python ai-services/test_api.py
```

### Deployment

#### Local Deployment
```bash
python -m ai-services.api_server
```

#### Docker Deployment
```bash
docker build -t mobile-tailor-ai .
docker run -p 5000:5000 mobile-tailor-ai
```

#### Production Deployment
For production deployment, consider using:
- Gunicorn for WSGI server
- Nginx for reverse proxy
- Docker for containerization

## Troubleshooting

### Common Issues

1. **MediaPipe not working**: Ensure you have the latest version and compatible hardware
2. **Image processing errors**: Check image format and size
3. **CORS issues**: Verify Flask-CORS is properly configured

### Logs

Check the server logs for detailed error information:

```bash
# View logs when running locally
python -m ai-services.api_server

# View Docker logs
docker logs <container_id>
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support and questions, please contact the development team or create an issue in the repository.
