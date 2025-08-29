# Mobile Tailor Clone - 3DLook Inspired

A comprehensive web and mobile application for virtual try-on and body measurement using AI and 3D rendering technologies.

## 🚀 Tech Stack

### Frontend
- **React** (Web) + **React Native** (Mobile)
- **Three.js** (3D Rendering)
- **TailwindCSS** (Styling)
- **Material UI** (Component Library)

### Backend
- **FastAPI** (Python Web Framework)
- **MongoDB** (Database)
- **OpenCV** + **MediaPipe** (Computer Vision)

### AI & 3D
- **MediaPipe** (Pose Estimation)
- **SMPL** (3D Human Models)
- **Three.js** (Garment Simulation)

## 📁 Project Structure

```
mobile-tailor-clone/
├── frontend/                 # React Web Application
├── mobile/                   # React Native Mobile App
├── backend/                  # FastAPI Server
├── ai-services/              # AI & Computer Vision Services
├── shared/                   # Shared utilities and types
└── docs/                     # Documentation
```

## 🛠️ Setup Instructions

### Prerequisites
- Node.js (v16+)
- Python (v3.8+)
- MongoDB
- React Native development environment

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd mobile-tailor-clone
   ```

2. **Install Frontend Dependencies**
   ```bash
   cd frontend
   npm install
   ```

3. **Install Mobile Dependencies**
   ```bash
   cd ../mobile
   npm install
   ```

4. **Install Backend Dependencies**
   ```bash
   cd ../backend
   pip install -r requirements.txt
   ```

5. **Install AI Services Dependencies**
   ```bash
   cd ../ai-services
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start Backend Server**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

2. **Start Frontend**
   ```bash
   cd frontend
   npm start
   ```

3. **Start Mobile App**
   ```bash
   cd mobile
   npm start
   ```

4. **Start AI Services**
   ```bash
   cd ai-services
   python main.py
   ```

## 🌐 API Endpoints

- `POST /api/measurements` - Process body measurements
- `GET /api/garments` - Get available garments
- `POST /api/try-on` - Virtual try-on simulation
- `GET /api/3d-models` - Get 3D avatar models

## 📱 Features

- Body measurement extraction from photos
- 3D avatar generation
- Virtual garment try-on
- Cross-platform compatibility (Web + Mobile)
- Real-time 3D rendering

## 🔧 Development

The project uses a microservices architecture with separate services for:
- Web frontend
- Mobile app
- Backend API
- AI processing
- 3D rendering

## 🚀 Deployment

For local testing, use ngrok to expose services:
```bash
ngrok http 8000  # For backend
ngrok http 3000  # For frontend
```

Future deployment can be done on:
- AWS EC2 / ECS
- Google Cloud Platform
- Azure App Service
