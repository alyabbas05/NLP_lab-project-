/* static/script.js – Chat UI logic */

const chatBox  = document.getElementById('chatBox');
const chatForm = document.getElementById('chatForm');
const msgInput = document.getElementById('msgInput');
const sendBtn  = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');
const chips    = document.querySelectorAll('.chip');

// ── Error Toast Helpers ──────────────────────────────────────────────────────

function showErrorToast(message) {
  const toast = document.getElementById('errorToast');
  const toastMsg = document.getElementById('toastMessage');
  toastMsg.textContent = message;
  toast.style.display = 'flex';
  
  // Auto-hide after 5 seconds
  setTimeout(hideErrorToast, 5000);
}

function hideErrorToast() {
  const toast = document.getElementById('errorToast');
  toast.style.display = 'none';
}

// ── Helpers ──────────────────────────────────────────────────────────────────

function scrollToBottom() {
  chatBox.scrollTo({ top: chatBox.scrollHeight, behavior: 'smooth' });
}

function appendMessage(text, role) {
  const msgDiv = document.createElement('div');
  msgDiv.className = `msg ${role}-msg`;

  if (role === 'bot') {
    const icon = document.createElement('div');
    icon.className = 'bot-icon';
    icon.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"
      viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10
               10-4.48 10-10S17.52 2 12 2zm-1 15v-4H7l5-8v4h4l-5 8z"/>
    </svg>`;
    msgDiv.appendChild(icon);
  }

  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  msgDiv.appendChild(bubble);

  chatBox.appendChild(msgDiv);
  scrollToBottom();
  return msgDiv;
}

function showTyping() {
  const msgDiv = document.createElement('div');
  msgDiv.className = 'msg bot-msg';
  msgDiv.id = 'typingIndicator';

  const icon = document.createElement('div');
  icon.className = 'bot-icon';
  icon.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"
    viewBox="0 0 24 24" fill="currentColor">
    <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10
             10-4.48 10-10S17.52 2 12 2zm-1 15v-4H7l5-8v4h4l-5 8z"/>
  </svg>`;

  const bubble = document.createElement('div');
  bubble.className = 'bubble typing-indicator';
  bubble.innerHTML = '<span></span><span></span><span></span>';

  msgDiv.appendChild(icon);
  msgDiv.appendChild(bubble);
  chatBox.appendChild(msgDiv);
  scrollToBottom();
}

function hideTyping() {
  const indicator = document.getElementById('typingIndicator');
  if (indicator) indicator.remove();
}

function setLoading(loading) {
  sendBtn.disabled = loading;
  msgInput.disabled = loading;
}

// ── Send message ──────────────────────────────────────────────────────────────

async function sendMessage(text) {
  const msg = text.trim();
  if (!msg) return;

  // Hide chips after first message
  const suggestionsEl = document.getElementById('suggestions');
  if (suggestionsEl) suggestionsEl.style.display = 'none';

  appendMessage(msg, 'user');
  msgInput.value = '';
  setLoading(true);
  showTyping();

  try {
    const formData = new FormData();
    formData.append('msg', msg);

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 30000); // 30s timeout

    const res = await fetch('/chat', {
      method: 'POST',
      body: formData,
      signal: controller.signal,
    });

    clearTimeout(timeoutId);
    hideTyping();

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      const errMsg = err.answer || 'Something went wrong. Please try again.';
      appendMessage(errMsg, 'bot');
      showErrorToast(errMsg);
      return;
    }

    const data = await res.json();
    const answer = data.answer || 'No response received.';
    
    if (answer) {
      appendMessage(answer, 'bot');
    } else {
      showErrorToast('Received empty response from server');
      appendMessage('I received an empty response. Please try again.', 'bot');
    }

  } catch (err) {
    hideTyping();
    
    let errorMsg = 'Network error — please check your connection and try again.';
    
    if (err.name === 'AbortError') {
      errorMsg = 'Request timeout — the server took too long to respond. Please try again.';
    } else if (!navigator.onLine) {
      errorMsg = 'You appear to be offline. Please check your internet connection.';
    }
    
    appendMessage(errorMsg, 'bot');
    showErrorToast(errorMsg);
    console.error('[chat] Error:', err);

  } finally {
    setLoading(false);
    msgInput.focus();
  }
}

// ── Events ────────────────────────────────────────────────────────────────────

chatForm.addEventListener('submit', (e) => {
  e.preventDefault();
  sendMessage(msgInput.value);
});

// Suggestion chips
chips.forEach((chip) => {
  chip.addEventListener('click', () => {
    sendMessage(chip.dataset.msg);
  });
});

// Clear conversation
clearBtn.addEventListener('click', async () => {
  if (!confirm('Clear conversation history?')) return;
  
  // Clear visual history
  while (chatBox.children.length > 1) {
    chatBox.removeChild(chatBox.lastChild);
  }
  // Show chips again
  const suggestionsEl = document.getElementById('suggestions');
  if (suggestionsEl) suggestionsEl.style.display = 'flex';

  // Clear server-side session
  try {
    await fetch('/chat', {
      method: 'POST',
      body: (() => { const f = new FormData(); f.append('msg', '__clear__'); return f; })(),
    });
  } catch (_) { /* ignore */ }
});

// Optional: Focus input on page load
window.addEventListener('load', () => {
  msgInput.focus();
});

// Auto-focus input on load
window.addEventListener('load', () => msgInput.focus());
