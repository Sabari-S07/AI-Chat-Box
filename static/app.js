const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");
const typing = document.getElementById("typing");
const sendButton = document.getElementById("send-button");
const statusLabel = document.getElementById("status");
const languageSelect = document.getElementById("language-select");
const clearButton = document.getElementById("clear-button");
const voiceButton = document.getElementById("voice-button");
const voiceStatus = document.getElementById("voice-status");
let busy = false;

fetch("/api/health").then(r => r.json()).then(data => {
  statusLabel.textContent = data.llm_enabled ? "AI assistant ready" : "Hospital information mode";
}).catch(() => { statusLabel.textContent = "Connection unavailable"; });

function addMessage(text, role) {
  welcome.hidden = true;
  const row = document.createElement("div");
  row.className = `message ${role}`;
  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "You" : "✚";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  row.append(avatar, bubble);
  messages.appendChild(row);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage(value) {
  const message = value.trim();
  if (!message || busy) return;
  addMessage(message, "user");
  input.value = "";
  busy = true;
  sendButton.disabled = true;
  typing.classList.remove("hidden");
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, language: languageSelect.value })
    });
    const data = await response.json();
    addMessage(data.reply || "Sorry, I couldn't prepare a response.", "bot");
  } catch {
    addMessage("I couldn't connect to CarePoint. Please check your connection and try again.", "bot");
  } finally {
    typing.classList.add("hidden");
    sendButton.disabled = false;
    busy = false;
    input.focus();
  }
}
form.addEventListener("submit", e => { e.preventDefault(); sendMessage(input.value); });
document.querySelectorAll("[data-question]").forEach(b => b.addEventListener("click", () => sendMessage(b.dataset.question)));
clearButton.addEventListener("click", () => { messages.replaceChildren(); welcome.hidden = false; input.focus(); });

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (SpeechRecognition) {
  const recognition = new SpeechRecognition();
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  voiceButton.addEventListener("click", () => {
    recognition.lang = languageSelect.value === "ta" ? "ta-IN" : "en-IN";
    voiceStatus.textContent = "Listening…";
    recognition.start();
  });
  recognition.onresult = e => {
    input.value = e.results[0][0].transcript;
    voiceStatus.textContent = "Voice captured. Press send when ready.";
    input.focus();
  };
  recognition.onerror = () => { voiceStatus.textContent = "Voice input unavailable. Type your question instead."; };
  recognition.onend = () => {
    if (voiceStatus.textContent === "Listening…") voiceStatus.textContent = "Enter to send";
  };
} else {
  voiceButton.disabled = true;
  voiceButton.title = "Voice input is not supported in this browser";
  voiceStatus.textContent = "Voice input is not supported in this browser.";
}
