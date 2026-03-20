# AI-Based Intelligent Object Detection and Audio Navigation System for the Visually Impaired

This is a real-time AI-based object detection and navigation system developed using Python, Flask, and OpenCV.  
The system assists visually impaired users by detecting objects, estimating their distance, and providing audio feedback.

## Features
- Real-time object detection using webcam  
- Distance estimation of detected objects  
- Voice feedback using text-to-speech  
- Alerts for potentially dangerous objects  
- Dynamic updates based on object movement  
- Simple browser-based interface  

## Technologies Used
- Python  
- Flask  
- OpenCV  
- YOLOv8 (Ultralytics)  
- PyTorch  
- pyttsx3  
- HTML, CSS, JavaScript  

## Model Information
This project uses the YOLOv8 object detection model for accurate and efficient real-time detection.  
The model runs on CPU or GPU depending on system availability.

## How It Works
The Flask backend captures video frames from the webcam.  
Each frame is processed using YOLOv8 to detect objects.  
The system estimates object distance using bounding box dimensions and classifies them as Near, Medium, or Far.  
Detected objects are announced using a text-to-speech engine.  
Additional alerts are provided for potentially dangerous objects.

## Improvements
- Replaced MobileNet-SSD with YOLOv8  
- Added distance estimation logic  
- Implemented real-time audio feedback  
- Introduced alerts for dangerous objects  

## Setup Instructions
1. Install required Python libraries  
2. Download the YOLOv8 model file (`yolov8n.pt`)  
3. Run the application:
   python app.py
4. open the browser and go to:
   http://127.0.0.1:5000

## Disclaimer
This project is developed for academic purposes.  
All third-party libraries and pretrained models belong to their respective authors.
