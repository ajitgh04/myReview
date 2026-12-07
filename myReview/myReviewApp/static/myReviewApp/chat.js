(() => {
  const panel = document.getElementById("aiChatPanel");
  const toggle = document.getElementById("chatToggle");
  const close = document.getElementById("chatClose");
  const form = document.getElementById("chatForm");
  const input = document.getElementById("chatInput");
  const log = document.getElementById("chatLog");

  if (!panel || !toggle || !close || !form || !input || !log) return;

  const conversation = [];
  let busy = false;

  function addMessage(content, role, isError = false) {
    const bubble = document.createElement("div");
    bubble.className = `chat-message chat-message-${role}${isError ? " chat-message-error" : ""}`;
    bubble.textContent = content;
    log.appendChild(bubble);
    log.scrollTop = log.scrollHeight;
  }

  function setOpen(open) {
    panel.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    if (open) input.focus();
    else toggle.focus();
  }

  function cookieValue(name) {
    const prefix = `${name}=`;
    const cookie = document.cookie.split("; ").find((item) => item.startsWith(prefix));
    return cookie ? decodeURIComponent(cookie.slice(prefix.length)) : "";
  }

  addMessage(
    "Hi! I’m the AI assistant for Ajit’s portfolio. Ask me about Python, Django, AI/ML, or the work featured here.",
    "assistant",
  );
  toggle.addEventListener("click", () => setOpen(panel.hidden));
  close.addEventListener("click", () => setOpen(false));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const content = input.value.trim();
    if (!content || busy) return;

    if (conversation.length >= 10) conversation.splice(0, conversation.length - 8);
    conversation.push({ role: "user", content });
    addMessage(content, "user");
    input.value = "";
    busy = true;
    input.disabled = true;
    form.querySelector("button").disabled = true;

    try {
      const response = await fetch(form.dataset.chatUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": cookieValue("csrftoken"),
        },
        body: JSON.stringify({ messages: conversation }),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "The assistant couldn't reply. Please try again.");
      conversation.push({ role: "assistant", content: result.reply });
      addMessage(result.reply, "assistant");
    } catch (error) {
      addMessage(error.message || "The assistant couldn't reply. Please try again.", "assistant", true);
    } finally {
      busy = false;
      input.disabled = false;
      form.querySelector("button").disabled = false;
      input.focus();
    }
  });
})();
