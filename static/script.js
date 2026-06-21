document.addEventListener('DOMContentLoaded', () => {
  // Unique session id – use a fixed one or generate
  let sessionId = 'affan_sess_' + Date.now();

  const chatBox = document.getElementById('chat-box');
  const userInput = document.getElementById('user-input');
  const sendBtn = document.getElementById('send-btn');
  const clearBtn = document.getElementById('clear-btn');
  const typingIndicator = document.getElementById('typing-indicator');

  // Auto-resize textarea
  userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 150) + 'px';
  });

  // Send on Enter, Shift+Enter for new line
  userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  sendBtn.addEventListener('click', sendMessage);
  clearBtn.addEventListener('click', clearChat);

  async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    // Add user bubble
    appendMessage('user', message);
    userInput.value = '';
    userInput.style.height = 'auto';

    // Disable input & show typing
    setInputState(false);
    showTyping(true);

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, session_id: sessionId })
      });

      if (!response.ok) throw new Error('Server error');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let aiBubble = null;
      let fullText = '';
      let firstToken = true;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value, { stream: true });
        const lines = chunk.split('\n').filter(line => line.trim() !== '');

        for (const line of lines) {
          try {
            const data = JSON.parse(line);
            if (data.error) {
              showError(data.error);
              continue;
            }
            if (data.token) {
              if (firstToken) {
                // Hide typing indicator and create AI bubble
                showTyping(false);
                aiBubble = createAIBubble();
                firstToken = false;
              }
              fullText += data.token;
              // Show raw text incrementally
              aiBubble.textContent = fullText;
              // Auto-scroll
              chatBox.scrollTop = chatBox.scrollHeight;
            }
          } catch (e) {
            console.warn('Invalid JSON line:', line);
          }
        }
      }

      // After stream ends, convert to HTML if we have an AI bubble
      if (aiBubble) {
        const html = marked.parse(fullText);
        aiBubble.innerHTML = html;
        // Render LaTeX
        renderMathInElement(aiBubble, {
          delimiters: [
            { left: '$$', right: '$$', display: true },
            { left: '$', right: '$', display: false }
          ]
        });
      }
    } catch (err) {
      showError('Connection lost. Please try again.');
    } finally {
      setInputState(true);
      showTyping(false);
    }
  }

  function appendMessage(role, text) {
    const div = document.createElement('div');
    div.className = role === 'user' ? 'user-msg' : 'ai-msg';
    if (role === 'user') {
      div.textContent = text;
    } else {
      div.innerHTML = marked.parse(text);
      renderMathInElement(div, {
        delimiters: [
          { left: '$$', right: '$$', display: true },
          { left: '$', right: '$', display: false }
        ]
      });
    }
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
    return div;
  }

  function createAIBubble() {
    const div = document.createElement('div');
    div.className = 'ai-msg';
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
    return div;
  }

  function showTyping(show) {
    typingIndicator.classList.toggle('hidden', !show);
  }

  function setInputState(enabled) {
    userInput.disabled = !enabled;
    sendBtn.disabled = !enabled;
  }

  function showError(msg) {
    const banner = document.createElement('div');
    banner.className = 'error-banner';
    banner.textContent = msg;
    document.body.appendChild(banner);
    setTimeout(() => banner.remove(), 4000);
  }

  function clearChat() {
    // Reset session
    sessionId = 'affan_sess_' + Date.now();
    chatBox.innerHTML = '';
    // Re-add welcome message
    const welcome = document.createElement('div');
    welcome.className = 'ai-msg';
    welcome.textContent = "👋 Hey Affan! I'm NOVA, your Socratic tutor. Ask me anything – math, physics, coding. I'll guide, not just answer.";
    chatBox.appendChild(welcome);
  }
});