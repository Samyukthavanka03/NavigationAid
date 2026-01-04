# Navigation Aid for Visually Impaired

This is a browser-based object detection application developed using Python, Flask, and OpenCV.
The system helps visually impaired users by detecting common objects through a camera and providing voice feedback.

## Features
- Real-time object detection using webcam
- Voice feedback for detected objects
- Battery status and current time display
- Simple browser-based interface

## Technologies Used
- Python
- Flask
- OpenCV (DNN module)
- MobileNet-SSD (pretrained model)
- HTML, CSS, JavaScript

## Model Information
This project uses a pretrained MobileNet-SSD model trained on the PASCAL VOC dataset.
The pretrained model is publicly available and used only for educational purposes.

## How It Works
The Flask backend captures video frames from the camera.
Each frame is processed using OpenCV’s DNN module and passed through the MobileNet-SSD model to detect objects.
Detected objects are announced using voice output.

## Disclaimer
This project is created for learning and academic purposes.
All third-party libraries and pretrained models belong to their respective authors.
