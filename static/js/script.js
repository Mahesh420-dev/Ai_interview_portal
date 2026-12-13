document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("chat-form");
  if (!form) return;
  const input = document.getElementById("chat-input");
  const messages = document.getElementById("chat-messages");
  const send = document.getElementById("chat-send");

  function addMessage(role, text) {
    const wrapper = document.createElement("div");
    wrapper.className = `message ${role}`;
    const label = document.createElement("b");
    label.textContent = role === "user" ? "You" : "AI Mentor";
    const paragraph = document.createElement("p");
    paragraph.textContent = text;
    wrapper.append(label, paragraph);
    messages.appendChild(wrapper);
    messages.scrollTop = messages.scrollHeight;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message) return;
    addMessage("user", message);
    input.value = "";
    send.disabled = true;
    send.textContent = "Thinking...";
    try {
      const response = await fetch(window.CHAT_API_URL, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({message})
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to get a response.");
      addMessage("bot", data.reply);
    } catch (error) {
      addMessage("bot", `Sorry, ${error.message}`);
    } finally {
      send.disabled = false;
      send.textContent = "Send ↑";
      input.focus();
    }
  });
  messages.scrollTop = messages.scrollHeight;
});
