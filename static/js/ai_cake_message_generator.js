/* Personalized cake message generator JS */

(function () {
  const root = document.querySelector('[data-cake-message-root]');
  if (!root) return;

  const btn = root.querySelector('[data-generate-message]');
  const out = root.querySelector('[data-message-output]');

  const eventInput = root.querySelector('input[name="event"]:checked, select[name="event"]');
  const nameInput = root.querySelector('input[name="message_name"], input[name="name"], input[data-message-name]');
  const fromInput = root.querySelector('input[name="message_from"], input[data-message-from]');
  const toneInput = root.querySelector('select[name="message_tone"], select[data-message-tone]');

  async function generate() {
    if (!out) return;
    const payload = {
      event: (eventInput && eventInput.value) || 'birthday',
      name: (nameInput && nameInput.value) ? nameInput.value.trim() : '',
      from_name: (fromInput && fromInput.value) ? fromInput.value.trim() : '',
      tone: (toneInput && toneInput.value) ? toneInput.value : 'sweet'
    };

    out.value = 'Generating...';
    btn && (btn.disabled = true);

    try {
      const res = await fetch('/api/ai/cake-message/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data && data.success) {
        out.value = data.inscription || '';
        // Also trigger input event so existing preview updates can react
        out.dispatchEvent(new Event('input', { bubbles: true }));
      } else {
        out.value = '';
        alert('Failed to generate message.');
      }
    } catch (e) {
      out.value = '';
      alert('Network error.');
    } finally {
      btn && (btn.disabled = false);
    }
  }

  if (btn) btn.addEventListener('click', generate);
})();

