// Quick no-OTP login - for testing ONLY.
// Enable by visiting: /login?quick=1
// Without the flag, this script should NOT interfere with real OTP login.
document.addEventListener('DOMContentLoaded', function() {
  const params = new URLSearchParams(window.location.search);
  if (!params.get('quick')) return;

  // Auto-login with fixed OTP 123456 for any phone
  const phoneInput = document.getElementById('phone');
  if (phoneInput) {
    phoneInput.value = '9131155097';
  }
  
  const loginForm = document.getElementById('loginForm');
  if (loginForm) {
    loginForm.onsubmit = function(e) {
      e.preventDefault();
      document.getElementById('loginForm').style.display = 'none';
      document.getElementById('otpSection').style.display = 'block';
      document.getElementById('otp').focus();
      console.log('Quick mode: Use OTP 123456');
      return false;
    };
  }
  
  // Auto-verify 123456
  const verifyBtn = document.querySelector('button[onclick=\"verifyOTP()\"]');
  if (verifyBtn) {
    verifyBtn.onclick = function() {
      document.getElementById('otp').value = '123456';
      verifyOTP();
    };
  }
  
  console.log('Quick login enabled - phone 9131155097, OTP 123456');
});

