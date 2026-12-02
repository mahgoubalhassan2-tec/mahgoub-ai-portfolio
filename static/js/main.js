// تفعيل تأثيرات الظهور عند التمرير
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add("visible");
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.12 });

document.querySelectorAll(".reveal").forEach((element) => revealObserver.observe(element));

// قائمة الهاتف
const menuButton = document.querySelector(".menu-toggle");
const navLinks = document.querySelector(".nav-links");
menuButton?.addEventListener("click", () => navLinks.classList.toggle("nav-open"));
navLinks?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => navLinks.classList.remove("nav-open"));
});

// واجهة المحادثة وإرسال الرسائل إلى Flask ثم n8n
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");
const conversationHistory = [];

function addMessage(text, type) {
  const row = document.createElement("div");
  row.className = `message-row ${type === "user" ? "user-row" : "bot-row"}`;

  if (type !== "user") {
    const avatar = document.createElement("div");
    avatar.className = "message-avatar";
    avatar.textContent = "✳";
    row.appendChild(avatar);
  }

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  // استخدام textContent لمنع تفسير ردود المستخدم كـ HTML
  bubble.textContent = text;
  row.appendChild(bubble);
  chatMessages.appendChild(row);
  chatMessages.scrollTop = chatMessages.scrollHeight;
  return bubble;
}

async function sendMessage(message) {
  if (!message.trim()) return;
  addMessage(message, "user");
  conversationHistory.push({ role: "user", content: message });
  chatInput.value = "";
  chatInput.disabled = true;

  const pending = addMessage("Thinking...", "bot");
  pending.classList.add("typing");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, history: conversationHistory.slice(-10) })
    });
    const data = await response.json();
    pending.textContent = data.reply || "I couldn't generate a response.";
    pending.classList.remove("typing");
    conversationHistory.push({ role: "assistant", content: pending.textContent });
  } catch (error) {
    pending.textContent = "I couldn't connect right now. Please try again.";
    pending.classList.remove("typing");
  } finally {
    chatInput.disabled = false;
    chatInput.focus();
  }
}

chatForm?.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(chatInput.value);
});

document.querySelectorAll(".suggestions button").forEach((button) => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});
