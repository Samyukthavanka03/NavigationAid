from flask import Flask, render_template, Response, jsonify
from imutils.video import VideoStream
from ultralytics import YOLO
import cv2
import time
import threading
import queue
import pyttsx3
import torch

app = Flask(__name__)

vs = None
is_detecting = False
model = None
object_states = {}

# ---------------- SPEECH ----------------
engine = pyttsx3.init()
engine.setProperty('rate', 160)
speech_queue = queue.Queue()

def speech_worker():
    while True:
        text = speech_queue.get()
        if text is None:
            break
        engine.say(text)
        engine.runAndWait()
        speech_queue.task_done()

threading.Thread(target=speech_worker, daemon=True).start()

def speak(text):
    speech_queue.put(text)

# ---------------- LOAD MODEL ----------------
def load_model():
    global model
    if model is None:
        model = YOLO("yolov8n.pt")
        model.to("cuda" if torch.cuda.is_available() else "cpu")

# ---------------- DISTANCE ----------------
def estimate_distance(box_width):
    if box_width <= 0:
        return 0
    KNOWN_WIDTH = 0.5
    FOCAL_LENGTH = 700
    return round((KNOWN_WIDTH * FOCAL_LENGTH) / box_width, 2)

# ---------------- DETECTION ----------------
def detect_objects(frame):
    global object_states

    dangerous_objects = [
        "knife", "scissors", "fork",
        "car", "bus", "truck",
        "motorcycle", "train"
    ]

    results = model(frame, verbose=False)
    detected_labels = {}

    for result in results:
        for box in result.boxes:

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])
            cls = int(box.cls[0])
            label = model.names[cls]

            if conf < 0.5:
                continue

            # ---- Distance ----
            box_width = x2 - x1
            distance = estimate_distance(box_width)

            if distance < 1.5:
                state = "Near"
                color = (0, 0, 255)
            elif distance < 3:
                state = "Medium"
                color = (0, 255, 255)
            else:
                state = "Far"
                color = (0, 255, 0)

            detected_labels[label] = state

            # ---- Draw box ----
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.rectangle(frame, (x1, y1 - 40), (x2, y1), color, -1)

            cv2.putText(frame,
                        f"{label} | {distance}m | {state}",
                        (x1 + 5, y1 - 15),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 0, 0),
                        2)

    # -------- SPEAKING LOGIC --------
    for label, state in detected_labels.items():

        prev_state = object_states.get(label)

        # Speak when new object appears
        if prev_state is None:
            speak(f"{label} detected at {state} distance")

        # Speak when distance changes
        elif prev_state != state:
            speak(f"{label} is now at {state} distance")

        # Extra danger alert
        if label in dangerous_objects and state != "Far":
            speak(f"Warning! {label} nearby")

        object_states[label] = state

    # Remove objects that disappeared
    for label in list(object_states.keys()):
        if label not in detected_labels:
            del object_states[label]

    return frame
# ---------------- STREAM ----------------
def generate_frames():
    global vs, is_detecting

    while is_detecting:
        frame = vs.read()
        if frame is None:
            continue

        frame = detect_objects(frame)

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               frame + b'\r\n')

# ---------------- ROUTES ----------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start_detection')
def start_detection():
    global vs, is_detecting, object_states

    if not is_detecting:
        load_model()
        vs = VideoStream(src=0).start()
        time.sleep(2)
        is_detecting = True
        object_states.clear()

    return jsonify({'status': 'success'})

@app.route('/stop_detection')
def stop_detection():
    global vs, is_detecting

    is_detecting = False
    if vs:
        vs.stop()
        vs = None

    return jsonify({'status': 'success'})

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)