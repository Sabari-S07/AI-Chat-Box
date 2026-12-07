const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");
const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");
const typing = document.getElementById("typing");
const sendButton = document.getElementById("send-button");
const statusLabel = document.getElementById("status");

fetch("/api/health").then(r => r.json()).then(data => {
  statusLabel.textContent = data.llm_enabled ? "AI assistant ready" : "Demo knowledge base ready";
}).catch(() => statusLabel.textContent = "Local assistant");

function addMessage(text, role) {
  welcome.style.display = "none";
  const row = document.createElement("div");
  row.className = `message ${role}`;
  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "●" : "✚";
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  // textContent prevents HTML/script injection from user or model text.
  bubble.textContent = text;
  row.append(avatar, bubble);
  messages.appendChild(row);
  messages.scrollTop = messages.scrollHeight;
  row.scrollIntoView({behavior:"smooth", block:"end"});
}

async function sendMessage(text) {
  const message = text.trim();
  if (!message || sendButton.disabled) return;
  addMessage(message, "user");
  input.value = "";
  sendButton.disabled = true;
  typing.classList.remove("hidden");
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({message})
    });
    const data = await response.json();
    addMessage(data.reply || "Sorry, something went wrong. Please try again.", "bot");
  } catch (error) {
    addMessage("I couldn't connect to the server. Check that the Flask application is running and try again.", "bot");
  } finally {
    typing.classList.add("hidden");
    sendButton.disabled = false;
    input.focus();
  }
}
form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value);
});
document.querySelectorAll("[data-question]").forEach(button => {
  button.addEventListener("click", () => sendMessage(button.dataset.question));
});
