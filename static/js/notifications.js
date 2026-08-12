// ClassMate Isolated Push Notification Frontend Handler

document.addEventListener('DOMContentLoaded', () => {
  initNotificationUI();
  registerServiceWorker();
});

function registerServiceWorker() {
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/firebase-messaging-sw.js')
      .then((registration) => {
        console.log('ClassMate Notification ServiceWorker registered:', registration.scope);
      })
      .catch((err) => {
        console.log('ServiceWorker registration fallback:', err);
      });
  }
}

async function requestNotificationPermission() {
  if (!('Notification' in window)) {
    if (typeof showToast === 'function') {
      showToast('Push notifications are not supported by this browser.', 'error');
    }
    return;
  }

  try {
    const permission = await Notification.requestPermission();
    if (permission === 'granted') {
      if (typeof showToast === 'function') {
        showToast('Notification permission granted!', 'success');
      }
      
      // Simulate/Register device token with backend
      const deviceToken = await generateOrGetFCMToken();
      await registerTokenWithBackend(deviceToken);
      updateNotificationUIStatus(true);
    } else if (permission === 'denied') {
      if (typeof showToast === 'function') {
        showToast('Notification permission was denied in browser settings.', 'error');
      }
      updateNotificationUIStatus(false);
    }
  } catch (err) {
    console.error('Error requesting notification permission:', err);
  }
}

async function generateOrGetFCMToken() {
  let token = localStorage.getItem('classmate_fcm_token');
  if (!token) {
    // Generate a unique token for web client registration
    token = 'fcm_web_' + Math.random().toString(36).substring(2, 15) + '_' + Date.now();
    localStorage.setItem('classmate_fcm_token', token);
  }
  return token;
}

async function registerTokenWithBackend(token) {
  try {
    const userAgent = navigator.userAgent;
    let deviceName = 'Web Browser';
    if (userAgent.includes('Windows')) deviceName = 'Windows PC';
    else if (userAgent.includes('Android')) deviceName = 'Android Mobile';
    else if (userAgent.includes('iPhone') || userAgent.includes('iPad')) deviceName = 'iOS Device';
    else if (userAgent.includes('Mac')) deviceName = 'Mac Computer';

    const res = await fetch('/api/notifications/register-token', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: token, device_name: deviceName })
    });
    const data = await res.json();
    if (data.success) {
      console.log('FCM Device token registered with backend.');
    }
  } catch (err) {
    console.error('Failed to register token with backend:', err);
  }
}

async function triggerTestNotification() {
  try {
    const token = await generateOrGetFCMToken();
    const res = await fetch('/api/notifications/test', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: token })
    });
    const data = await res.json();

    if (data.success) {
      if (typeof showToast === 'function') {
        showToast('Test Notification Sent! Title: Test Notification', 'success');
      }

      // If browser supports local Notification display directly:
      if (Notification.permission === 'granted') {
        new Notification('Test Notification', {
          body: 'Your ClassMate notifications are working correctly.',
          icon: '/static/icons/icon-192.png'
        });
      }
    } else {
      if (typeof showToast === 'function') {
        showToast(data.error || 'Failed to send test notification', 'error');
      }
    }
  } catch (err) {
    console.error('Error sending test notification:', err);
    if (typeof showToast === 'function') {
      showToast('Failed to connect to notification service', 'error');
    }
  }
}

function initNotificationUI() {
  const enableBtn = document.getElementById('btn-enable-notifications');
  const testBtn = document.getElementById('btn-test-notification');

  if (enableBtn) {
    enableBtn.addEventListener('click', requestNotificationPermission);
  }
  if (testBtn) {
    testBtn.addEventListener('click', triggerTestNotification);
  }

  if ('Notification' in window && Notification.permission === 'granted') {
    updateNotificationUIStatus(true);
  }
}

function updateNotificationUIStatus(isEnabled) {
  const statusBadge = document.getElementById('notification-status-badge');
  const enableBtn = document.getElementById('btn-enable-notifications');

  if (statusBadge) {
    if (isEnabled) {
      statusBadge.textContent = 'Active & Enabled';
      statusBadge.style.backgroundColor = '#d1fae5';
      statusBadge.style.color = '#059669';
    } else {
      statusBadge.textContent = 'Disabled';
      statusBadge.style.backgroundColor = '#ffe4e6';
      statusBadge.style.color = '#e11d48';
    }
  }

  if (enableBtn && isEnabled) {
    enableBtn.innerHTML = '<i class="fa-solid fa-check"></i> Notifications Enabled';
    enableBtn.disabled = true;
    enableBtn.classList.replace('btn-primary', 'btn-secondary');
  }
}
