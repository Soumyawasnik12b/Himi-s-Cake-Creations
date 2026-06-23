// Quick debug helper for AI recommendations.
// Usage: paste into DevTools console on the page where recommendations fail.

(async function () {
  const url = '/api/ai/recommendations/simple?limit=6';
  try {
    const res = await fetch(url, { credentials: 'same-origin' });
    const raw = await res.text();
    console.log('[recs debug] status:', res.status);
    console.log('[recs debug] raw:', raw);
    try {
      console.log('[recs debug] json:', JSON.parse(raw));
    } catch (e) {
      console.log('[recs debug] json parse failed');
    }
  } catch (e) {
    console.error('[recs debug] fetch failed:', e);
  }
})();

