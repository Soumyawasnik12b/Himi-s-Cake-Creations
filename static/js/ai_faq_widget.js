/* FAQ assistant widget JS (simple keyword-matching backend). */

(function () {
  const widget = document.querySelector('[data-faq-widget]');
  if (!widget) return;

  const input = widget.querySelector('input[name="faq_message"], textarea[name="faq_message"], input[data-faq-input]');
  const sendBtn = widget.querySelector('[data-faq-send]');
  const messages = widget.querySelector('[data-faq-messages]');

  function addBubble(text, kind) {
    if (!messages) return;
    const el = document.createElement('div');
    el.className = 'faq-bubble ' + (kind === 'user' ? 'faq-user' : 'faq-bot');
    el.textContent = text;
    messages.appendChild(el);
    messages.scrollTop = messages.scrollHeight;
  }

  async function ask() {
    if (!input) return;
    const msg = (input.value || '').trim();
    if (!msg) return;

    addBubble(msg, 'user');
    input.value = '';
    if (sendBtn) sendBtn.disabled = true;

    try {
      const res = await fetch('/api/ai/faq', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg })
      });
      const data = await res.json();
      if (data && data.success) {
        addBubble(data.answer || 'Thanks! I will help with that.', 'bot');
      } else {
        addBubble('Sorry—something went wrong. Try again.', 'bot');
      }
    } catch (e) {
      addBubble('Network error. Please try again.', 'bot');
    } finally {
      if (sendBtn) sendBtn.disabled = false;
    }
  }

  if (sendBtn) sendBtn.addEventListener('click', ask);
  if (input) input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') ask();
  });
})();

