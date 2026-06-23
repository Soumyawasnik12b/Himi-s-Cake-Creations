document.addEventListener('DOMContentLoaded', function() {
  console.log('Wishlist JS loaded');
  
  // Create toast container if not exists
  if (!document.querySelector('.toast-container')) {
    const toastContainer = document.createElement('div');
    toastContainer.className = 'toast-container fixed top-4 right-4 z-[9999]';
    document.body.appendChild(toastContainer);
  }
  
  const hearts = document.querySelectorAll('.wishlist-heart');
  console.log('Found hearts:', hearts.length);
  
  // Check if user is logged in (set by gallery.html template)
  const isLoggedIn = document.body.dataset.userLoggedIn === 'true';
  console.log('User logged in:', isLoggedIn);
  
  // Initialize only from browser state for guests. Logged-in customers use server state.
  let wishlist = isLoggedIn ? [] : JSON.parse(localStorage.getItem('wishlist') || '[]');
  hearts.forEach(heart => {
    const cakeId = heart.dataset.cakeId || heart.closest('.cake-item')?.dataset.cakeId;
    console.log('Cake ID:', cakeId);
    if (wishlist.includes(cakeId)) {
      heart.classList.add('liked');
    }
    heart.title = heart.classList.contains('liked') ? 'Remove from wishlist' : 'Add to wishlist';
  });
  
  // If logged in, sync with server
  if (isLoggedIn) {
    fetchServerWishlist().then(serverLikes => {
      const merged = serverLikes;
      localStorage.setItem('wishlist', JSON.stringify(merged));
      
      // Update UI
      hearts.forEach(heart => {
        const cakeId = heart.dataset.cakeId || heart.closest('.cake-item')?.dataset.cakeId;
        if (merged.includes(cakeId)) {
          heart.classList.add('liked');
          const icon = heart.querySelector('i');
          if (icon) {
            icon.classList.remove('far');
            icon.classList.add('fas');
          }
        }
      });
      
    });
  }
  
  hearts.forEach(heart => {
    heart.style.pointerEvents = 'auto';
    heart.addEventListener('mouseenter', function() {
      this.title = this.classList.contains('liked') ? 'Remove from wishlist' : 'Add to wishlist';
    });
    
    heart.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      console.log('Heart clicked!');
      
      const cakeId = this.dataset.cakeId || this.closest('.cake-item')?.dataset.cakeId;
      this.classList.toggle('liked');
      
      let wishlist = JSON.parse(localStorage.getItem('wishlist') || '[]');
      
      if (this.classList.contains('liked')) {
        if (!wishlist.includes(cakeId)) wishlist.push(cakeId);
        showToast('add item to wishlist');
        createParticles(this);
        
        // Sync to server if logged in
        if (isLoggedIn) {
          syncToServer(cakeId, 'add');
        }
      } else {
        wishlist = wishlist.filter(id => id !== cakeId);
        showToast('item removed from wishlist');
        
        // Sync to server if logged in
        if (isLoggedIn) {
          syncToServer(cakeId, 'remove');
        }
      }
      
      localStorage.setItem('wishlist', JSON.stringify(wishlist));
    });
  });
  
  function showToast(message) {
    const toast = document.createElement('div');
    toast.className = 'wishlist-toast fixed top-20 right-4 bg-green-500 text-white px-4 py-2 rounded-lg shadow-lg z-[10000] transform translate-x-96 transition-transform';
    toast.textContent = message;
    document.body.appendChild(toast);
    
    setTimeout(() => toast.classList.remove('translate-x-96'), 100);
    
    setTimeout(() => {
      toast.classList.add('translate-x-96');
      setTimeout(() => toast.remove(), 300);
    }, 2500);
  }
  
  function createParticles(element) {
    for (let i = 0; i < 10; i++) {
      setTimeout(() => {
        const particle = document.createElement('div');
        particle.className = 'particle absolute w-2 h-2 bg-pink-400 rounded-full pointer-events-none';
        particle.style.left = Math.random() * 100 + '%';
        particle.style.top = Math.random() * 100 + '%';
        particle.style.animation = 'particle-float 0.8s ease-out forwards';
        element.appendChild(particle);
        setTimeout(() => particle.remove(), 800);
      }, i * 50);
    }
  }
  
  // Server sync functions
  async function syncToServer(cakeId, action) {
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
        console.log(`Wishlist ${action}ed on server:`, cakeId);
      } else {
        console.warn('Server wishlist sync failed:', data.message);
      }
    } catch (err) {
      console.error('Error syncing wishlist to server:', err);
    }
  }
  
  async function fetchServerWishlist() {
    try {
      const response = await fetch('/api/wishlist', {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });
      const data = await response.json();
      if (data.success) {
        console.log('Server wishlist:', data.likes);
        return data.likes || [];
      }
    } catch (err) {
      console.error('Error fetching server wishlist:', err);
    }
    return [];
  }
  
});
