document.addEventListener('DOMContentLoaded', function() {
  console.log('✅ Like button JS loaded - Universal Wishlist System');
  
  // Unified wishlist system - works on ALL pages
  class WishlistManager {
    constructor() {
      this.isLoggedIn = document.body.dataset.userLoggedIn === 'true';
      this.init();
    }
    
    init() {
      this.createToastContainer();
      this.bindHearts();
      this.syncWishlist();
    }
    
    createToastContainer() {
      if (!document.querySelector('.wishlist-toast-container')) {
        const container = document.createElement('div');
        container.className = 'wishlist-toast-container fixed top-4 right-4 z-[9999] flex flex-col gap-2 max-w-sm';
        document.body.appendChild(container);
      }
    }
    
    bindHearts() {
      // Find ALL possible heart selectors across pages
      const selectors = [
        '.wishlist-heart',
        '.like-btn',
        '[data-wishlist]',
        '.heart-icon'
      ];
      
      const hearts = document.querySelectorAll(selectors.join(', '));
      console.log(`🎯 Found ${hearts.length} heart elements`);
      
      hearts.forEach(heart => {
        // Skip if already bound
        if (heart.dataset.wishlistBound) return;
        heart.dataset.wishlistBound = 'true';
        
        const cakeId = heart.dataset.cakeId || 
                      heart.closest('[data-cake-id]')?.dataset.cakeId ||
                      heart.closest('.cake-card')?.dataset.cakeId;
        
        if (!cakeId) {
          console.warn('⚠️ Heart missing cakeId:', heart);
          return;
        }
        
        // Initial state from localStorage
        const localWishlist = JSON.parse(localStorage.getItem('wishlist') || '[]');
        if (localWishlist.includes(cakeId)) {
          this.setLikedState(heart, true);
        }
        
        heart.style.cursor = 'pointer';
        heart.style.transition = 'all 0.3s ease';
        heart.title = localWishlist.includes(cakeId) ? 'Remove from wishlist ❤️' : 'Add to wishlist 🤍';
        
        heart.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          this.toggleWishlist(heart, cakeId);
        });
      });
    }
    
    async syncWishlist() {
      if (!this.isLoggedIn) return;
      
      try {
        const response = await fetch('/api/wishlist', {
          headers: { 'X-Requested-With': 'XMLHttpRequest' }
        });
        const data = await response.json();
        
        if (data.success) {
          const serverLikes = data.likes || [];
          localStorage.setItem('wishlist', JSON.stringify(serverLikes));
          
          // Update all hearts
          document.querySelectorAll('.wishlist-heart, .like-btn').forEach(heart => {
            const cakeId = heart.dataset.cakeId || heart.closest('[data-cake-id]')?.dataset.cakeId;
            if (cakeId && serverLikes.includes(cakeId)) {
              this.setLikedState(heart, true);
            }
          });
        }
      } catch (err) {
        console.warn('Server wishlist sync failed:', err);
      }
    }
    
    toggleWishlist(heart, cakeId) {
      const wasLiked = heart.classList.contains('liked');
      const action = wasLiked ? 'remove' : 'add';
      
      heart.classList.toggle('liked');
      
      // Update icon classes
      const icon = heart.querySelector('i') || heart;
      if (icon.classList) {
        if (!wasLiked) {
          icon.classList.remove('far', 'text-gray-400');
          icon.classList.add('fas', 'text-red-500');
        } else {
          icon.classList.remove('fas', 'text-red-500');
          icon.classList.add('far', 'text-gray-400');
        }
      }
      
      // Update localStorage
      let wishlist = JSON.parse(localStorage.getItem('wishlist') || '[]');
      if (!wasLiked) {
        if (!wishlist.includes(cakeId)) wishlist.push(cakeId);
        this.showToast('Added to wishlist! ❤️', 'success');
        this.createParticles(heart);
      } else {
        wishlist = wishlist.filter(id => id !== cakeId);
        this.showToast('Removed from wishlist', 'info');
      }
      localStorage.setItem('wishlist', JSON.stringify(wishlist));
      
      // Server sync
      if (this.isLoggedIn) {
        this.syncToServer(cakeId, action);
      }
      
      heart.title = wasLiked ? 'Add to wishlist 🤍' : 'Remove from wishlist ❤️';
    }
    
    setLikedState(heart, liked) {
      if (liked) {
        heart.classList.add('liked');
        const icon = heart.querySelector('i');
        if (icon) {
          icon.classList.remove('far');
          icon.classList.add('fas');
        }
      } else {
        heart.classList.remove('liked');
        const icon = heart.querySelector('i');
        if (icon) {
          icon.classList.remove('fas');
          icon.classList.add('far');
        }
      }
    }
    
    async syncToServer(cakeId, action) {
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
        console.log(`Server ${action}:`, data);
      } catch (err) {
        console.error('Server sync failed:', err);
      }
    }
    
    showToast(message, type = 'success') {
      const container = document.querySelector('.wishlist-toast-container');
      const toast = document.createElement('div');
      toast.className = `wishlist-toast animate-slide-in bg-${type === 'success' ? 'green' : 'blue'}-500 text-white px-4 py-3 rounded-xl shadow-2xl mb-2 backdrop-blur-md border`;
      toast.textContent = message;
      
      container.appendChild(toast);
      
      setTimeout(() => {
        toast.classList.add('animate-slide-out');
        setTimeout(() => toast.remove(), 300);
      }, 3000);
    }
    
    createParticles(element) {
      for (let i = 0; i < 12; i++) {
        setTimeout(() => {
          const particle = document.createElement('div');
          particle.className = 'absolute w-3 h-3 bg-gradient-to-r from-pink-400 to-red-500 rounded-full pointer-events-none shadow-lg';
          particle.style.left = `${Math.random() * 100}%`;
          particle.style.top = `${Math.random() * 100}%`;
          particle.style.animation = `particle-float 0.6s ease-out forwards`;
          
          element.appendChild(particle);
          setTimeout(() => particle.remove(), 600);
        }, i * 30);
      }
    }
  }
  
  // Initialize when DOM loads
  new WishlistManager();
  
  // CSS animations (injected)
  const style = document.createElement('style');
  style.textContent = `
    @keyframes particle-float {
      0% { opacity: 1; transform: translateY(0) scale(1) rotate(0deg); }
      100% { opacity: 0; transform: translateY(-50px) scale(0) rotate(180deg); }
    }
    @keyframes slide-in { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
    @keyframes slide-out { from { transform: translateX(0); opacity: 1; } to { transform: translateX(100%); opacity: 0; } }
    .wishlist-heart.liked, .like-btn.liked { transform: scale(1.2) !important; }
    .wishlist-toast { animation: slide-in 0.3s ease-out; }
    .wishlist-toast.animate-slide-out { animation: slide-out 0.3s ease-out forwards; }
  `;
  document.head.appendChild(style);
});

