from flask import Blueprint, jsonify
from datetime import datetime, timedelta
from models import db
from models.routine import Routine
from models.event import Event
from models.settings import StudentSettings

dashboard_bp = Blueprint('dashboard_bp', __name__)

@dashboard_bp.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    now = datetime.now()
    today_str = now.strftime('%Y-%m-%d')
    today_day_of_week = now.strftime('%A')
    formatted_today = now.strftime('%A, %B %d, %Y')

    tomorrow_dt = now + timedelta(days=1)
    tomorrow_str = tomorrow_dt.strftime('%Y-%m-%d')
    tomorrow_day_of_week = tomorrow_dt.strftime('%A')
    formatted_tomorrow = tomorrow_dt.strftime('%A, %B %d, %Y')

    # Fetch today's classes
    today_classes = Routine.query.filter(Routine.day_of_week.ilike(today_day_of_week)).all()
    today_classes.sort(key=lambda r: r.start_time)

    # Fetch tomorrow's classes
    tomorrow_classes = Routine.query.filter(Routine.day_of_week.ilike(tomorrow_day_of_week)).all()
    tomorrow_classes.sort(key=lambda r: r.start_time)

    # Fetch upcoming events
    upcoming_events = Event.query.filter(Event.event_date >= today_str).all()
    upcoming_events.sort(key=lambda e: (e.event_date, e.event_time))

    # Calculate Next Class
    next_class = None
    current_time_str = now.strftime('%H:%M')
    
    # 1) Check remaining today
    for c in today_classes:
        if c.start_time > current_time_str:
            next_class = {
                'id': c.id,
                'course_name': c.course_name,
                'course_code': c.course_code,
                'teacher_name': c.teacher_name,
                'start_time': c.start_time,
                'end_time': c.end_time,
                'room': c.room,
                'is_today': True,
                'label': 'Today'
            }
            break

    # 2) If no remaining class today, take first class tomorrow
    if not next_class and tomorrow_classes:
        first_tmrw = tomorrow_classes[0]
        next_class = {
            'id': first_tmrw.id,
            'course_name': first_tmrw.course_name,
            'course_code': first_tmrw.course_code,
            'teacher_name': first_tmrw.teacher_name,
            'start_time': first_tmrw.start_time,
            'end_time': first_tmrw.end_time,
            'room': first_tmrw.room,
            'is_today': False,
            'label': 'Tomorrow'
        }

    # Student settings profile & off days
    settings_obj = StudentSettings.query.first()
    settings_dict = settings_obj.to_dict() if settings_obj else {
        'student_name': 'Alex Morgan',
        'university_name': 'State Tech University',
        'department': 'Computer Science',
        'batch': '2024',
        'section': 'A',
        'semester': '3rd Year',
        'off_days': 'Friday,Saturday',
        'off_days_list': ['Friday', 'Saturday']
    }

    off_days_list = settings_dict.get('off_days_list', [])
    is_today_off = today_day_of_week in off_days_list
    is_tomorrow_off = tomorrow_day_of_week in off_days_list

    # Dynamic Reminders
    reminders = []
    if is_today_off:
        reminders.append({
            'type': 'offday',
            'title': '🌴 Today is an Off Day',
            'message': f"Happy Off Day! ({today_day_of_week}) No classes scheduled today."
        })

    if is_tomorrow_off:
        reminders.append({
            'type': 'offday',
            'title': '🌴 Tomorrow is an Off Day',
            'message': f"Tomorrow ({tomorrow_day_of_week}) is an Off Day. Enjoy your break!"
        })
    elif len(tomorrow_classes) > 0:
        cls_text = "class" if len(tomorrow_classes) == 1 else "classes"
        reminders.append({
            'type': 'class',
            'title': 'Tomorrow\'s Classes',
            'message': f"Tomorrow ({tomorrow_day_of_week}) you have {len(tomorrow_classes)} {cls_text} scheduled."
        })
    else:
        reminders.append({
            'type': 'info',
            'title': 'Tomorrow\'s Schedule',
            'message': f"No classes scheduled for tomorrow ({tomorrow_day_of_week})."
        })

    return jsonify({
        'success': True,
        'today': {
            'date_str': today_str,
            'day_of_week': today_day_of_week,
            'formatted': formatted_today,
            'is_off_day': is_today_off,
            'classes': [c.to_dict(target_date=today_str) for c in today_classes]
        },
        'tomorrow': {
            'date_str': tomorrow_str,
            'day_of_week': tomorrow_day_of_week,
            'formatted': formatted_tomorrow,
            'is_off_day': is_tomorrow_off,
            'classes': [c.to_dict(target_date=tomorrow_str) for c in tomorrow_classes]
        },
        'upcoming_events': [e.to_dict() for e in upcoming_events[:5]], # Top 5 upcoming
        'summary': {
            'today_classes_count': len(today_classes),
            'tomorrow_classes_count': len(tomorrow_classes),
            'upcoming_events_count': len(upcoming_events),
            'next_class': next_class
        },
        'reminders': reminders,
        'settings': settings_dict
    })
