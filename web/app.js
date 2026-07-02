const messages = document.querySelector("#messages");
const form = document.querySelector("#chat-form");
const input = document.querySelector("#message-input");
const statusBadge = document.querySelector("#status");
const RASA_ENDPOINT = "http://localhost:5005/webhooks/rest/webhook";

function addMessage(text, sender) {
  const row = document.createElement("div");
  row.className = `message ${sender}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  row.appendChild(bubble);
  messages.appendChild(row);
  messages.scrollTop = messages.scrollHeight;
}

async function sendMessage(text) {
  addMessage(text, "user");
  input.value = "";
  statusBadge.textContent = "online";
  statusBadge.classList.add("online");

  try {
    const response = await fetch(RASA_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sender: "web-user", message: text })
    });

    if (!response.ok) {
      throw new Error(`ForYou HTTP ${response.status}`);
    }

    const replies = await response.json();
    if (!replies.length) {
      addMessage("ForYou chưa có câu trả lời tốt cho câu này. Bạn thử nói rõ hơn về gu phim nhé.", "bot");
    }
    replies.forEach((reply) => addMessage(reply.text || "", "bot"));
  } catch (error) {
    statusBadge.textContent = "offline";
    statusBadge.classList.remove("online");
    addMessage("Chưa kết nối được ForYou Server. Bạn kiểm tra hai terminal chạy Action Server và API Server nhé.", "bot");
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (text) {
    sendMessage(text);
  }
});

document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    sendMessage(button.dataset.prompt);
  });
});

document.querySelectorAll(".panel-toggle").forEach((button) => {
  button.addEventListener("click", () => {
    button.closest(".browse-panel").classList.toggle("open");
  });
});
