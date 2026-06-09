const chatWidget = document.querySelector('[data-chat-widget]');
const openButtons = document.querySelectorAll('[data-open-chat]');
const closeButton = document.querySelector('[data-close-chat]');
const messagesEl = document.querySelector('[data-chat-messages]');
const chatForm = document.querySelector('[data-chat-form]');
const quickButtons = document.querySelectorAll('[data-question]');

const history = [];

function openChat() {
  chatWidget.hidden = false;
  setTimeout(() => chatForm.message.focus(), 80);
}

function closeChat() {
  chatWidget.hidden = true;
}

openButtons.forEach((button) => button.addEventListener('click', openChat));
closeButton.addEventListener('click', closeChat);

quickButtons.forEach((button) => {
  button.addEventListener('click', () => {
    openChat();
    submitQuestion(button.dataset.question);
  });
});

chatForm.addEventListener('submit', (event) => {
  event.preventDefault();
  const question = new FormData(chatForm).get('message').trim();
  if (!question) return;
  chatForm.reset();
  submitQuestion(question);
});

function appendMessage(role, html, sources = []) {
  const wrapper = document.createElement('div');
  wrapper.className = `message ${role}`;
  wrapper.innerHTML = html;

  if (role === 'assistant' && sources.length > 0) {
    const sourcesEl = document.createElement('div');
    sourcesEl.className = 'sources';
    sources.slice(0, 4).forEach((source) => {
      const card = document.createElement('div');
      card.className = 'source-card';
      const page = source.page ? `, página ${source.page}` : '';
      card.innerHTML = `<strong>${escapeHTML(source.file_name)}${page}</strong>${escapeHTML(source.snippet)}`;
      sourcesEl.appendChild(card);
    });
    wrapper.appendChild(sourcesEl);
  }

  messagesEl.appendChild(wrapper);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  return wrapper;
}

function appendTyping() {
  return appendMessage('assistant', '<div class="typing" aria-label="Bella está digitando"><span></span><span></span><span></span></div>');
}

async function submitQuestion(question) {
  appendMessage('user', `<p>${escapeHTML(question)}</p>`);
  history.push({ role: 'user', content: question });

  const typing = appendTyping();

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        question,
        chat_history: history.slice(-8),
        top_k: 4,
      }),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({}));
      throw new Error(error.detail || 'Não consegui chamar a API agora.');
    }

    const data = await response.json();
    typing.remove();

    const html = markdownToHTML(data.answer || 'Não consegui montar uma resposta agora.');
    appendMessage('assistant', html, data.sources || []);
    history.push({ role: 'assistant', content: data.answer || '' });
  } catch (error) {
    typing.remove();
    appendMessage(
      'assistant',
      `<p>Desculpa, não consegui responder agora.</p><p class="message-hint">${escapeHTML(error.message)}</p>`
    );
  }
}

function escapeHTML(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function markdownToHTML(markdown) {
  let text = escapeHTML(markdown);

  text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  text = text.replace(/_(.*?)_/g, '<em>$1</em>');

  const lines = text.split('\n');
  let html = '';
  let inList = false;

  for (const rawLine of lines) {
    const line = rawLine.trim();

    if (!line) {
      if (inList) {
        html += '</ul>';
        inList = false;
      }
      continue;
    }

    if (/^[-*]\s+/.test(line)) {
      if (!inList) {
        html += '<ul>';
        inList = true;
      }
      html += `<li>${line.replace(/^[-*]\s+/, '')}</li>`;
      continue;
    }

    if (inList) {
      html += '</ul>';
      inList = false;
    }

    if (/^#{1,3}\s+/.test(line)) {
      html += `<p><strong>${line.replace(/^#{1,3}\s+/, '')}</strong></p>`;
    } else {
      html += `<p>${line}</p>`;
    }
  }

  if (inList) html += '</ul>';
  return html;
}
