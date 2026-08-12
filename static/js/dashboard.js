// ClassMate Dashboard JavaScript Logic

document.addEventListener('DOMContentLoaded', () => {
  fetchDashboardData();
  initQuickDateForm();
});

async function fetchDashboardData() {
  try {
    const res = await fetch('/api/dashboard');
    const data = await res.json();

    if (!data.success) {
      showToast('Failed to load dashboard data', 'error');
      return;
    }

    renderHeader(data.settings);
    renderSummary(data.summary);
    renderReminders(data.reminders);
    renderTodayClasses(data.today);
    renderTomorrowClasses(data.tomorrow);
    renderUpcomingEvents(data.upcoming_events);

  } catch (err) {
    console.error('Error fetching dashboard:', err);
    showToast('Network error fetching dashboard', 'error');
  }
}

function renderHeader(settings) {
  if (!settings) return;
  const welcomeName = document.getElementById('welcome-name') || document.getElementById('welcome-text');
  const subWelcome = document.getElementById('sub-welcome');

  if (welcomeName) {
    welcomeName.textContent = `${settings.student_name || 'Student'} 👋`;
  }
  if (subWelcome) {
    const uni = settings.university_name || 'Daffodil International University';
    const dept = settings.department || 'Computing and Information System';
    const sem = settings.semester ? ` (${settings.semester})` : '';
    subWelcome.textContent = `${uni} · ${dept}${sem}`;
  }
}

function renderSummary(summary) {
  if (!summary) return;

  const todayCnt = document.getElementById('stat-today-count');
  const tmrwCnt = document.getElementById('stat-tomorrow-count');
  const eventsCnt = document.getElementById('stat-events-count');
  const nextCls = document.getElementById('stat-next-class');

  if (todayCnt) todayCnt.textContent = summary.today_classes_count || 0;
  if (tmrwCnt) tmrwCnt.textContent = summary.tomorrow_classes_count || 0;
  if (eventsCnt) eventsCnt.textContent = summary.upcoming_events_count || 0;

  if (nextCls) {
    if (summary.next_class) {
      const nc = summary.next_class;
      nextCls.textContent = `${nc.course_code} (${formatTime12(nc.start_time)})`;
      nextCls.title = `${nc.course_name} at ${formatTime12(nc.start_time)} in ${nc.room}`;
    } else {
      nextCls.textContent = 'None Today';
    }
  }
}

function renderReminders(reminders) {
  const container = document.getElementById('reminder-container');
  const titleEl = document.getElementById('reminder-title');
  const msgEl = document.getElementById('reminder-message');

  if (!reminders || reminders.length === 0) {
    if (container) container.style.display = 'none';
    return;
  }

  const primaryRem = reminders[0];
  if (titleEl) titleEl.textContent = primaryRem.title;
  if (msgEl) msgEl.textContent = primaryRem.message;
}

function renderTodayClasses(todayData) {
  const container = document.getElementById('today-classes-list');
  const dayLabel = document.getElementById('today-day-label');

  if (dayLabel && todayData) {
    dayLabel.textContent = todayData.is_off_day ? `${todayData.day_of_week} (Off Day 🌴)` : todayData.day_of_week;
  }

  if (todayData && todayData.is_off_day) {
    container.innerHTML = `
      <div class="empty-state" style="background-color: var(--primary-light); border-radius: var(--border-radius-md); padding: 24px;">
        <i class="fa-solid fa-umbrella-beach" style="color: var(--primary); font-size: 36px; margin-bottom: 8px;"></i>
        <h4 style="color: var(--primary); font-weight: 800; font-size: 16px;">Off Day 🌴</h4>
        <p style="color: var(--text-muted); font-size: 13px; margin-top: 4px;">Today is configured as your weekly Off Day. No classes scheduled!</p>
      </div>
    `;
    return;
  }

  if (!todayData || !todayData.classes || todayData.classes.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-calendar-xmark"></i>
        <p>No classes scheduled for today.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = todayData.classes.map(c => `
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

function renderTomorrowClasses(tomorrowData) {
  const container = document.getElementById('tomorrow-classes-list');
  const dateLabel = document.getElementById('tomorrow-date-label');

  if (dateLabel && tomorrowData) {
    dateLabel.textContent = tomorrowData.is_off_day ? `Tomorrow — ${tomorrowData.day_of_week} (Off Day 🌴)` : `Tomorrow — ${tomorrowData.day_of_week}`;
  }

  if (tomorrowData && tomorrowData.is_off_day) {
    container.innerHTML = `
      <div class="empty-state" style="background-color: #f3e8ff; border-radius: var(--border-radius-md); padding: 24px;">
        <i class="fa-solid fa-mug-hot" style="color: var(--secondary); font-size: 36px; margin-bottom: 8px;"></i>
        <h4 style="color: var(--secondary); font-weight: 800; font-size: 16px;">Tomorrow is an Off Day 🌴</h4>
        <p style="color: var(--text-muted); font-size: 13px; margin-top: 4px;">Enjoy your day off!</p>
      </div>
    `;
    return;
  }

  if (!tomorrowData || !tomorrowData.classes || tomorrowData.classes.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-mug-hot"></i>
        <p>No classes scheduled for tomorrow.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = tomorrowData.classes.map(c => `
    <div class="class-card">
      <div class="class-time">
        <span class="time-badge" style="background-color: #f3e8ff; color: #7e22ce;">${formatTime12(c.start_time)}</span>
      </div>
      <div class="class-main">
        <h4>${escapeHTML(c.course_name)}</h4>
        <div class="class-meta">
          <span><i class="fa-solid fa-chalkboard-user"></i> ${escapeHTML(c.teacher_name)}</span>
          <span><i class="fa-solid fa-door-open"></i> ${escapeHTML(c.room)}</span>
        </div>
      </div>
    </div>
  `).join('');
}

function renderUpcomingEvents(events) {
  const container = document.getElementById('dashboard-events-list');

  if (!events || events.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-circle-check"></i>
        <p>No upcoming academic events.</p>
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
        </div>
        <div class="event-date-box">
          <div class="date">${escapeHTML(e.event_date)}</div>
          <div class="time"><i class="fa-regular fa-clock"></i> ${formatTime12(e.event_time)}</div>
        </div>
      </div>
    `;
  }).join('');
}

function initQuickDateForm() {
  const form = document.getElementById('quick-date-form');
  const input = document.getElementById('quick-date-picker');

  if (input) {
    // Default to today
    const today = new Date().toISOString().split('T')[0];
    input.value = today;
  }

  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const dateVal = input.value;
      if (dateVal) {
        window.location.href = `/calendar?date=${dateVal}`;
      }
    });
  }
}
