// Voice recognition setup
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
const recognition = new SpeechRecognition();
recognition.continuous = true;
recognition.lang = 'en-US';
// Time and battery status
let batteryInterval;
// Voice command initialization
function initializeVoiceCommands() {
recognition.onresult = (event) => {
const command = event.results[event.results.length - 1][0].transcript.toLowerCase();
if (command.includes('start detection')) {
startDetection();
} else if (command.includes('stop detection')) {
stopDetection();
} else if (command.includes('what time')) {
speakTime();
} else if (command.includes('battery status') || command.includes('check battery')) {
checkAndSpeakBattery();
}
};
recognition.start();
}
// Add battery check button and function
function addBatteryButton() {
const batteryBtn = document.createElement('button');
batteryBtn.id = 'batteryBtn';
batteryBtn.textContent = 'Check Battery';
batteryBtn.onclick = checkAndSpeakBattery;
document.querySelector('.controls').appendChild(batteryBtn);
}
async function checkAndSpeakBattery() {
if ('getBattery' in navigator) {
const battery = await navigator.getBattery();
const percentage = Math.round(battery.level * 100);
const status = battery.charging ? 'and charging' : 'and not charging';
speak(`Battery is at ${percentage} percent ${status}`);
}
}
// Update the keyboard event listener
document.addEventListener('keydown', (event) => {
// Handle Space bar for start/stop
if (event.code === 'Space') {
event.preventDefault();
if (!document.getElementById('startBtn').disabled) {
startDetection();
} else {
stopDetection();
}
}
// Handle Escape key for forced stop
if (event.code === 'Escape') {
event.preventDefault();
if (!document.getElementById('startBtn').disabled) {
return; // Already stopped
}
stopDetection();
speak("Detection stopped by keyboard interrupt");
}
});
function stopDetection() {
// Immediately stop camera access
if (window.stream) {
window.stream.getTracks().forEach(track => {
track.stop();
track.enabled = false;
});
window.stream = null;
}
fetch('/stop_detection')
.then(response => response.json())
.then(data => {
if (data.status === 'success') {
const videoFeed = document.getElementById('videoFeed');
videoFeed.style.display = 'none';
const placeholder = document.getElementById('placeholder');
placeholder.style.display = 'block';
document.getElementById('startBtn').disabled = false;
document.getElementById('stopBtn').disabled = true;
stopBatteryMonitoring();
}
})
.catch(error => {
console.error('Error:', error);
alert('Failed to stop detection');
});
}
function startDetection() {
fetch('/start_detection')
.then(response => response.json())
.then(data => {
if (data.status === 'success') {
const videoFeed = document.getElementById('videoFeed');
const placeholder = document.getElementById('placeholder');
placeholder.style.display = 'none';
videoFeed.style.display = 'block';
videoFeed.src = '/video_feed';
// Store stream reference
navigator.mediaDevices.getUserMedia({ video: true })
.then(stream => {
window.stream = stream;
});
document.getElementById('startBtn').disabled = true;
document.getElementById('stopBtn').disabled = false;
startBatteryMonitoring();
}
})
.catch(error => {
console.error('Error:', error);
alert('Failed to start detection');
});
}
// Add this at the end of your DOMContentLoaded event listener
document.addEventListener('DOMContentLoaded', () => {
initializeVoiceCommands();
addTimeButton();
addBatteryButton();
// Add placeholder div
const videoContainer = document.querySelector('.video-container');
const placeholder = document.createElement('div');
placeholder.id = 'placeholder';
placeholder.innerHTML = `
<div class="camera-icon">
<div class="lens"></div>
</div>
<p>Click "Start Detection" or say "Start Detection" to begin</p>
`;
videoContainer.appendChild(placeholder);
});
// Battery monitoring
async function startBatteryMonitoring() {
if ('getBattery' in navigator) {
const batteryStatus = document.createElement('div');
batteryStatus.id = 'batteryStatus';
document.querySelector('.controls').appendChild(batteryStatus);
batteryInterval = setInterval(async () => {
const battery = await navigator.getBattery();
const percentage = Math.round(battery.level * 100);
batteryStatus.textContent = `Battery: ${percentage}%`;
if (percentage <= 20 && !battery.charging) {
speak(`Warning: Battery level is low at ${percentage}%`);
}
}, 60000); // Check every minute
}
}
function stopBatteryMonitoring() {
if (batteryInterval) {
clearInterval(batteryInterval);
const batteryStatus = document.getElementById('batteryStatus');
if (batteryStatus) {
batteryStatus.remove();
}
}
}
// Time functions
function speakTime() {
const now = new Date();
const timeString = now.toLocaleTimeString();
speak(`The current time is ${timeString}`);
}
// Text-to-speech function
function speak(text) {
const utterance = new SpeechSynthesisUtterance(text);
window.speechSynthesis.speak(utterance);
}
// Add time button to interface
function addTimeButton() {
const timeBtn = document.createElement('button');
timeBtn.id = 'timeBtn';
timeBtn.textContent = 'Check Time';
timeBtn.onclick = speakTime;
document.querySelector('.controls').appendChild(timeBtn);
}
// Event listeners
document.addEventListener('DOMContentLoaded', () => {
initializeVoiceCommands();
addTimeButton();
});