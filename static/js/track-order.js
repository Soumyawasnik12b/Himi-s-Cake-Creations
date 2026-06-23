// Real-time order tracking
document.addEventListener('DOMContentLoaded', function() {
  const orderId = document.getElementById('track-order-id')?.textContent;
  if (!orderId) return;

  let refreshInterval;

  function updateStatus() {
    fetch(`/api/order/${orderId}`)
      .then(response => response.json())
      .then(data => {
        if (data.error) return;
        
        // Update status badge
        const badge = document.getElementById('track-status-badge');
        if (badge) {
          badge.textContent = data.order_status;
          badge.className = 'badge bg-' + (data.order_status == 'Delivered' ? 'success' : data.order_status == 'Received' ? 'warning' : 'primary');
        }
        
        // Update timeline classes
        document.querySelectorAll('.timeline-item').forEach(item => item.classList.remove('active', 'completed'));
        
        const statuses = ['Received', 'In Process', 'Ready', 'Out for Delivery', 'Delivered'];
        statuses.forEach((status, index) => {
          const item = document.querySelectorAll('.timeline-item')[index];
          if (item) {
            if (data.order_status === status) {
              item.classList.add('active');
            } else if (statuses.indexOf(data.order_status) > index) {
              item.classList.add('completed');
            }
          }
        });
        
        // Update timestamp
        const lastUpdate = document.getElementById('track-last-update');
        if (lastUpdate) {
          lastUpdate.textContent = `Last updated: ${new Date().toLocaleString()}`;
        }
      })
      .catch(err => console.error('Track update error:', err));
  }

  // Auto refresh every 30 seconds
  refreshInterval = setInterval(updateStatus, 30000);
  
  // Manual refresh button
  const refreshBtn = document.getElementById('track-refresh');
  if (refreshBtn) {
    refreshBtn.addEventListener('click', () => {
      updateStatus();
      refreshBtn.textContent = '✅ Refreshed!';
      setTimeout(() => refreshBtn.textContent = '🔄 Refresh Status', 2000);
    });
  }

  // Initial update
  updateStatus();
});

