// Cupcake Custom Mix JS - FULLY FIXED & WORKING
let cart = [];
let allItems = [];
const ORDER_SUMMARY_URL = '/order/summary';

document.addEventListener('DOMContentLoaded', function() {
  // Load data from global template vars or fallback
  window.allItemsData = window.allItemsData || (typeof cupcakes !== 'undefined' ? cupcakes.concat(typeof pastries !== 'undefined' ? pastries : []) : []);
  allItems = window.allItemsData;
  
  // Event listeners
  const designImage = document.getElementById('design-image');
  if (designImage) designImage.addEventListener('change', handleImageUpload);
  const uploadArea = document.getElementById('upload-area');
  if (uploadArea) uploadArea.addEventListener('click', () => designImage?.click());
});

function changeQty(id, delta) {
  const input = document.getElementById('qty-' + id);
  if (!input) return;
  let qty = parseInt(input.value) || 0;
  qty = Math.max(0, Math.min(20, qty + delta));
  input.value = qty;
}

function toggleCart(id) {
  const qtyInput = document.getElementById('qty-' + id);
  const qty = parseInt(qtyInput.value) || 0;
  if (qty === 0) {
    alert('Please select quantity first!');
    return;
  }

  const existingIndex = cart.findIndex(item => item.id === id);
  const btn = document.querySelector(`button[onclick="toggleCart('${id}')"]`) || event?.target;
  if (!btn) return;

  if (existingIndex > -1) {
    cart.splice(existingIndex, 1);
    btn.textContent = 'Add to Mix';
    btn.classList.remove('added');
  } else {
    const itemData = allItems.find(item => item.id === id);
    if (!itemData) {
      alert('Item not found!');
      return;
    }
    cart.push({
      id: id,
      name: itemData.name,
      price: parseInt(itemData.price),
      qty: qty,
      pack_size: itemData.pack_size || 12,
      type: itemData.id.startsWith('c') ? 'cupcake' : 'pastry'
    });
    btn.textContent = 'Added ✓';
    btn.classList.add('added');
  }
  updateCart();
}

function updateCart() {
  const cartDiv = document.getElementById('cart-items');
  if (!cartDiv) return;
  
  if (cart.length === 0) {
    cartDiv.innerHTML = `
      <div class="cart-empty">
        <i class="fas fa-shopping-cart" style="font-size: 5rem; color: #FFB6C1;"></i>
        <h5>Your mix is empty</h5>
        <p>Browse cupcakes & pastries above and click "Add to Mix"</p>
      </div>
    `;
    toggleSections(false);
    return;
  }

  let html = '';
  let subtotal = 0;
  cart.forEach(item => {
    const lineTotal = item.price * item.qty;
    subtotal += lineTotal;
    const emoji = item.type === 'cupcake' ? '🧁' : '🥮';
    const nameShort = item.name.split('(')[0].trim();
    html += `
      <div class="cart-item">
        <div>
          <div class="cart-item-name">${emoji} ${nameShort} (${item.qty} boxes)</div>
          <small>₹${item.price} × ${item.qty} = ₹${lineTotal}</small>
        </div>
        <button class="remove-cart-item ms-2" onclick="removeFromCart('${item.id}')">×</button>
      </div>
    `;
  });
  cartDiv.innerHTML = html;

  const delivery = subtotal >= 500 ? 0 : 50;
  const grandTotal = subtotal + delivery;
  
  const subtotalEl = document.getElementById('subtotal');
  const deliveryEl = document.getElementById('delivery');
  const grandTotalEl = document.getElementById('grand-total');
  if (subtotalEl) subtotalEl.textContent = '₹' + subtotal.toLocaleString();
  if (deliveryEl) deliveryEl.textContent = delivery === 0 ? 'FREE' : '₹' + delivery;
  if (grandTotalEl) grandTotalEl.textContent = '₹' + grandTotal.toLocaleString();

  toggleSections(true);
}

function toggleSections(show) {
  ['custom-section', 'total-section', 'proceed-btn'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = show ? 'block' : 'none';
  });
}

function removeFromCart(id) {
  cart = cart.filter(item => item.id !== id);
  const qtyInput = document.getElementById('qty-' + id);
  if (qtyInput) qtyInput.value = '0';
  const btn = document.querySelector(`button[onclick="toggleCart('${id}')"]`);
  if (btn) {
    btn.textContent = 'Add to Mix';
    btn.classList.remove('added');
  }
  updateCart();
}

function handleImageUpload(event) {
  const file = event.target.files[0];
  if (file) {
    const reader = new FileReader();
    reader.onload = function(e) {
      const preview = document.getElementById('image-preview');
      if (preview) {
        preview.src = e.target.result;
        preview.classList.remove('d-none');
      }
    };
    reader.readAsDataURL(file);
  }
}

function proceedToOrder() {
  if (cart.length === 0) return alert('Add items to mix first!');

  let customerName = prompt('Full name:')?.trim();
  if (!customerName) return alert('Name required');
  customerName = customerName.substring(0, 50);  // Max length

  let phone = prompt('Phone (10 digits):')?.trim();
  phone = phone.replace(/[^0-9]/g, '');
  if (phone.length !== 10 || !/^[6-9]\d{9}$/.test(phone)) return alert('Valid 10-digit phone required (starts with 6-9)');

  let address = prompt('Delivery address:')?.trim();
  if (!address || address.length < 10) return alert('Address required (min 10 chars)');

  let deliveryDate = prompt('Delivery date (YYYY-MM-DD, tomorrow or later):')?.trim();
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  const minDateStr = tomorrow.toISOString().split('T')[0];
  if (!deliveryDate || !/^\d{4}-\d{2}-\d{2}$/.test(deliveryDate) || deliveryDate < minDateStr) {
    return alert(`Valid future date required (min: ${minDateStr})`);
  }

  const formData = new FormData();
  formData.append('order_type', 'cupcake_mix');
  formData.append('items', JSON.stringify(cart));
  formData.append('special_notes', document.getElementById('special-notes')?.value || '');
  formData.append('customer_name', customerName);
  formData.append('phone', phone);
  formData.append('address', address);
  formData.append('delivery_date', deliveryDate);
  formData.append('time_slot', 'Any');  // Default time slot

  const fileInput = document.getElementById('design-image');
  if (fileInput?.files[0]) formData.append('design_image', fileInput.files[0]);

  fetch(ORDER_SUMMARY_URL, { method: 'POST', body: formData })
    .then(async response => {
      if (response.redirected) {
        window.location.href = response.url;
      } else {
        try {
          const data = await response.json();
          console.error('Order error:', data.error);
          alert(data.error || 'Checkout failed. Check console.');
        } catch {
          const text = await response.text();
          console.error('Order error:', text);
          alert('Checkout error. Console has details. Try again.');
        }
      }
    })
    .catch(err => alert('Network error: ' + err));
}

