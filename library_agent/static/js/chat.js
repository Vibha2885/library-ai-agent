/* ═══════════════════════════════════════════════════════════════
   Library AI Agent — Chat Interface JavaScript
   Handles: Sending messages, rendering AI replies, roadmap modal
═══════════════════════════════════════════════════════════════ */

let isSending = false;
let roadmapModal = null;

// ── Initialization ───────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('userInput');
  if (!input) return;

  // Auto-resize textarea
  input.addEventListener('input', () => autoResize(input));

  // Enter = send, Shift+Enter = newline
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Load previous conversation from session
  loadChatHistory();

  // Initialize Bootstrap modal
  const modalEl = document.getElementById('roadmapModal');
  if (modalEl) roadmapModal = new bootstrap.Modal(modalEl);
});

// ── Load chat history ────────────────────────────────────────────
function loadChatHistory() {
  fetch('/api/chat/history')
    .then(r => r.json())
    .then(data => {
      // Skip the welcome message if there's already history
      if (data.history && data.history.length > 0) {
        // Remove welcome message
        const container = document.getElementById('chatMessages');
        container.innerHTML = '';
        data.history.forEach(msg => appendMessage(msg.role, msg.content, false));
        scrollToBottom();
      }
    })
    .catch(() => {});
}

// ── Send Message ─────────────────────────────────────────────────
function sendMessage() {
  if (isSending) return;

  const input = document.getElementById('userInput');
  const message = input.value.trim();
  if (!message) return;

  input.value = '';
  autoResize(input);
  appendMessage('user', message);
  showTyping(true);
  setSendingState(true);

  fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })
    .then(r => r.json())
    .then(data => {
      showTyping(false);
      setSendingState(false);
      if (data.reply) {
        appendMessage('assistant', data.reply);
      } else if (data.error) {
        appendMessage('assistant', `⚠️ ${data.error}`);
      }
    })
    .catch(err => {
      showTyping(false);
      setSendingState(false);
      appendMessage('assistant', '⚠️ Connection error. Please check your setup and try again.');
      console.error(err);
    });
}

// ── Quick Message ────────────────────────────────────────────────
function sendQuickMessage(text) {
  const input = document.getElementById('userInput');
  input.value = text;
  sendMessage();
}

// ── Append Message to DOM ────────────────────────────────────────
function appendMessage(role, content, animate = true) {
  const container = document.getElementById('chatMessages');
  const isUser = role === 'user';

  const row = document.createElement('div');
  row.className = `message-row ${role}`;
  if (!animate) row.style.animation = 'none';

  const avatarIcon = isUser ? 'bi-person' : 'bi-book-half';
  const renderedContent = isUser ? escapeHtml(content) : marked.parse(content);
  const now = new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' });

  row.innerHTML = `
    <div class="message-avatar"><i class="bi ${avatarIcon}"></i></div>
    <div class="message-bubble">
      <div class="message-content">${renderedContent}</div>
      <div class="message-time">${now}</div>
    </div>
  `;

  container.appendChild(row);
  scrollToBottom();
}

// ── Show/hide typing indicator ────────────────────────────────────
function showTyping(visible) {
  const el = document.getElementById('typingIndicator');
  if (el) {
    el.style.display = visible ? 'flex' : 'none';
    if (visible) scrollToBottom();
  }
}

// ── Scroll chat to bottom ────────────────────────────────────────
function scrollToBottom() {
  const el = document.getElementById('chatMessages');
  if (el) el.scrollTop = el.scrollHeight;
}

// ── Toggle send button state ─────────────────────────────────────
function setSendingState(sending) {
  isSending = sending;
  const btn = document.getElementById('sendBtn');
  const input = document.getElementById('userInput');
  if (btn) {
    btn.disabled = sending;
    btn.innerHTML = sending
      ? '<span class="spinner-border spinner-border-sm"></span>'
      : '<i class="bi bi-send-fill"></i>';
  }
  if (input) input.disabled = sending;
}

// ── Clear Chat ────────────────────────────────────────────────────
function clearChat() {
  if (!confirm('Clear conversation history?')) return;
  fetch('/api/chat/clear', { method: 'POST' })
    .then(() => {
      const container = document.getElementById('chatMessages');
      container.innerHTML = '';
      appendMessage('assistant', '👋 Conversation cleared! How can I help you today?');
    });
}

// ── Sidebar toggle (mobile) ──────────────────────────────────────
function toggleSidebar() {
  const sidebar = document.getElementById('chatSidebar');
  if (sidebar) sidebar.classList.toggle('open');
}

// ── Roadmap Modal ─────────────────────────────────────────────────
function openRoadmapModal() {
  if (roadmapModal) roadmapModal.show();
}

function resetRoadmap() {
  document.getElementById('roadmapForm').style.display = 'block';
  document.getElementById('roadmapResult').style.display = 'none';
  document.getElementById('roadmapFooter').style.display = 'flex';
  document.getElementById('roadmapSubject').value = '';
  document.getElementById('roadmapGoal').value = '';
}

function generateRoadmap() {
  const subject = document.getElementById('roadmapSubject').value.trim();
  if (!subject) {
    showToast('Please enter a subject first.', 'warning');
    return;
  }

  const goal  = document.getElementById('roadmapGoal').value.trim();
  const weeks = parseInt(document.getElementById('roadmapWeeks').value);

  const footer = document.getElementById('roadmapFooter');
  footer.innerHTML = `
    <span class="text-muted small">
      <span class="spinner-border spinner-border-sm me-2"></span>Generating with Granite AI...
    </span>`;

  fetch('/api/roadmap', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ subject, goal, weeks }),
  })
    .then(r => r.json())
    .then(data => {
      if (data.roadmap) {
        document.getElementById('roadmapContent').innerHTML = marked.parse(data.roadmap);
        document.getElementById('roadmapForm').style.display = 'none';
        document.getElementById('roadmapResult').style.display = 'block';
        footer.style.display = 'none';
      } else {
        showToast(data.error || 'Failed to generate roadmap.', 'error');
        resetRoadmap();
      }
    })
    .catch(() => {
      showToast('Connection error.', 'error');
      resetRoadmap();
    });
}

// ── Utility: HTML Escape ─────────────────────────────────────────
function escapeHtml(text) {
  const d = document.createElement('div');
  d.appendChild(document.createTextNode(text));
  return d.innerHTML;
}
