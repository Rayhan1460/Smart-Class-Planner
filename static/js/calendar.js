// ClassMate Date Search & Calendar Logic

document.addEventListener('DOMContentLoaded', () => {
  initCalendar();
});

function initCalendar() {
  const dateInput = document.getElementById('calendar-date-input');
  const btnToday = document.getElementById('btn-select-today');
  const btnTomorrow = document.getElementById('btn-select-tomorrow');

  // Check URL query parameters e.g., ?date=2026-08-09
  const urlParams = new URLSearchParams(window.location.search);
  const paramDate = urlParams.get('date');

  const todayStr = new Date().toISOString().split('T')[0];
  const initialDate = paramDate || todayStr;

  if (dateInput) {
    dateInput.value = initialDate;
    dateInput.addEventListener('change', () => {
      loadDateSchedule(dateInput.value);
    });
  }

  if (btnToday) {
    btnToday.addEventListener('click', () => {
      if (dateInput) {
        dateInput.value = todayStr;
        loadDateSchedule(todayStr);
      }
    });
  }

  if (btnTomorrow) {
    btnTomorrow.addEventListener('click', () => {
      const tmrw = new Date();
      tmrw.setDate(tmrw.getDate() + 1);
      const tmrwStr = tmrw.toISOString().split('T')[0];
      if (dateInput) {
        dateInput.value = tmrwStr;
        loadDateSchedule(tmrwStr);
      }
    });
  }

  loadDateSchedule(initialDate);
}

async function loadDateSchedule(dateStr) {
  if (!dateStr) return;

  try {
    const res = await fetch(`/api/routines/date/${dateStr}`);
    const data = await res.json();

    if (!data.success) {
      showToast(data.error || 'Failed to fetch schedule for selected date', 'error');
      return;
    }

    renderCalendarHeader(data);
    renderCalendarClasses(data.routines, data.is_off_day);
    renderCalendarEvents(data.events);

  } catch (err) {
    console.error('Error fetching calendar date schedule:', err);
    showToast('Failed to connect to server', 'error');
  }
}

function renderCalendarHeader(data) {
  const headerDate = document.getElementById('calendar-selected-formatted-date');
  const classBadge = document.getElementById('calendar-class-badge');
  const eventBadge = document.getElementById('calendar-event-badge');

  if (headerDate) {
    headerDate.innerHTML = `${escapeHTML(data.formatted_date || data.date)} ${data.is_off_day ? '<span style="font-size: 16px; color: var(--secondary); font-weight: 700; margin-left: 8px;">🌴 Off Day</span>' : ''}`;
  }
  if (classBadge) {
    if (data.is_off_day) {
      classBadge.textContent = 'Off Day 🌴';
      classBadge.style.backgroundColor = 'var(--secondary)';
    } else {
      classBadge.textContent = `${data.classes_count || 0} ${data.classes_count === 1 ? 'Class' : 'Classes'}`;
      classBadge.style.backgroundColor = 'var(--primary)';
    }
  }
  if (eventBadge) {
    eventBadge.textContent = `${data.events_count || 0} ${data.events_count === 1 ? 'Event' : 'Events'}`;
  }
}

function renderCalendarClasses(routines, isOffDay = false) {
  const container = document.getElementById('calendar-classes-list');

  if (!routines || routines.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-umbrella-beach" style="font-size: 32px; color: var(--secondary); margin-bottom: 8px;"></i>
        <h4 style="color: var(--secondary); font-weight: 700; margin-bottom: 4px;">${isOffDay ? 'Off Day 🌴' : 'No Classes'}</h4>
        <p>${isOffDay ? 'This day is configured as an Off Day. No classes scheduled!' : 'No classes scheduled for this day.'}</p>
      </div>
    `;
    return;
  }

  container.innerHTML = routines.map(c => `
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
        </div>
      </div>
    </div>
  `).join('');
}

function renderCalendarEvents(events) {
  const container = document.getElementById('calendar-events-list');

  if (!events || events.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-circle-check"></i>
        <p>No academic events scheduled for this date.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = events.map(e => {
    const badgeClass = `badge-${e.event_type.toLowerCase()}`;
    return `
      <div class="event-card">
        <div class="event-info">
          <span class="event-badge ${badgeClass}">${escapeHTML(e.event_type)}</span>
          <h4>${escapeHTML(e.title)}</h4>
          <p><i class="fa-solid fa-book"></i> ${escapeHTML(e.course_name || 'General')}</p>
          ${e.description ? `<p style="font-size: 12px; color: var(--text-muted); margin-top: 4px;">${escapeHTML(e.description)}</p>` : ''}
        </div>
        <div class="event-date-box">
          <div class="time"><i class="fa-regular fa-clock"></i> ${formatTime12(e.event_time)}</div>
        </div>
      </div>
    `;
  }).join('');
}
