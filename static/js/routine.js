// ClassMate Weekly Routine JavaScript Logic

let currentView = 'list'; // 'list' or 'grid'
const DAYS_ORDER = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

document.addEventListener('DOMContentLoaded', () => {
  initRoutineListeners();
  loadRoutines();
});

function initRoutineListeners() {
  // Search & Filter listeners
  const searchInput = document.getElementById('routine-search');
  const dayFilter = document.getElementById('filter-day');
  
  if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(loadRoutines, 300);
    });
  }

  if (dayFilter) {
    dayFilter.addEventListener('change', loadRoutines);
  }

  // View switch buttons
  const btnList = document.getElementById('btn-list-view');
  const btnGrid = document.getElementById('btn-grid-view');
  const listContainer = document.getElementById('routine-list-container');
  const gridContainer = document.getElementById('routine-grid-container');

  if (btnList && btnGrid) {
    btnList.addEventListener('click', () => {
      currentView = 'list';
      btnList.classList.add('active');
      btnGrid.classList.remove('active');
      listContainer.style.display = 'block';
      gridContainer.style.display = 'none';
      loadRoutines();
    });

    btnGrid.addEventListener('click', () => {
      currentView = 'grid';
      btnGrid.classList.add('active');
      btnList.classList.remove('active');
      listContainer.style.display = 'none';
      gridContainer.style.display = 'grid';
      loadRoutines();
    });
  }

  // Modal open/close listeners
  const openModalBtn = document.getElementById('open-add-routine-modal');
  const closeModalBtn = document.getElementById('close-routine-modal');
  const cancelModalBtn = document.getElementById('cancel-routine-modal');
  const form = document.getElementById('routine-form');

  if (openModalBtn) {
    openModalBtn.addEventListener('click', () => openRoutineModal());
  }
  if (closeModalBtn) {
    closeModalBtn.addEventListener('click', () => closeModal('routine-modal'));
  }
  if (cancelModalBtn) {
    cancelModalBtn.addEventListener('click', () => closeModal('routine-modal'));
  }

  if (form) {
    form.addEventListener('submit', handleRoutineFormSubmit);
  }
}

let currentOffDays = ['Friday', 'Saturday'];

async function loadRoutines() {
  const searchVal = document.getElementById('routine-search')?.value.trim() || '';
  const dayVal = document.getElementById('filter-day')?.value || 'all';

  const queryParams = new URLSearchParams();
  if (searchVal) queryParams.append('q', searchVal);
  if (dayVal !== 'all') queryParams.append('day', dayVal);

  try {
    // Fetch settings for off days
    const setRes = await fetch('/api/settings');
    const setData = await setRes.json();
    if (setData.success && setData.settings) {
      currentOffDays = setData.settings.off_days_list || [];
    }

    const res = await fetch(`/api/routines?${queryParams.toString()}`);
    const data = await res.json();

    if (!data.success) {
      showToast(data.error || 'Failed to fetch routine data', 'error');
      return;
    }

    if (currentView === 'list') {
      renderListView(data.routines);
    } else {
      renderGridView(data.routines);
    }

  } catch (err) {
    console.error('Error loading routines:', err);
    showToast('Failed to connect to server', 'error');
  }
}

function renderListView(routines) {
  const container = document.getElementById('routine-list-container');
  if (!container) return;

  if (!routines || routines.length === 0) {
    container.innerHTML = `
      <div class="section-block">
        <div class="empty-state">
          <i class="fa-solid fa-folder-open"></i>
          <p>No class routines found matching your filter.</p>
        </div>
      </div>
    `;
    return;
  }

  // Group routines by day of week
  const grouped = {};
  DAYS_ORDER.forEach(day => grouped[day] = []);
  routines.forEach(r => {
    if (grouped[r.day_of_week]) {
      grouped[r.day_of_week].push(r);
    }
  });

  let html = '';

  DAYS_ORDER.forEach(day => {
    const dayClasses = grouped[day];
    const isOffDay = currentOffDays.includes(day);

    // If day filter is set to specific day or all
    const dayFilterVal = document.getElementById('filter-day')?.value || 'all';
    if (dayFilterVal !== 'all' && dayFilterVal !== day) return;

    const badgeText = isOffDay ? `Off Day 🌴` : `${dayClasses.length} ${dayClasses.length === 1 ? 'class' : 'classes'}`;
    const badgeStyle = isOffDay 
      ? `background-color: #f3e8ff; color: #7e22ce; padding: 4px 10px; border-radius: 12px; font-weight: 700; font-size: 12px;`
      : `background-color: var(--primary-light); color: var(--primary); padding: 4px 10px; border-radius: 12px; font-weight: 700; font-size: 12px;`;

    html += `
      <div class="section-block">
        <div class="section-header">
          <h3><i class="fa-regular fa-calendar" style="color: var(--primary);"></i> ${day} ${isOffDay ? '<span style="font-size: 13px; color: var(--secondary); margin-left: 6px;">🌴 Off Day</span>' : ''}</h3>
          <span class="badge" style="${badgeStyle}">${badgeText}</span>
        </div>
        ${dayClasses.length === 0 ? `
          <div class="empty-state" style="padding: 20px;">
            <i class="fa-solid fa-umbrella-beach" style="font-size: 28px; color: var(--text-light); margin-bottom: 6px;"></i>
            <p>${isOffDay ? 'Weekly Off Day — No classes scheduled.' : 'No classes scheduled for this day.'}</p>
          </div>
        ` : `
          <div class="class-list">
            ${dayClasses.map(c => `
              <div class="class-card">
                <div class="class-time">
                  <span class="time-badge">${formatTime12(c.start_time)} – ${formatTime12(c.end_time)}</span>
                </div>
                <div class="class-main">
                  <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;">
                    <h4>${escapeHTML(c.course_name)} <span style="font-size: 13px; color: var(--primary); font-weight: 700;">(${escapeHTML(c.course_code)})</span></h4>
                    ${renderStatusBadge(c.status)}
                  </div>
                  <div class="class-meta">
                    <span><i class="fa-solid fa-chalkboard-user"></i> ${escapeHTML(c.teacher_name)}</span>
                    <span><i class="fa-solid fa-door-open"></i> ${escapeHTML(c.room)}</span>
                    ${c.section ? `<span><i class="fa-solid fa-users"></i> Sec ${escapeHTML(c.section)}</span>` : ''}
                    ${c.semester ? `<span><i class="fa-solid fa-graduation-cap"></i> ${escapeHTML(c.semester)}</span>` : ''}
                  </div>
                  ${c.notes ? `<p style="font-size: 12px; color: var(--text-muted); margin-top: 4px;"><i class="fa-regular fa-note-sticky"></i> ${escapeHTML(c.notes)}</p>` : ''}
                </div>
                <div class="class-actions">
                  <button class="btn-icon" onclick="editRoutine(${c.id})" title="Edit Class"><i class="fa-solid fa-pen"></i></button>
                  <button class="btn-icon btn-delete" onclick="deleteRoutine(${c.id})" title="Delete Class"><i class="fa-solid fa-trash"></i></button>
                </div>
              </div>
            `).join('')}
          </div>
        `}
      </div>
    `;
  });

  container.innerHTML = html;
}

function renderGridView(routines) {
  const container = document.getElementById('routine-grid-container');
  if (!container) return;

  const grouped = {};
  DAYS_ORDER.forEach(day => grouped[day] = []);
  routines.forEach(r => {
    if (grouped[r.day_of_week]) {
      grouped[r.day_of_week].push(r);
    }
  });

  container.innerHTML = DAYS_ORDER.map(day => {
    const isOffDay = currentOffDays.includes(day);
    return `
      <div class="day-column" style="${isOffDay ? 'border-color: #c084fc; background-color: #faf5ff;' : ''}">
        <div class="day-header" style="${isOffDay ? 'background-color: #f3e8ff; color: #7e22ce;' : ''}">
          ${day} ${isOffDay ? '🌴' : ''}
        </div>
        <div class="day-body">
          ${grouped[day].length === 0 ? `
            <div style="font-size: 12px; color: ${isOffDay ? '#7e22ce' : 'var(--text-light)'}; text-align: center; margin-top: 20px; font-weight: 600;">
              ${isOffDay ? 'Off Day 🌴' : 'No Classes'}
            </div>
          ` : grouped[day].map(c => `
            <div class="grid-class-card">
              <div class="time">${formatTime12(c.start_time)} - ${formatTime12(c.end_time)}</div>
              <div class="course">${escapeHTML(c.course_name)} (${escapeHTML(c.course_code)})</div>
              <div class="teacher"><i class="fa-solid fa-chalkboard-user"></i> ${escapeHTML(c.teacher_name)}</div>
              <div class="room"><i class="fa-solid fa-door-open"></i> ${escapeHTML(c.room)}</div>
            </div>
          `).join('')}
        </div>
      </div>
    `;
  }).join('');
}

function openRoutineModal(routineData = null) {
  const title = document.getElementById('modal-routine-title');
  const idInput = document.getElementById('routine-id');
  const courseName = document.getElementById('course_name');
  const courseCode = document.getElementById('course_code');
  const teacherName = document.getElementById('teacher_name');
  const dayOfWeek = document.getElementById('day_of_week');
  const room = document.getElementById('room');
  const startTime = document.getElementById('start_time');
  const endTime = document.getElementById('end_time');
  const section = document.getElementById('section');
  const semester = document.getElementById('semester');
  const notes = document.getElementById('notes');

  if (routineData) {
    title.textContent = 'Edit Class Routine';
    idInput.value = routineData.id;
    courseName.value = routineData.course_name;
    courseCode.value = routineData.course_code;
    teacherName.value = routineData.teacher_name;
    dayOfWeek.value = routineData.day_of_week;
    room.value = routineData.room;
    startTime.value = routineData.start_time;
    endTime.value = routineData.end_time;
    section.value = routineData.section || '';
    semester.value = routineData.semester || '';
    notes.value = routineData.notes || '';
  } else {
    title.textContent = 'Add Class Routine';
    idInput.value = '';
    document.getElementById('routine-form').reset();
    dayOfWeek.value = 'Sunday';
  }

  openModal('routine-modal');
}

async function editRoutine(id) {
  try {
    const res = await fetch('/api/routines');
    const data = await res.json();
    if (data.success) {
      const routine = data.routines.find(r => r.id === id);
      if (routine) {
        openRoutineModal(routine);
      } else {
        showToast('Routine not found', 'error');
      }
    }
  } catch (err) {
    console.error('Error editing routine:', err);
    showToast('Failed to fetch routine details', 'error');
  }
}

async function deleteRoutine(id) {
  if (!confirm('Are you sure you want to delete this class routine?')) {
    return;
  }

  try {
    const res = await fetch(`/api/routines/${id}`, {
      method: 'DELETE'
    });
    const data = await res.json();

    if (data.success) {
      showToast('Class routine deleted successfully', 'success');
      loadRoutines();
    } else {
      showToast(data.error || 'Failed to delete class routine', 'error');
    }
  } catch (err) {
    console.error('Error deleting routine:', err);
    showToast('Network error during deletion', 'error');
  }
}

async function handleRoutineFormSubmit(e) {
  e.preventDefault();

  const id = document.getElementById('routine-id').value;
  const startTime = document.getElementById('start_time').value;
  const endTime = document.getElementById('end_time').value;

  if (startTime >= endTime) {
    showToast('End time must be strictly after start time', 'error');
    return;
  }

  const payload = {
    course_name: document.getElementById('course_name').value.trim(),
    course_code: document.getElementById('course_code').value.trim(),
    teacher_name: document.getElementById('teacher_name').value.trim(),
    day_of_week: document.getElementById('day_of_week').value,
    room: document.getElementById('room').value.trim(),
    start_time: startTime,
    end_time: endTime,
    section: document.getElementById('section').value.trim(),
    semester: document.getElementById('semester').value.trim(),
    notes: document.getElementById('notes').value.trim()
  };

  const url = id ? `/api/routines/${id}` : '/api/routines';
  const method = id ? 'PUT' : 'POST';

  try {
    const res = await fetch(url, {
      method: method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (data.success) {
      showToast(id ? 'Class updated successfully' : 'Class added successfully', 'success');
      closeModal('routine-modal');
      loadRoutines();
    } else {
      showToast(data.error || 'Failed to save class routine', 'error');
    }
  } catch (err) {
    console.error('Error saving routine:', err);
    showToast('Failed to connect to server', 'error');
  }
}
