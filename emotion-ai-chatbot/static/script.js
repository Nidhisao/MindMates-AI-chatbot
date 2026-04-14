const socket = io();

// LOAD HISTORY
window.onload = () => {
    fetch("/get_history")
        .then(res => res.json())
        .then(data => {
            data.forEach(msg => {
                addMessage(msg.content, msg.role === "user" ? "user" : "bot");
            });
        });

    startCamera();
};

// CAMERA
function startCamera() {
    navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
        document.getElementById("webcam").srcObject = stream;
    })
    .catch(err => console.log("Camera error:", err));
}

// SEND MESSAGE
function sendMessage() {
    let input = document.getElementById("user-input");
    let text = input.value.trim();

    if (!text) return;

    addMessage(text, "user");
    input.value = "";

    socket.emit("send_message", { text: text });
}

// ADD MESSAGE
function addMessage(text, sender) {
    let msg = document.createElement("div");
    msg.className = "message " + sender;
    msg.innerText = text;

    document.getElementById("chat-box").appendChild(msg);
}

// RECEIVE MESSAGE
socket.on("receive_message", (data) => {
    addMessage(data.response, "bot");
    speak(data.response);
    updateEmotionUI(data.emotion);
});

// SPEAK
function speak(text) {
    let speech = new SpeechSynthesisUtterance(text);
    speech.lang = "en-IN";
    window.speechSynthesis.speak(speech);
}

// MIC FIXED 🔥
function startVoice() {
    let SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Voice not supported in this browser");
        return;
    }

    let recognition = new SpeechRecognition();
    recognition.lang = "en-IN";

    recognition.start();

    recognition.onresult = function(event) {
        let text = event.results[0][0].transcript;
        document.getElementById("user-input").value = text;
        sendMessage();
    };
}

// EMOTION UI
function updateEmotionUI(emotion) {
    let label = document.getElementById("emotion-label");
    let current = document.getElementById("current-emotion");

    label.innerText = "Emotion: " + emotion;
    current.innerText = "Current: " + emotion;

    if (emotion === "happy") {
        label.style.color = "lightgreen";
    } else if (emotion === "sad") {
        label.style.color = "skyblue";
    } else {
        label.style.color = "white";
    }
}

// DELETE
function deleteChat() {
    fetch("/delete_chat", { method: "POST" })
        .then(() => {
            document.getElementById("chat-box").innerHTML = "";
        });
}