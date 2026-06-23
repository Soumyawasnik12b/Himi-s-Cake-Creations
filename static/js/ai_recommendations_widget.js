/* Lightweight Recommendations loader: calls /api/ai/recommendations/simple and renders cards. */

(function () {
  const root = document.querySelector('[data-ai-recs-root]');
  if (!root) return;

  const cakeId =
    root.getAttribute('data-cake-id') || root.getAttribute('data-ai-recs-cake-id');
  const list = root.querySelector('[data-ai-recs-list]');
  const loader = root.querySelector('[data-ai-recs-loading]');
  const limit = parseInt(root.getAttribute('data-ai-recs-limit') || '6', 10);

  // Simple shuffle helper (Fisher–Yates)
  function shuffleArray(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  // Fallback pool: uses known image filenames you already have in /static/images/.
  // These are used only when the API fails or returns empty.
  // Note: names/descriptions are intentionally generic to avoid needing server data.
  const fallbackPool = [
    {
      id: 'fallback-1',
      name: 'Chef’s Special',
      description: 'A crowd favorite pick',
      price: 799,
      image: 'Strawberry Cheesecake.jpg',
      category: 'birthday',
      reason: 'Recommended',
    },
    {
      id: 'fallback-2',
      name: 'Chocolate Dream',
      description: 'Rich and indulgent',
      price: 899,
      image: 'Classic Chocolate.jpg',
      category: 'festive',
      reason: 'Recommended',
    },
    {
      id: 'fallback-3',
      name: 'Velvet Red',
      description: 'Soft, flavorful, and loved',
      price: 999,
      image: 'Red Velvet.jpg',
      category: 'birthday',
      reason: 'Recommended',
    },
    {
      id: 'fallback-4',
      name: 'Nutty Delight',
      description: 'Creamy with a perfect crunch',
      price: 849,
      image: 'Nutella Hazelnut.jpg',
      category: 'festive',
      reason: 'Recommended',
    },
    {
      id: 'fallback-5',
      name: 'Blueberry Burst',
      description: 'Fresh, fruity, and bright',
      price: 949,
      image: 'Blueberry Cream.jpg',
      category: 'birthday',
      reason: 'Recommended',
    },
    {
      id: 'fallback-6',
      name: 'Caramel Classic',
      description: 'Sweet caramel notes',
      price: 879,
      image: 'Caramel Creme.jpg',
      category: 'anniversary',
      reason: 'Recommended',
    },
    {
      id: 'fallback-7',
      name: 'Minty Fresh',
      description: 'Cool flavor, happy mood',
      price: 829,
      image: 'Matcha Magic (12 pcsbox).jpg',
      category: 'festive',
      reason: 'Recommended',
    },
    {
      id: 'fallback-8',
      name: 'Fruit Fiesta',
      description: 'Exotic and refreshing',
      price: 969,
      image: 'Exotic Fruit Fusion (12 pcsbox).jpg',
      category: 'wedding',
      reason: 'Recommended',
    },
  ];

  // Render cards for a given list of items
  function renderCards(items) {
    if (!list) return;

    const safeItems = (items || []).slice(0, limit);
    const cards = safeItems
      .map((c) => {
        const img = c.image
          ? `/static/images/${c.image}`
          : '/static/images/cake-placeholder.jpg';
        const name = (c.name || '').replace(/</g, '<');
        const desc = (c.description || '').replace(/</g, '<');
        const category = c.category || '';
        const id = c.id;
        const href = id
          ? `/gallery/${encodeURIComponent(category)}/cake/${encodeURIComponent(id)}`
          : '#';

        return `
          <div class="col-lg-4 col-md-6 mb-3">
            <div class="card h-100 shadow-sm">
              <img src="${img}" class="card-img-top" style="height:220px;object-fit:cover" alt="${name}" onerror="this.src='/static/images/cake-placeholder.jpg'" />
              <div class="card-body">
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <h6 class="mb-0">${name}</h6>
                  <span class="badge bg-success">₹${c.price ?? ''}</span>
                </div>
                <div class="text-muted" style="font-size:.9rem">${desc}</div>
                <div class="mt-2">
                  <a href="${href}" class="btn btn-primary btn-sm w-100">Order Now</a>
                </div>
                <div class="mt-2 text-end small text-muted">${
                  c.reason || 'Recommended'
                }</div>
              </div>
            </div>
          </div>
        `;
      })
      .join('');
    // Wrap in a Bootstrap row so these col-* cards layout correctly in a grid.
    list.innerHTML = `<div class="row g-3">${cards}</div>`;
  }

  let currentRecs = [];
  let shuffleTimer = null;

  async function loadRecs() {
    if (loader) loader.style.display = 'block';
    if (list) list.innerHTML = '';

    try {
      const url = new URL('/api/ai/recommendations/simple', window.location.origin);
      if (cakeId) url.searchParams.set('cake_id', cakeId);
      url.searchParams.set('limit', limit);

      const res = await fetch(url.toString());
      const raw = await res.text();
      let data;
      try {
        data = JSON.parse(raw);
      } catch (e) {
        data = null;
      }

      if (!res.ok) throw new Error(`HTTP ${res.status}: ${raw?.slice(0, 300)}`);
      if (!data || !data.success)
        throw new Error(`Bad JSON/response: ${raw?.slice(0, 300)}`);

      const recs = data.recommendations || [];
      currentRecs = recs.length ? recs : shuffleArray(fallbackPool);

      // Always render something; never show "No recommendations right now."
      renderCards(shuffleArray(currentRecs));
    } catch (e) {
      console.error('AI recs failed:', e);
      currentRecs = shuffleArray(fallbackPool);
      renderCards(currentRecs);
    } finally {
      if (loader) loader.style.display = 'none';
    }
  }

  function startShuffleLoop() {
    if (shuffleTimer) return;

    // Shuffle every 3 minutes, client-side only.
    shuffleTimer = window.setInterval(() => {
      if (!root.isConnected) return;
      if (!currentRecs || !currentRecs.length) return;

      // Shuffle the entire pool we currently have (API results or fallback pool),
      // then render the top `limit` items.
      renderCards(shuffleArray(currentRecs));
    }, 180000);
  }

  document.addEventListener('DOMContentLoaded', async () => {
    // Initial render (API will attempt; fallback will be used on failure/empty).
    await loadRecs();
    startShuffleLoop();
  });
})();

