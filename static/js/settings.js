// ClassMate Settings JavaScript Logic

document.addEventListener('DOMContentLoaded', () => {
  loadSettings();
  initSettingsForm();
});

async function loadSettings() {
  try {
    const res = await fetch('/api/settings');
    const data = await res.json();

    if (!data.success || !data.settings) {
      showToast('Failed to load settings', 'error');
      return;
    }

    const s = data.settings;
    document.getElementById('setting_student_name').value = s.student_name || '';
    document.getElementById('setting_university_name').value = s.university_name || '';
    document.getElementById('setting_department').value = s.department || '';
    document.getElementById('setting_batch').value = s.batch || '';
    document.getElementById('setting_section').value = s.section || '';
    document.getElementById('setting_semester').value = s.semester || '';

    const offDaysList = s.off_days_list || [];
    document.querySelectorAll('.off-day-checkbox').forEach(cb => {
      cb.checked = offDaysList.includes(cb.value);
    });

  } catch (err) {
    console.error('Error loading settings:', err);
    showToast('Failed to connect to server', 'error');
  }
}

function initSettingsForm() {
  const form = document.getElementById('settings-form');
  if (form) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();

      const selectedOffDays = [];
      document.querySelectorAll('.off-day-checkbox:checked').forEach(cb => {
        selectedOffDays.push(cb.value);
      });

      const payload = {
        student_name: document.getElementById('setting_student_name').value.trim(),
        university_name: document.getElementById('setting_university_name').value.trim(),
        department: document.getElementById('setting_department').value.trim(),
        batch: document.getElementById('setting_batch').value.trim(),
        section: document.getElementById('setting_section').value.trim(),
        semester: document.getElementById('setting_semester').value.trim(),
        off_days: selectedOffDays
      };

      try {
        const res = await fetch('/api/settings', {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await res.json();

        if (data.success) {
          showToast('Student profile updated successfully!', 'success');
          // Update sidebar immediately
          if (typeof loadGlobalProfile === 'function') {
            loadGlobalProfile();
          }
        } else {
          showToast(data.error || 'Failed to save settings', 'error');
        }
      } catch (err) {
        console.error('Error saving settings:', err);
        showToast('Network error saving settings', 'error');
      }
    });
  }
}
