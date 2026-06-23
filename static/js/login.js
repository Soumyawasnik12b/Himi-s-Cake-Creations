// Login page JavaScript - Premium UX (Fixed validation)
AOS.init({
  duration: 800,
  once: true
});

let loginPhone = '';
let isVerifying = false;

document.addEventListener('DOMContentLoaded', function() {
  const loginForm = document.getElementById('loginForm');
  const phoneInput = document.getElementById('phone');
  const verifyButton = document.querySelector('#otpSection button');

  if (loginForm) {
    loginForm.addEventListener('submit', handleSendOTP);

    // Phone format helper
    if (phoneInput) {
      phoneInput.addEventListener('input', formatPhone);
    }
  }

  // Explicitly bind Send OTP button (so it always calls /send-otp)
  const sendBtn = document.getElementById('sendBtn');
  if (sendBtn) {
    sendBtn.addEventListener('click', function(e) {
      // avoid double-submit issues; keep it consistent
      e.preventDefault();
      handleSendOTP(e);
    });
  }

  // Hard-bind verify button so it ALWAYS triggers verifyOTP()
  if (verifyButton) {
    verifyButton.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      verifyOTP();
    });
  }

  // Add error display
  const errorDiv = document.createElement('div');
  errorDiv.id = 'errorMsg';
  errorDiv.className = 'alert alert-danger small mt-2';
  errorDiv.style.display = 'none';
  const floatingWrapper = document.querySelector('.form-floating')?.parentNode;
  if (floatingWrapper) floatingWrapper.appendChild(errorDiv);
});

function formatPhone(e) {
  let val = e.target.value.replace(/[^0-9+]/g, '');
  if (val.startsWith('91') && !val.startsWith('+91')) val = '+91' + val.slice(2);
  e.target.value = val;
}

function showError(msg) {
  const errorDiv = document.getElementById('errorMsg');
  errorDiv.textContent = msg;
  errorDiv.style.display = 'block';
  setTimeout(() => errorDiv.style.display = 'none', 5000);
}

async function handleSendOTP(e) {
  e.preventDefault();
  const phoneInput = document.getElementById('phone');
  let phone = phoneInput.value.trim().replace(/[^0-9+]/g, '');
  
  console.log('Phone raw:', phoneInput.value, 'clean:', phone);
  
  // Skip validation - force send
  if (phone.length < 10) {
    showError('Phone too short');
    return;
  }
  
  loginPhone = phone;
  
  try {
    const formData = new FormData();
    formData.append('phone', phone);
    
    console.log('Sending POST /send-otp phone=', phone);
    const response = await fetch('/send-otp', {
      method: 'POST',
      body: formData,
      credentials: 'same-origin'
    });
    
    const data = await response.json();
    console.log('Send OTP response:', data, 'status:', response.status); 
    
    if (data.success) {
      document.getElementById('loginForm').style.display = 'none';
      document.getElementById('otpSection').style.display = 'block';
      showError('OTP sent to console!');
    } else {
      showError(data.message || 'Server error');
    }
  } catch (error) {
    showError('Network fail: ' + error.message);
    console.error('Full error:', error);
  }
}


async function verifyOTP() {
  console.log('[AUTH] verifyOTP called');
  const otpInput = document.getElementById('otp');
  const otp = otpInput ? otpInput.value : '';
  
  if (!loginPhone) {
    showError('Phone missing. Please resend OTP.');
    return;
  }
  
  if (otp.length !== 6 || !/^\d{6}$/.test(otp)) {
    showError('Enter full 6-digit OTP');
    return;
  }

  if (isVerifying) return;
  isVerifying = true;

  try {
    const formData = new FormData();
    formData.append('phone', loginPhone);
    formData.append('otp', otp);

    const url = window.location.origin + '/verify-otp';
    const response = await fetch(url, {
      method: 'POST',
      body: formData,
      credentials: 'same-origin'
    });

    let data = null;
    try {
      data = await response.json();
    } catch (err) {
      const txt = await response.text().catch(() => '');
      console.error('Verify non-JSON response. status=', response.status, 'text=', txt);
      showError('Server returned an unexpected response. Check console.');
      return;
    }

    console.log('Verify response:', data, 'status:', response.status);

    if (data && data.success) {
      const target = (data && data.redirect) ? data.redirect : '/profile';
      window.location.href = target;
      return;
    }

    showError((data && data.message) ? data.message : 'Invalid OTP');
  } catch (error) {
    showError('Network error. Try resend.');
    console.error('Verify Error:', error);
  } finally {
    isVerifying = false;
  }
}


function resendOTP() {
  document.getElementById('otp').value = '';
  handleSendOTP({preventDefault: () => {}});
}

function continueAsGuest() {
  window.location.href = '/';
}

// Expose verifyOTP globally so inline onclick="verifyOTP()" works consistently
// across navigations and in case other scripts load this file dynamically.
window.verifyOTP = verifyOTP;

// Guaranteed click handling for the verify button (no cloning, no brittle text matching)
document.addEventListener('click', function(e) {
  const btn = e.target && e.target.closest ? e.target.closest('button') : null;
  if (!btn) return;

  const onclick = (btn.getAttribute && btn.getAttribute('onclick')) ? (btn.getAttribute('onclick') || '') : '';
  if (onclick.includes('verifyOTP')) {
    // If inline onclick didn't fire for some reason, ensure verify runs
    e.preventDefault();
    e.stopPropagation();
    verifyOTP();
  }
});

// Auto-trigger if phone pre-filled
if (document.referrer.includes('signup')) {
  const phoneInput = document.getElementById('phone');
  if (phoneInput && loginPhone) {
    phoneInput.value = loginPhone;
    handleSendOTP({preventDefault: () => {}});
  }
}


