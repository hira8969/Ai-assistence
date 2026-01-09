// frontend/app.js

const API_BASE = "http://localhost:5000"; 

const chatEl = document.getElementById("chat");
const textInput = document.getElementById("textInput");
const sendBtn = document.getElementById("sendBtn");
const voiceBtn = document.getElementById("voiceBtn");
const autoRead = document.getElementById("autoRead");

function appendMessage(text, who="assistant") {
  const div = document.createElement("div");
  div.className = "message " + (who === "user" ? "user" : "assistant");
  div.innerText = text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

async function sendMessage(msg) {
  appendMessage(msg, "user");
  textInput.value = "";
  try {
    const res = await fetch(API_BASE + "/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ message: msg })
    });
    const data = await res.json();
    if (!data.success) {
      appendMessage("Error: " + (data.error || "unknown"), "assistant");
      return;
    }
    appendMessage(data.reply, "assistant");
    if (autoRead.checked) speakText(data.reply);
  } catch (err) {
    appendMessage("Network error: " + err.message, "assistant");
  }
}

sendBtn.addEventListener("click", () => {
  const t = textInput.value.trim();
  if (t) sendMessage(t);
});

textInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendBtn.click();
});

// --- SpeechRecognition (browser) for voice input ---
let recognition;
if (!("webkitSpeechRecognition" in window) && !("SpeechRecognition" in window)) {
  voiceBtn.disabled = true;
  voiceBtn.title = "Browser does not support SpeechRecognition";
} else {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  recognition = new SpeechRecognition();
  recognition.lang = "en-IN"; // you can set "hi-IN" for Hindi or auto-detect
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    sendMessage(transcript);
  };
  recognition.onerror = (event) => {
    console.error("Speech recognition error", event);
    appendMessage("Speech recognition error: " + event.error, "assistant");
  };
}

voiceBtn.addEventListener("click", () => {
  if (!recognition) return;
  try {
    recognition.start();
  } catch (e) {
    console.warn("recognition start error", e);
  }
});

// --- TTS via SpeechSynthesis ---
function speakText(text) {
  if (!("speechSynthesis" in window)) return;
  const utter = new SpeechSynthesisUtterance(text);
  // Set voice lang to match text (optional)
  utter.lang = "en-IN"; // change to "hi-IN" for Hindi, or detect language
  // set some voice properties
  utter.rate = 1; // speed
  utter.pitch = 1;
  window.speechSynthesis.cancel();
  window.speechSynthesis.speak(utter);
}
document.getElementById("sendBtn").addEventListener("click", async () => {
  const userInput = document.getElementById("textInput").value;
  
  let response = await fetch("/chat", {   // ✅ relative path use karo
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: userInput })
  });

  let data = await response.json();
  let chatBox = document.getElementById("chat");

  if (data.success) {
    let reply = document.createElement("div");
    reply.textContent = "🤖 " + data.reply;
    chatBox.appendChild(reply);
  } else {
    alert("Error: " + data.error);
  }
});
// Duplicate recognition code removed to avoid redeclaration error.
// If you need to start recognition or handle results, use the existing 'recognition' instance above.

