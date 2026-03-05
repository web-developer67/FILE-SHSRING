(function(){
  'use strict';

  // Simple toast
  function showToast(msg) {
    const toast = document.createElement('div');
    toast.className = 'toast pop';
    toast.innerText = msg;
    document.body.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add('show'));
    setTimeout(() => { toast.classList.remove('show'); toast.remove(); }, 3000);
  }

  // Show a success modal (if present)
  function showSuccess() {
    const modal = document.getElementById('successModal');
    if (!modal) {
      showToast('Upload successful');
      return;
    }
    modal.classList.remove('hidden');
  }

  // Hide success modal
  function hideSuccess() {
    const modal = document.getElementById('successModal');
    if (modal) modal.classList.add('hidden');
  }

  // Upload handler – sends file, password and expiry to backend
  async function handleUpload(e) {
    if (e && e.preventDefault) e.preventDefault();

    const fileInput = document.getElementById('fileInput');
    const passwordInput = document.getElementById('passwordInput');
    const expiryInput = document.getElementById('expiryInput');

    if (!fileInput || !fileInput.files || !fileInput.files.length) {
      const wrapper = fileInput ? fileInput.parentElement : null;
      if (wrapper) wrapper.classList.add('shake');
      showToast('Please select a file');
      return;
    }

    // show progress animation for UI feedback
    const progressInner = document.querySelector('.progress-inner');
    if (progressInner) {
      progressInner.style.width = '0%';
      progressInner.style.animation = 'progress 10s linear forwards';
    }

    // build form data for backend
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    if (passwordInput && passwordInput.value) {
      formData.append('password', passwordInput.value);
    }
    if (expiryInput && expiryInput.value) {
      formData.append('expiry_hours', expiryInput.value);
    }

    try {
      const resp = await fetch('/api/upload', { method: 'POST', body: formData });
      if (!resp.ok) {
        const err = await resp.json().catch(() => ({}));
        throw new Error(err.detail || 'Upload failed');
      }
      const data = await resp.json();

      // store result for share page
      sessionStorage.setItem('lastUpload', JSON.stringify(data));

      // finalize UI
      if (progressInner) progressInner.style.animation = '';
      showSuccess();
      setTimeout(() => {
        window.location.href = 'share.html';
      }, 1200);
    } catch (err) {
      if (progressInner) progressInner.style.animation = '';
      showToast(err.message || 'Upload error');
      console.error('upload error', err);
    }
  }

  // initialize share page content (called on pages/share.html)
  function initSharePage() {
    const data = JSON.parse(sessionStorage.getItem('lastUpload') || 'null');
    const linkInput = document.getElementById('shareLink');
    if (!data || !data.token) {
      if (linkInput) linkInput.value = 'No link available. Please upload a file first.';
      return;
    }
    // build front‑end verify URL relative to current location (handles sub‑path mounts)
    const verifyUrl = new URL('verify.html', window.location.href);
    verifyUrl.searchParams.set('token', data.token);
    const front = verifyUrl.toString();
    if (linkInput) linkInput.value = front;

    // optionally show password notice
    if (data.password_protected) {
      const notice = document.createElement('p');
      notice.className = 'text-yellow-300 text-sm mt-2';
      notice.textContent = 'This link is password protected – recipients will be asked to enter it.';
      const extra = document.getElementById('extraInfo');
      if (extra) extra.appendChild(notice);
    }
  }

  // initialize verify page (pages/verify.html)
  function initVerifyPage() {
    const params = new URLSearchParams(window.location.search);
    const token = params.get('token');
    const errorText = document.querySelector('p.text-red-400');
    const button = document.querySelector('button');
    const input = document.querySelector('input[type="password"]');

    if (!token) {
      if (errorText) {
        errorText.textContent = 'Missing token in URL';
        errorText.classList.remove('hidden');
      }
      if (button) button.disabled = true;
      return;
    }

    if (button) {
      button.addEventListener('click', () => {
        let url = '/api/download/' + encodeURIComponent(token);
        if (input && input.value) {
          url += '?password=' + encodeURIComponent(input.value);
        }
        // perform redirect; browser will handle the download
        window.location.href = url;
      });
    }
  }


  // Copy a link using clipboard API with fallback
  async function copyLink() {
    const input = document.getElementById('shareLink');
    if (!input) { showToast('Nothing to copy'); return; }
    const text = input.value || input.innerText || input.getAttribute('data-link') || '';
    try {
      await navigator.clipboard.writeText(text);
      showToast('Secure link copied');
    } catch (err) {
      // fallback
      const area = document.createElement('textarea');
      area.value = text;
      document.body.appendChild(area);
      area.select();
      try { document.execCommand('copy'); showToast('Secure link copied'); } catch(e) { showToast('Copy failed'); }
      area.remove();
    }
  }

  // ===== SLIDING CAROUSEL FOR HOW IT WORKS =====
  let currentSlideIndex = 0;
  const totalSlides = 6;
  let slideAutoPlayInterval;

  // Go to specific slide
  window.goToSlide = function(index) {
    if (index < 0 || index >= totalSlides) return;
    
    // Hide all slides
    const slides = document.querySelectorAll('.slideContent');
    slides.forEach((slide, i) => {
      if (i === index) {
        slide.classList.remove('opacity-0', 'scale-95');
        slide.classList.add('opacity-100', 'scale-100');
      } else {
        slide.classList.remove('opacity-100', 'scale-100');
        slide.classList.add('opacity-0', 'scale-95');
      }
    });

    // Update indicators
    const indicators = document.querySelectorAll('.slideIndicator');
    indicators.forEach((indicator, i) => {
      if (i === index) {
        indicator.classList.add('bg-indigo-500', 'w-8', 'shadow-lg');
        indicator.classList.remove('bg-gray-600');
      } else {
        indicator.classList.remove('bg-indigo-500', 'w-8', 'shadow-lg');
        indicator.classList.add('bg-gray-600');
      }
    });

    // Update slide counter
    const slideCounter = document.getElementById('currentSlide');
    if (slideCounter) slideCounter.innerText = index + 1;

    currentSlideIndex = index;
    resetAutoPlay();
  };

  // Next slide
  window.nextSlide = function() {
    const nextIndex = (currentSlideIndex + 1) % totalSlides;
    window.goToSlide(nextIndex);
  };

  // Previous slide
  window.prevSlide = function() {
    const prevIndex = (currentSlideIndex - 1 + totalSlides) % totalSlides;
    window.goToSlide(prevIndex);
  };

  // Auto-play slides every 5 seconds
  function startAutoPlay() {
    slideAutoPlayInterval = setInterval(() => {
      window.nextSlide();
    }, 5000);
  }

  // Reset auto-play timer
  function resetAutoPlay() {
    clearInterval(slideAutoPlayInterval);
    startAutoPlay();
  }

  // ===== ADMIN LOGIN AUTHENTICATION =====
  
  // Predefined admin credentials (In production, use backend authentication)
  const adminCredentials = {
    email: 'admin@secureshare.com',
    password: 'Admin123' // In production, use hashed passwords
  };

  // Email validation regex
  function isValidEmail(email) {
    const regex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return regex.test(email);
  }

  // Show error message
  function showErrorMessage(message) {
    const errorDiv = document.getElementById('errorMessage');
    const errorText = document.getElementById('errorText');
    if (errorDiv && errorText) {
      errorText.innerText = message;
      errorDiv.classList.remove('hidden');
      setTimeout(() => {
        errorDiv.classList.add('hidden');
      }, 5000);
    }
  }

  // Show success message
  function showSuccessMessage(message) {
    const successDiv = document.getElementById('successMessage');
    const successText = document.getElementById('successText');
    if (successDiv && successText) {
      successText.innerText = message;
      successDiv.classList.remove('hidden');
      setTimeout(() => {
        successDiv.classList.add('hidden');
      }, 3000);
    }
  }

  // Handle login form submission
  window.handleLoginSubmit = function(e) {
    e.preventDefault();
    
    const emailInput = document.getElementById('adminEmail');
    const passwordInput = document.getElementById('adminPassword');
    const rememberMe = document.getElementById('rememberMe');
    const loginButton = document.getElementById('loginButton');
    const loadingSpinner = document.getElementById('loadingSpinner');

    if (!emailInput || !passwordInput) return;

    const email = emailInput.value.trim();
    const password = passwordInput.value;

    // Validation
    if (!email) {
      showErrorMessage('Please enter your email address');
      return;
    }

    if (!isValidEmail(email)) {
      showErrorMessage('Please enter a valid email address');
      return;
    }

    if (!password) {
      showErrorMessage('Please enter your password');
      return;
    }

    if (password.length < 6) {
      showErrorMessage('Password must be at least 6 characters');
      return;
    }

    // Show loading state
    loginButton.disabled = true;
    loadingSpinner.classList.remove('hidden');

    // Simulate API call with delay
    setTimeout(() => {
      if (email === adminCredentials.email && password === adminCredentials.password) {
        // Successful login
        const sessionData = {
          email: email,
          loginTime: new Date().toISOString(),
          loggedIn: true
        };

        localStorage.setItem('adminSession', JSON.stringify(sessionData));
        
        if (rememberMe.checked) {
          localStorage.setItem('rememberEmail', email);
        }

        showSuccessMessage('Login successful! Redirecting...');
        
        setTimeout(() => {
          showAdminPanel(email);
        }, 1000);
      } else {
        // Failed login
        showErrorMessage('Invalid email or password. Please try again.');
        loginButton.disabled = false;
        loadingSpinner.classList.add('hidden');
      }
    }, 800);
  };

  // Show admin panel after successful login
  function showAdminPanel(email) {
    const loginContainer = document.getElementById('loginContainer');
    const adminPanelContainer = document.getElementById('adminPanelContainer');
    const loggedInUserSpan = document.getElementById('loggedInUser');

    if (loginContainer) loginContainer.classList.add('hidden');
    if (adminPanelContainer) adminPanelContainer.classList.remove('hidden');
    if (loggedInUserSpan) loggedInUserSpan.innerText = email;
  }

  // Handle logout
  window.handleLogout = function() {
    if (confirm('Are you sure you want to logout?')) {
      localStorage.removeItem('adminSession');
      location.reload();
    }
  };

  // Switch admin tabs
  window.switchAdminTab = function(tabName) {
    // Hide all tabs
    const allTabs = document.querySelectorAll('.adminTabContent');
    allTabs.forEach(tab => tab.classList.add('hidden'));

    // Remove active state from buttons
    const allButtons = document.querySelectorAll('.adminTab');
    allButtons.forEach(btn => btn.classList.remove('bg-slate-700'));

    // Show selected tab
    const selectedTab = document.getElementById(tabName + 'Tab');
    if (selectedTab) selectedTab.classList.remove('hidden');

    // Add active state to button
    const selectedButton = document.querySelector(`[data-tab="${tabName}"]`);
    if (selectedButton) selectedButton.classList.add('bg-slate-700');
  };

  // Check if user is logged in on page load
  function checkAdminLogin() {
    const adminSession = localStorage.getItem('adminSession');
    if (adminSession) {
      try {
        const session = JSON.parse(adminSession);
        if (session.loggedIn && session.email) {
          showAdminPanel(session.email);
        }
      } catch (e) {
        localStorage.removeItem('adminSession');
      }
    }

    // Check for remembered email
    const rememberedEmail = localStorage.getItem('rememberEmail');
    const emailInput = document.getElementById('adminEmail');
    if (rememberedEmail && emailInput) {
      emailInput.value = rememberedEmail;
    }
  }

  // Wire events on DOM ready
  document.addEventListener('DOMContentLoaded', () => {
    // Initialize carousel auto-play if slides exist
    const slidesExist = document.querySelector('.slideContent');
    if (slidesExist) {
      startAutoPlay();
    }

    // Check admin login status
    checkAdminLogin();

    // attach upload handler if present
    const uploadForm = document.getElementById('uploadForm');
    if (uploadForm) uploadForm.addEventListener('submit', handleUpload);

    // support buttons
    const uploadBtn = document.getElementById('uploadButton');
    if (uploadBtn) uploadBtn.addEventListener('click', handleUpload);

    const copyBtn = document.getElementById('copyBtn');
    if (copyBtn) copyBtn.addEventListener('click', copyLink);

    const closeSuccess = document.getElementById('closeSuccess');
    if (closeSuccess) closeSuccess.addEventListener('click', hideSuccess);

    // page-specific initialization
    if (document.getElementById('shareLink')) {
      initSharePage();
    }
    if (document.querySelector('input[type="password"]') && window.location.pathname.endsWith('verify.html')) {
      initVerifyPage();
    }

    // Initialize admin dashboard on first tab view
    const dashboardTab = document.getElementById('dashboardTab');
    if (dashboardTab && !dashboardTab.classList.contains('hidden')) {
      window.switchAdminTab('dashboard');
    }
  });

  // expose functions for inline onclick usage if needed
  window.copyLink = copyLink;
  window.handleUpload = handleUpload;
  window.showSuccess = showSuccess;
  window.hideSuccess = hideSuccess;

})();