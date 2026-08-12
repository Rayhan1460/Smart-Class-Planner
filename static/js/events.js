// ClassMate Academic Events JavaScript Logic

document.addEventListener('DOMContentLoaded', () => {
  initEventListeners();
  loadEvents();
});

function initEventListeners() {
  const searchInput = document.getElementById('event-search');
  const timeframeFilter = document.getElementById('filter-timeframe');
  const customDateInput = document.getElementById('filter-custom-date');
  const typeFilter = document.getElementById('filter-event-type');

  if (searchInput) {
    let debounceTimer;
    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(loadEvents, 300);
    });
  }

  if (timeframeFilter) {
    timeframeFilter.addEventListener('change', () => {
      if (timeframeFilter.value === 'custom') {
        customDateInput.style.display = 'inline-block';
        customDateInput.value = new Date().toISOString().split('T')[0];
      } else {
        customDateInput.style.display = 'none';
      }
      loadEvents();
    });
  }

  if (customDateInput) {
    customDateInput.addEventListener('change', loadEvents);
  }

  if (typeFilter) {
    typeFilter.addEventListener('change', loadEvents);
  }

  // Modal open/close
  const openBtn = document.getElementById('open-add-event-modal');
  const closeBtn = document.getElementById('close-event-modal');
  const cancelBtn = document.getElementById('cancel-event-modal');
  const form = document.getElementById('event-form');

  if (openBtn) openBtn.addEventListener('click', () => openEventModal());
  if (closeBtn) closeBtn.addEventListener('click', () => closeModal('event-modal'));
  if (cancelBtn) cancelBtn.addEventListener('click', () => closeModal('event-modal'));

  if (form) form.addEventListener('submit', handleEventFormSubmit);
}

async function loadEvents() {
  const searchVal = document.getElementById('event-search')?.value.trim() || '';
  const timeframe = document.getElementById('filter-timeframe')?.value || 'all';
  const customDate = document.getElementById('filter-custom-date')?.value || '';
  const typeVal = document.getElementById('filter-event-type')?.value || 'all';

  const queryParams = new URLSearchParams();
  if (searchVal) queryParams.append('q', searchVal);
  if (timeframe !== 'all') queryParams.append('timeframe', timeframe);
  if (timeframe === 'custom' && customDate) queryParams.append('date', customDate);
  if (typeVal !== 'all') queryParams.append('event_type', typeVal);

  try {
    const res = await fetch(`/api/events?${queryParams.toString()}`);
    const data = await res.json();

    if (!data.success) {
      showToast(data.error || 'Failed to load events', 'error');
      return;
    }

    renderEvents(data.events);

  } catch (err) {
    console.error('Error loading events:', err);
    showToast('Failed to connect to server', 'error');
  }
}

function renderEvents(events) {
  const container = document.getElementById('events-container');
  const badgeEl = document.getElementById('events-count-badge');

  if (badgeEl) {
    badgeEl.textContent = `${events ? events.length : 0} ${events && events.length === 1 ? 'event' : 'events'}`;
  }

  if (!events || events.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-calendar-check"></i>
        <p>No academic events found matching your filter criteria.</p>
      </div>
    `;
    return;
  }

  container.innerHTML = events.map(e => {
    const badgeClass = `badge-${e.event_type.toLowerCase()}`;
    return `
      <div class="event-card">
        <div style="display: flex; gap: 16px; align-items: center; flex: 1;">
          <div style="min-width: 90px; text-align: center; border-right: 1px solid var(--border-color); padding-right: 16px;">
            <span class="event-badge ${badgeClass}">${escapeHTML(e.event_type)}</span>
            <div style="font-size: 13px; font-weight: 700; color: var(--text-main); margin-top: 4px;">${escapeHTML(e.event_date)}</div>
            <div style="font-size: 12px; color: var(--text-muted);">${formatTime12(e.event_time)}</div>
          </div>
          <div class="event-info" style="flex: 1;">
            <h4 style="font-size: 16px; font-weight: 700;">${escapeHTML(e.title)}</h4>
            <p style="font-size: 13px; color: var(--primary); font-weight: 600;"><i class="fa-solid fa-book"></i> ${escapeHTML(e.course_name || 'General Academic')}</p>
            ${e.description ? `<p style="font-size: 13px; color: var(--text-muted); margin-top: 4px;">${escapeHTML(e.description)}</p>` : ''}
          </div>
        </div>
        <div class="class-actions">
          <button class="btn-icon" onclick="editEvent(${e.id})" title="Edit Event"><i class="fa-solid fa-pen"></i></button>
          <button class="btn-icon btn-delete" onclick="deleteEvent(${e.id})" title="Delete Event"><i class="fa-solid fa-trash"></i></button>
        </div>
      </div>
    `;
  }).join('');
}

function openEventModal(eventData = null) {
  const title = document.getElementById('modal-event-title');
  const idInput = document.getElementById('event-id');
  const etitle = document.getElementById('event_title');
  const etype = document.getElementById('event_type');
  const ecourse = document.getElementById('event_course');
  const edate = document.getElementById('event_date');
  const etime = document.getElementById('event_time');
  const edesc = document.getElementById('event_description');

  if (eventData) {
    title.textContent = 'Edit Academic Event';
    idInput.value = eventData.id;
    etitle.value = eventData.title;
    etype.value = eventData.event_type;
    ecourse.value = eventData.course_name || '';
    edate.value = eventData.event_date;
    etime.value = eventData.event_time;
    edesc.value = eventData.description || '';
  } else {
    title.textContent = 'Add Academic Event';
    idInput.value = '';
    document.getElementById('event-form').reset();
    edate.value = new Date().toISOString().split('T')[0];
    etime.value = '10:00';
  }

  openModal('event-modal');
}

async function editEvent(id) {
  try {
    const res = await fetch('/api/events');
    const data = await res.json();
    if (data.success) {
      const ev = data.events.find(e => e.id === id);
      if (ev) {
        openEventModal(ev);
      } else {
        showToast('Event not found', 'error');
      }
    }
  } catch (err) {
    console.error('Error editing event:', err);
    showToast('Failed to fetch event details', 'error');
  }
}

async function deleteEvent(id) {
  if (!confirm('Are you sure you want to delete this academic event?')) {
    return;
  }

  try {
    const res = await fetch(`/api/events/${id}`, { method: 'DELETE' });
    const data = await res.json();

    if (data.success) {
      showToast('Academic event deleted successfully', 'success');
      loadEvents();
    } else {
      showToast(data.error || 'Failed to delete event', 'error');
    }
  } catch (err) {
    console.error('Error deleting event:', err);
    showToast('Network error during deletion', 'error');
  }
}

async function handleEventFormSubmit(e) {
  e.preventDefault();

  const id = document.getElementById('event-id').value;
  const payload = {
    title: document.getElementById('event_title').value.trim(),
    event_type: document.getElementById('event_type').value,
    course_name: document.getElementById('event_course').value.trim(),
    event_date: document.getElementById('event_date').value,
    event_time: document.getElementById('event_time').value,
    description: document.getElementById('event_description').value.trim()
  };

  const url = id ? `/api/events/${id}` : '/api/events';
  const method = id ? 'PUT' : 'POST';

  try {
    const res = await fetch(url, {
      method: method,
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    const data = await res.json();

    if (data.success) {
      showToast(id ? 'Event updated successfully' : 'Event added successfully', 'success');
      closeModal('event-modal');
      loadEvents();
    } else {
      showToast(data.error || 'Failed to save event', 'error');
    }
  } catch (err) {
    console.error('Error saving event:', err);
    showToast('Failed to connect to server', 'error');
  }
}
