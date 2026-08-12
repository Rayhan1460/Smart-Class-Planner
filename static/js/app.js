// ClassMate Core JavaScript Application Helpers

document.addEventListener('DOMContentLoaded', () => {
  initGlobalHeader();
  initMobileSidebar();
  loadGlobalProfile();
});

// Format 24-hr time string "14:30" to 12-hr format "02:30 PM"
function formatTime12(time24) {
  if (!time24) return '';
  const [hoursStr, minutesStr] = time24.split(':');
  let hours = parseInt(hoursStr, 10);
  const minutes = minutesStr || '00';
  const ampm = hours >= 12 ? 'PM' : 'AM';
  hours = hours % 12;
  hours = hours ? hours : 12; // 0 becomes 12
  const formattedHours = hours < 10 ? '0' + hours : hours;
  return `${formattedHours}:${minutes} ${ampm}`;
}

// Render Class Status Badge HTML
function renderStatusBadge(status) {
  if (!status) return '';
  const s = status.toLowerCase();
  let icon = 'fa-clock';
  if (s === 'ongoing') icon = 'fa-circle-play';
  else if (s === 'completed') icon = 'fa-circle-check';

  return `<span class="status-badge status-${s}"><i class="fa-solid ${icon}"></i> ${escapeHTML(status)}</span>`;
}

// Display Toast Notifications
function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  
  const icon = type === 'success' ? 'fa-circle-check' : 'fa-circle-exclamation';
  toast.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${escapeHTML(message)}</span>`;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(100%)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Modal Helpers
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add('active');
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove('active');
}

// Escape HTML strings to prevent XSS
function escapeHTML(str) {
  if (!str) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

// Mobile sidebar toggle
function initMobileSidebar() {
  const toggleBtn = document.getElementById('mobile-toggle');
  const sidebar = document.getElementById('sidebar');
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', () => {
      sidebar.classList.toggle('mobile-open');
    });
  }
}

// Global Header Date Updater
function initGlobalHeader() {
  const headerDateEl = document.getElementById('header-date');
  if (headerDateEl) {
    const options = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    const today = new Date();
    headerDateEl.textContent = today.toLocaleDateString('en-US', options);
  }
}

// Load Student Profile for Sidebar Navigation
async function loadGlobalProfile() {
  try {
    const res = await fetch('/api/settings');
    const data = await res.json();
    if (data.success && data.settings) {
      const s = data.settings;
      const navName = document.getElementById('nav-student-name');
      const navDept = document.getElementById('nav-student-dept');
      const navAvatar = document.getElementById('nav-avatar');

      if (navName) navName.textContent = s.student_name || 'Alex Morgan';
      if (navDept) navDept.textContent = s.department || 'Computer Science';

      if (navAvatar && s.student_name) {
        const initials = s.student_name.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2);
        navAvatar.textContent = initials || 'AM';
      }
    }
  } catch (err) {
    console.error('Failed to load profile settings:', err);
  }
}
