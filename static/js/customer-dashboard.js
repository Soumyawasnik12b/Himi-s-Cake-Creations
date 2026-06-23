/**
 * Premium Customer Dashboard JS - Interactive Features
 * Tabs, AJAX profile edit, order actions, charts, animations
 */

document.addEventListener('DOMContentLoaded', function() {
 // Master menu & tabs functionality
  // Sidebar toggle for mobile (guard: only do custom toggle if a `.sidebar` exists)
  // On the Customer Dashboard, menu is controlled by Bootstrap Offcanvas (`#masterMenuOffcanvas`),
  // so we must not override it.
  const sidebarToggle = document.querySelector('.btn-master-menu');
  const sidebar = document.querySelector('.sidebar');
  if (sidebarToggle && sidebar) {
    const isBootstrapOffcanvas =
      sidebarToggle.hasAttribute('data-bs-toggle') &&
      sidebarToggle.getAttribute('data-bs-toggle') === 'offcanvas';
    if (!isBootstrapOffcanvas) {
      sidebarToggle.addEventListener('click', () => {
        sidebar.classList.toggle('show');
      });
    }
  }

  // Close sidebar when clicking outside on mobile
  document.addEventListener('click', (e) => {
    if (window.innerWidth <= 1200 && sidebar && !sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
      sidebar.classList.remove('show');
    }
  });

  // Enhanced tab switching for sidebar nav + stat cards
  // NOTE: Bootstrap's Tab API is currently throwing `Illegal invocation` in the browser for this page.
  // To keep Orders cards clickable/visible, we avoid calling bootstrap.Tab().show() here.
  // We only handle UI classes directly when needed (Orders pane fallback is handled below).
  document.querySelectorAll('[data-bs-toggle="tab"]').forEach(link => {
    link.addEventListener('click', (e) => {
      const targetSelector = link.dataset.bsTarget;
      if (!targetSelector) return;

      const targetPane = document.querySelector(targetSelector);
      if (!targetPane) return;

      // Only apply manual activation for the Orders pane to avoid breaking other Bootstrap tabs.
      if (targetSelector === '#orders-content') {
        e.preventDefault();

        // Activate the target pane
        const tabContent = targetPane.closest('.tab-content') || document;
        const allPanes = tabContent.querySelectorAll('.tab-pane');
        allPanes.forEach(p => p.classList.remove('show', 'active'));
        targetPane.classList.add('show', 'active');

        // Mark corresponding tab link active (best-effort)
        document.querySelectorAll('[data-bs-toggle="tab"]').forEach(l => l.classList.remove('active'));
        link.classList.add('active');

        // Close sidebar on mobile (only if custom sidebar exists)
        if (window.innerWidth <= 1200 && sidebar) sidebar.classList.remove('show');
      }
    });
  });

  // Fallback click handling for "Active Orders" / "Delivered Orders" cards
  // (Fixes cases where Bootstrap tab activation doesn't show the orders pane)
  const ordersContent = document.getElementById('orders-content');
  const activeOrdersCard = document.getElementById('activeOrdersCard');

  if (ordersContent && activeOrdersCard) {
    activeOrdersCard.addEventListener('click', () => {
      ordersContent.scrollIntoView({ behavior: 'smooth', block: 'start' });
      ordersContent.classList.add('orders-highlight');
      setTimeout(() => ordersContent.classList.remove('orders-highlight'), 2000);
    });
  }

  // Delivered Orders filtering (ensure the delivered card shows only delivered orders)
  // Profile page: Delivered stat-card has data-orders-status="Delivered"
  const deliveredCards = document.querySelectorAll('[data-orders-status="Delivered"]');
  if (ordersContent && deliveredCards.length) {
    deliveredCards.forEach(card => {
      card.addEventListener('click', () => {
        console.log('[CustomerDashboard] Delivered filter clicked');

        // Visual cue so changes are immediately obvious
        ordersContent.style.outline = '4px solid rgba(16, 185, 129, 0.45)';
        setTimeout(() => {
          ordersContent.style.outline = '';
        }, 1200);

        // Show only delivered cards.
        // We reset first so the filter doesn't get "stuck".
        const orderCards = ordersContent.querySelectorAll('.order-card');
        orderCards.forEach(oc => { oc.style.display = ''; });

        orderCards.forEach(oc => {
          const badge = oc.querySelector('.status-badge');
          const badgeText = (badge?.textContent || '').toLowerCase();

          // Primary signal: badge text
          const isDeliveredByText = badgeText.includes('delivered');

          // Fallback signal: template assigns bg-success for delivered
          const isDeliveredByClass = badge?.classList?.contains('bg-success') === true;

          const shouldShow = isDeliveredByText || isDeliveredByClass;
          oc.style.display = shouldShow ? '' : 'none';
        });

        // Optional: also show a quick toast if available
        try { showToast('Showing Delivered Orders', 'success'); } catch (err) {}

        ordersContent.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
  }

  // If user clicks back to "Active Orders" we restore all cards to prevent "stuck" filtering.
  if (ordersContent && activeOrdersCard) {
    activeOrdersCard.addEventListener('click', () => {
      const orderCards = ordersContent.querySelectorAll('.order-card');
      orderCards.forEach(oc => (oc.style.display = ''));
    });
  }

  // Any stat card targeting #orders-content
  document.querySelectorAll('[data-bs-target="#orders-content"]').forEach(el => {
    el.addEventListener('click', (e) => {
      if (!ordersContent) return;
      e.preventDefault();

      // Manually activate the orders pane (no bootstrap.Tab() calls)
      const tabContent = ordersContent.closest('.tab-content') || document;
      const allPanes = tabContent.querySelectorAll('.tab-pane');
      allPanes.forEach(p => p.classList.remove('show', 'active'));
      ordersContent.classList.add('show', 'active');

      // Update active link class
      document.querySelectorAll('[data-bs-toggle="tab"]').forEach(l => l.classList.remove('active'));
      el.classList.add('active');

      // Always scroll so user sees details
      ordersContent.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });


  // Status filter for orders
  const statusFilter = document.getElementById('statusFilter');
  if (statusFilter) {
    statusFilter.addEventListener('change', function() {
      const selectedStatus = this.value;
      document.querySelectorAll('.order-row').forEach(row => {
        const rowStatus = row.dataset.status;
        row.style.display = selectedStatus === '' || rowStatus === selectedStatus ? '' : 'none';
      });
    });
  }

  // Quick actions animations
  document.querySelectorAll('.action-card').forEach(card => {
    card.addEventListener('mouseenter', () => {
      card.style.transform = 'translateY(-10px) scale(1.02)';
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = 'translateY(0) scale(1)';
    });
  });

  // Tab activation
  document.querySelectorAll('.nav-link[data-bs-toggle="tab"]').forEach(link => {
    link.addEventListener('shown.bs.tab', function (e) {
      // Update active nav
      document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
      link.classList.add('active');
      
      // Load tab content if AJAX
      const target = document.querySelector(e.target.getAttribute('href'));
      if (target && target.dataset.lazy === 'true') {
        target.innerHTML = '<div class="text-center p-5"><div class="spinner-border text-primary" role="status"></div><div class="mt-2">Loading...</div></div>';
        // Simulate load
        setTimeout(() => {
          target.innerHTML = '<p>Content loaded!</p>';
        }, 800);
      }
    });
  });

  // Profile form AJAX save
  const profileForm = document.getElementById('profileForm');
  if (profileForm) {
    profileForm.addEventListener('submit', async function(e) {
      e.preventDefault();
      
      const formData = new FormData(profileForm);
      const submitBtn = profileForm.querySelector('button[type="submit"]');
      const originalText = submitBtn.innerHTML;
      
      submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Saving...';
      submitBtn.disabled = true;
      
      try {
        const response = await fetch('/auth/api/profile_update', {
          method: 'POST',
          body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
          showToast('Profile updated successfully!', 'success');
          // Update displayed name
          const nameDisplay = document.querySelector('.user-name');
          if (nameDisplay) nameDisplay.textContent = data.name;
        } else {
          showToast(data.message || 'Update failed', 'error');
        }
      } catch (error) {
        showToast('Network error. Please try again.', 'error');
      } finally {
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
      }
    });
  }

  // Like toggle (for legacy .like-btn elements)
  document.querySelectorAll('.like-btn').forEach(btn => {
    btn.addEventListener('click', async function() {
      const cakeId = this.dataset.cakeId;
      const isLiked = this.classList.contains('active');
      const action = isLiked ? 'remove' : 'add';
      
      try {
        const response = await fetch('/api/wishlist/update', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
          },
          body: JSON.stringify({ cake_id: cakeId, action: action })
        });
        const data = await response.json();
        
        if (data.success) {
          this.classList.toggle('active');
          this.innerHTML = isLiked ? '♡ Like' : '♥ Liked';
          showToast(isLiked ? 'Removed from likes' : 'Added to likes!', 'success');
          
          // Update count
          const countEl = this.closest('.wishlist-item')?.querySelector('.like-count');
          if (countEl) {
            const current = parseInt(countEl.textContent);
            countEl.textContent = isLiked ? current - 1 : current + 1;
          }
        }
      } catch (error) {
        showToast('Like action failed', 'error');
      }
    });
  });

  // Wishlist remove buttons (new dashboard cards)
  document.querySelectorAll('.btn-wishlist-remove').forEach(btn => {
    btn.addEventListener('click', async function() {
      const cakeId = this.dataset.cakeId;
      const card = this.closest('.col-lg-3, .col-md-4, .col-sm-6');
      
      try {
        const response = await fetch('/api/wishlist/update', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'
          },
          body: JSON.stringify({ cake_id: cakeId, action: 'remove' })
        });
        
        const data = await response.json();
        
        if (data.success) {
          // Animate card removal
          if (card) {
            card.style.transition = 'all 0.3s ease';
            card.style.opacity = '0';
            card.style.transform = 'scale(0.9)';
            setTimeout(() => {
              card.remove();
              // Check if wishlist is now empty
              const remaining = document.querySelectorAll('.btn-wishlist-remove');
              if (remaining.length === 0) {
                location.reload(); // Reload to show empty state
              }
            }, 300);
          }
          showToast('Removed from wishlist', 'success');
          
          // Update wishlist count in stats and sidebar
          updateWishlistCount(data.likes ? data.likes.length : 0);
        } else {
          showToast(data.message || 'Failed to remove', 'error');
        }
      } catch (error) {
        showToast('Network error. Please try again.', 'error');
      }
    });
  });

  // Order actions
  document.querySelectorAll('.btn-track').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      const orderId = this.dataset.orderId;
      window.open(`/order/tracking/${orderId}`, '_blank');

    });
  });

  document.querySelectorAll('.btn-reorder').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.preventDefault();
      const orderId = this.dataset.orderId;
      // Simulate reorder - redirect to customize or order summary
      if (confirm('Reorder this order? This will take you to order summary.')) {
        window.location.href = `/order/order_summary?reorder=${orderId}`;
      }
    });
  });

  // Orders table search & filter
  const searchInput = document.getElementById('ordersSearch');
  // statusFilter already declared above - reuse it
  if (searchInput) {
    searchInput.addEventListener('input', filterOrders);
  }
  if (statusFilter) {
    statusFilter.addEventListener('change', filterOrders);
  }

  function filterOrders() {
    const query = searchInput ? searchInput.value.toLowerCase() : '';
    const status = statusFilter ? statusFilter.value : '';
    
    document.querySelectorAll('.order-row').forEach(row => {
      const text = row.textContent.toLowerCase();
      const rowStatus = row.dataset.status;
      
      const matchesSearch = text.includes(query);
      const matchesStatus = !status || rowStatus === status;
      
      row.style.display = matchesSearch && matchesStatus ? '' : 'none';
    });
  }

// Quick notification handlers
// Handle recommendation link click
document.addEventListener('click', function(e) {
  if (e.target.tagName === 'A' && e.target.textContent.trim() === 'New cake recommendation') {
    e.preventDefault();
    window.location.href = '/recommendations';
    return false;
  }
});

// Notifications
checkNotifications();

// Auto refresh every 30s for live feel
setInterval(checkNotifications, 30000);

// Theme toggle (dark/light mock)
const themeToggle = document.getElementById('themeToggle');
if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('light-theme');
    showToast('Theme switched!', 'info');
  });
}
});




async function checkNotifications() {
  // Mock notifications
  const notifCount = document.getElementById('notifCount');
  if (notifCount && Math.random() > 0.8) {
    notifCount.textContent = '2';
    notifCount.style.display = 'block';
    showToast('New order update!', 'info');
  }
}

function showToast(message, type = 'success') {
  // Simple toast without library
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
    <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'} me-2"></i>
    ${message}
  `;
  toast.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    background: ${type === 'success' ? '#10b981' : '#ef4444'};
    color: white;
    padding: 1rem 1.5rem;
    border-radius: 12px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    z-index: 9999;
    transform: translateX(400px);
    transition: transform 0.3s;
    max-width: 350px;
  `;
  
  document.body.appendChild(toast);
  
  setTimeout(() => {
    toast.style.transform = 'translateX(0)';
  }, 100);
  
  setTimeout(() => {
    toast.remove();
  }, 4000);
}

// Update wishlist count across the dashboard
function updateWishlistCount(count) {
  // Update stat card value
  const statValue = document.querySelector('.stat-card .fa-heart')?.closest('.stat-card')?.querySelector('.stat-value');
  if (statValue) {
    statValue.textContent = count;
  }
  // Update sidebar badge
  const sidebarBadge = document.querySelector('#masterMenuOffcanvas .badge.bg-danger');
  if (sidebarBadge) {
    sidebarBadge.textContent = count;
  }
}

// Filter orders table
function filterOrdersTable(query = '') {
  document.querySelectorAll('.order-row').forEach(row => {
    const text = row.textContent.toLowerCase();
    row.style.display = text.includes(query.toLowerCase()) ? '' : 'none';
  });
}

// Export for global use
window.CustomerDashboard = {
  showToast,
  filterOrdersTable,
  updateWishlistCount
};

// ===== Global click delegation fallback (to ensure buttons always respond) =====
document.addEventListener('click', function (e) {
  const trackBtn = e.target.closest && e.target.closest('.btn-track');
  if (trackBtn) {
    e.preventDefault();
    const orderId =
      trackBtn.dataset.orderId ||
      trackBtn.getAttribute('data-order-id') ||
      trackBtn.getAttribute('href')?.split('/').pop();
    if (orderId) window.open(`/order/tracking/${orderId}`, '_blank');
    return;
  }

  const reorderBtn = e.target.closest && e.target.closest('.btn-reorder');
  if (reorderBtn) {
    e.preventDefault();
    const orderId =
      reorderBtn.dataset.orderId ||
      reorderBtn.getAttribute('data-order-id') ||
      reorderBtn.getAttribute('href')?.split('/').pop();
    if (!orderId) return;
    if (confirm('Reorder this order? This will take you to order summary.')) {
      window.location.href = `/order/order_summary?reorder=${orderId}`;
    }
  }
});
