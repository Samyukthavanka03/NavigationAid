from flask import Flask, render_template, Response, jsonify
from imutils.video import VideoStream
import numpy as np
import cv2
import imutils
import time
import pyttsx3
import threading
import os

app = Flask(__name__)

# Define CLASSES and COLORS
CLASSES = [
    "background", "aeroplane", "bicycle", "bird", "boat",
    "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
    "dog", "horse", "motorbike", "person", "pottedplant", "sheep",
    "sofa", "train", "tvmonitor"
]

COLORS = np.random.uniform(0, 255, size=(len(CLASSES), 3))

# Initialize global variables
vs = None
net = None
is_detecting = False

engine = pyttsx3.init()
engine.setProperty('rate', 150)


def speak_detection(label):
    engine.say(label)
    engine.runAndWait()


def load_model():
    global net
    prototxt = os.path.join(
        os.path.dirname(__file__),
        "MobileNetSSD_deploy.prototxt.txt"
    )
    model = os.path.join(
        os.path.dirname(__file__),
        "MobileNetSSD_deploy.caffemodel"
    )
    net = cv2.dnn.readNetFromCaffe(prototxt, model)


def detect_objects(frame):
    frame = imutils.resize(frame, width=600)
    (h, w) = frame.shape[:2]

    resized_image = cv2.resize(frame, (300, 300))
    blob = cv2.dnn.blobFromImage(
        resized_image, 1 / 127.5, (300, 300), 127.5, swapRB=True
    )

    net.setInput(blob)
    predictions = net.forward()
    detections = []

    for i in np.arange(0, predictions.shape[2]):
        confidence = predictions[0, 0, i, 2]

        if confidence > 0.2:
            idx = int(predictions[0, 0, i, 1])
            box = predictions[0, 0, i, 3:7] * np.array([w, h, w, h])
            (startX, startY, endX, endY) = box.astype("int")

            label = f"{CLASSES[idx]}: {confidence * 100:.2f}%"
            detections.append({
                "label": CLASSES[idx],
                "confidence": float(confidence)
            })

            threading.Thread(
                target=speak_detection,
                args=(f"I see a {CLASSES[idx]}",)
            ).start()

            cv2.rectangle(
                frame, (startX, startY), (endX, endY), COLORS[idx], 2
            )

            y = startY - 15 if startY - 15 > 15 else startY + 15
            cv2.putText(
                frame, label, (startX, y),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS[idx], 2
            )

    return frame, detections


def generate_frames():
    global vs, is_detecting

    while True:
        if not is_detecting:
            break

        frame = vs.read()
        if frame is None:
            break

        frame, detections = detect_objects(frame)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n'
        )


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/start_detection')
def start_detection():
    global vs, is_detecting

    try:
        print("Start detection button clicked")

        if not is_detecting:
            print("Loading model...")
            load_model()

            print("Starting camera...")
            vs = VideoStream(src=0).start()
            time.sleep(2.0)

            if vs is None:
                print("Camera not opened")
                return jsonify({'status': 'error'})

            is_detecting = True
            print("Detection started successfully")

        return jsonify({'status': 'success'})

    except Exception as e:
        print("ERROR in start_detection:", e)
        return jsonify({'status': 'error'})



@app.route('/stop_detection')
def stop_detection():
    global vs, is_detecting

    if is_detecting:
        is_detecting = False
        if vs is not None:
            vs.stop()

    return jsonify({'status': 'success'})


@app.route('/video_feed')
def video_feed():
    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


if __name__ == '__main__':
    app.run(debug=True)
