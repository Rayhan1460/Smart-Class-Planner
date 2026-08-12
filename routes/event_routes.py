from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from models import db
from models.event import Event

event_bp = Blueprint('event_bp', __name__)

VALID_EVENT_TYPES = ['Quiz', 'Assignment', 'Presentation', 'Exam', 'Project', 'Other']

def validate_event_data(data):
    if not data.get('title') or str(data.get('title')).strip() == '':
        return False, "Title is required."

    event_type = str(data.get('event_type', '')).strip().title()
    if event_type not in [t.title() for t in VALID_EVENT_TYPES]:
        return False, f"Invalid event type. Must be one of: {', '.join(VALID_EVENT_TYPES)}"

    event_date = str(data.get('event_date', '')).strip()
    try:
        datetime.strptime(event_date, '%Y-%m-%d')
    except ValueError:
        return False, "Invalid event date format. Use YYYY-MM-DD."

    event_time = str(data.get('event_time', '')).strip()
    try:
        datetime.strptime(event_time, '%H:%M')
    except ValueError:
        return False, "Invalid event time format. Use HH:MM in 24-hour format."

    return True, None

@event_bp.route('/api/events', methods=['GET'])
def get_events():
    timeframe = request.args.get('timeframe', 'all').strip().lower()
    event_type = request.args.get('event_type', '').strip()
    course_filter = request.args.get('course', '').strip()
    search_q = request.args.get('q', '').strip()
    custom_date = request.args.get('date', '').strip()

    today_dt = datetime.now()
    today_str = today_dt.strftime('%Y-%m-%d')

    query = Event.query

    if event_type and event_type.lower() != 'all':
        query = query.filter(Event.event_type.ilike(event_type))

    if course_filter and course_filter.lower() != 'all':
        query = query.filter(Event.course_name.ilike(f"%{course_filter}%"))

    if search_q:
        search_pattern = f"%{search_q}%"
        query = query.filter(
            db.or_(
                Event.title.ilike(search_pattern),
                Event.course_name.ilike(search_pattern),
                Event.description.ilike(search_pattern),
                Event.event_type.ilike(search_pattern)
            )
        )

    if timeframe == 'today':
        query = query.filter(Event.event_date == today_str)
    elif timeframe == 'tomorrow':
        tomorrow_str = (today_dt + timedelta(days=1)).strftime('%Y-%m-%d')
        query = query.filter(Event.event_date == tomorrow_str)
    elif timeframe == 'this_week':
        # Start of week (Sunday) to end of week (Saturday)
        start_of_week = today_dt - timedelta(days=(today_dt.weekday() + 1) % 7)
        end_of_week = start_of_week + timedelta(days=6)
        query = query.filter(Event.event_date >= start_of_week.strftime('%Y-%m-%d'),
                             Event.event_date <= end_of_week.strftime('%Y-%m-%d'))
    elif timeframe == 'this_month':
        start_of_month = today_dt.strftime('%Y-%m-01')
        # next month first day minus 1 day for end of month
        if today_dt.month == 12:
            next_month = datetime(today_dt.year + 1, 1, 1)
        else:
            next_month = datetime(today_dt.year, today_dt.month + 1, 1)
        end_of_month = (next_month - timedelta(days=1)).strftime('%Y-%m-%d')
        query = query.filter(Event.event_date >= start_of_month, Event.event_date <= end_of_month)
    elif timeframe == 'custom' and custom_date:
        query = query.filter(Event.event_date == custom_date)

    events = query.all()
    # Sort by date then time
    events.sort(key=lambda e: (e.event_date, e.event_time))

    return jsonify({
        'success': True,
        'count': len(events),
        'events': [e.to_dict() for e in events]
    })

@event_bp.route('/api/events/upcoming', methods=['GET'])
def get_upcoming_events():
    today_str = datetime.now().strftime('%Y-%m-%d')
    events = Event.query.filter(Event.event_date >= today_str).all()
    events.sort(key=lambda e: (e.event_date, e.event_time))

    return jsonify({
        'success': True,
        'count': len(events),
        'events': [e.to_dict() for e in events]
    })

@event_bp.route('/api/events/date/<string:date_str>', methods=['GET'])
def get_events_by_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    events = Event.query.filter_by(event_date=date_str).all()
    events.sort(key=lambda e: e.event_time)

    return jsonify({
        'success': True,
        'date': date_str,
        'count': len(events),
        'events': [e.to_dict() for e in events]
    })

@event_bp.route('/api/events', methods=['POST'])
def create_event():
    data = request.get_json() or {}
    is_valid, err_msg = validate_event_data(data)
    if not is_valid:
        return jsonify({'success': False, 'error': err_msg}), 400

    # Capitalize proper type e.g. Quiz, Assignment
    etype_capitalized = next((t for t in VALID_EVENT_TYPES if t.lower() == data['event_type'].strip().lower()), 'Other')

    new_event = Event(
        title=data['title'].strip(),
        event_type=etype_capitalized,
        course_name=data.get('course_name', '').strip(),
        event_date=data['event_date'].strip(),
        event_time=data['event_time'].strip(),
        description=data.get('description', '').strip()
    )

    db.session.add(new_event)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Academic event added successfully.',
        'event': new_event.to_dict()
    }), 201

@event_bp.route('/api/events/<int:event_id>', methods=['PUT'])
def update_event(event_id):
    event = db.session.get(Event, event_id)
    if not event:
        return jsonify({'success': False, 'error': 'Event not found.'}), 404

    data = request.get_json() or {}
    is_valid, err_msg = validate_event_data(data)
    if not is_valid:
        return jsonify({'success': False, 'error': err_msg}), 400

    etype_capitalized = next((t for t in VALID_EVENT_TYPES if t.lower() == data['event_type'].strip().lower()), 'Other')

    event.title = data['title'].strip()
    event.event_type = etype_capitalized
    event.course_name = data.get('course_name', '').strip()
    event.event_date = data['event_date'].strip()
    event.event_time = data['event_time'].strip()
    event.description = data.get('description', '').strip()

    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Academic event updated successfully.',
        'event': event.to_dict()
    })

@event_bp.route('/api/events/<int:event_id>', methods=['DELETE'])
def delete_event(event_id):
    event = db.session.get(Event, event_id)
    if not event:
        return jsonify({'success': False, 'error': 'Event not found.'}), 404

    db.session.delete(event)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Academic event deleted successfully.'
    })
