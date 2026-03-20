// ---------------- SPEECH RECOGNITION SETUP ----------------

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition = null;
let recognitionStarted = false;

if (SpeechRecognition) {
    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.lang = 'en-US';
}

// ---------------- INITIALIZE VOICE COMMANDS ----------------

function initializeVoiceCommands() {

    if (!recognition || recognitionStarted) return;

    recognition.onresult = function (event) {

        const command =
            event.results[event.results.length - 1][0].transcript.toLowerCase();

        console.log("Voice command:", command);

        if (command.includes("start detection")) {
            startDetection();
        }
        else if (command.includes("stop detection")) {
            stopDetection();
        }
        else if (command.includes("what time")) {
            speakTime();
        }
    };

    try {
        recognition.start();
        recognitionStarted = true;
        console.log("Speech recognition started");
    } catch (error) {
        console.log("Recognition already running");
    }
}

// ---------------- START DETECTION ----------------

function startDetection() {

    fetch('/start_detection')
        .then(response => response.json())
        .then(data => {

            if (data.status === 'success') {

                const videoFeed = document.getElementById('videoFeed');
                const placeholder = document.getElementById('placeholder');

                if (placeholder) placeholder.style.display = 'none';

                videoFeed.style.display = 'block';
                videoFeed.src = '/video_feed';

                document.getElementById('startBtn').disabled = true;
                document.getElementById('stopBtn').disabled = false;
            }
        })
        .catch(error => console.error("Start error:", error));
}

// ---------------- STOP DETECTION ----------------

function stopDetection() {

    fetch('/stop_detection')
        .then(response => response.json())
        .then(data => {

            if (data.status === 'success') {

                const videoFeed = document.getElementById('videoFeed');
                const placeholder = document.getElementById('placeholder');

                videoFeed.style.display = 'none';

                if (placeholder) placeholder.style.display = 'flex';

                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
            }
        })
        .catch(error => console.error("Stop error:", error));
}

// ---------------- SPEAK TIME ----------------

function speakTime() {
    const now = new Date();
    const utterance =
        new SpeechSynthesisUtterance("The time is " + now.toLocaleTimeString());
    speechSynthesis.speak(utterance);
}

// ---------------- PAGE LOAD ----------------

document.addEventListener('DOMContentLoaded', function () {

    initializeVoiceCommands();

    // Add placeholder dynamically
    const videoContainer = document.querySelector('.video-container');

    const placeholder = document.createElement('div');
    placeholder.id = 'placeholder';
    placeholder.style.display = 'flex';
    placeholder.style.height = '400px';
    placeholder.style.alignItems = 'center';
    placeholder.style.justifyContent = 'center';
    placeholder.innerHTML =
        `<p>Click "Start Detection" or say "Start Detection" to begin</p>`;

    videoContainer.appendChild(placeholder);
});