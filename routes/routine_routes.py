from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db
from models.routine import Routine
from models.event import Event
from models.settings import StudentSettings

routine_bp = Blueprint('routine_bp', __name__)

VALID_DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

def validate_routine_data(data):
    required_fields = ['course_name', 'course_code', 'teacher_name', 'day_of_week', 'start_time', 'end_time', 'room']
    for field in required_fields:
        if not data.get(field) or str(data.get(field)).strip() == '':
            return False, f"Field '{field.replace('_', ' ').title()}' is required."

    day = data.get('day_of_week').strip().title()
    if day not in VALID_DAYS:
        return False, f"Invalid day of week. Must be one of: {', '.join(VALID_DAYS)}"

    start_time = data.get('start_time').strip()
    end_time = data.get('end_time').strip()

    try:
        t_start = datetime.strptime(start_time, '%H:%M')
        t_end = datetime.strptime(end_time, '%H:%M')
        if t_start >= t_end:
            return False, "End time must be strictly after start time."
    except ValueError:
        return False, "Time format must be HH:MM in 24-hour format (e.g., 09:00)."

    return True, None

@routine_bp.route('/api/routines', methods=['GET'])
def get_routines():
    search_q = request.args.get('q', '').strip()
    day_filter = request.args.get('day', '').strip()
    teacher_filter = request.args.get('teacher', '').strip()
    room_filter = request.args.get('room', '').strip()
    course_filter = request.args.get('course', '').strip()

    query = Routine.query

    if day_filter and day_filter.lower() != 'all':
        query = query.filter(Routine.day_of_week.ilike(day_filter))

    if teacher_filter and teacher_filter.lower() != 'all':
        query = query.filter(Routine.teacher_name.ilike(f"%{teacher_filter}%"))

    if room_filter and room_filter.lower() != 'all':
        query = query.filter(Routine.room.ilike(f"%{room_filter}%"))

    if course_filter and course_filter.lower() != 'all':
        query = query.filter(Routine.course_name.ilike(f"%{course_filter}%"))

    if search_q:
        search_pattern = f"%{search_q}%"
        query = query.filter(
            db.or_(
                Routine.course_name.ilike(search_pattern),
                Routine.course_code.ilike(search_pattern),
                Routine.teacher_name.ilike(search_pattern),
                Routine.room.ilike(search_pattern),
                Routine.notes.ilike(search_pattern)
            )
        )

    routines = query.all()
    # Sort chronologically by start_time
    routines.sort(key=lambda r: r.start_time)

    return jsonify({
        'success': True,
        'count': len(routines),
        'routines': [r.to_dict() for r in routines]
    })

@routine_bp.route('/api/routines', methods=['POST'])
def create_routine():
    data = request.get_json() or {}
    is_valid, err_msg = validate_routine_data(data)
    if not is_valid:
        return jsonify({'success': False, 'error': err_msg}), 400

    new_routine = Routine(
        course_name=data['course_name'].strip(),
        course_code=data['course_code'].strip(),
        teacher_name=data['teacher_name'].strip(),
        day_of_week=data['day_of_week'].strip().title(),
        start_time=data['start_time'].strip(),
        end_time=data['end_time'].strip(),
        room=data['room'].strip(),
        section=data.get('section', '').strip(),
        semester=data.get('semester', '').strip(),
        notes=data.get('notes', '').strip()
    )

    db.session.add(new_routine)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Class routine added successfully.',
        'routine': new_routine.to_dict()
    }), 201

@routine_bp.route('/api/routines/<int:routine_id>', methods=['PUT'])
def update_routine(routine_id):
    routine = db.session.get(Routine, routine_id)
    if not routine:
        return jsonify({'success': False, 'error': 'Routine entry not found.'}), 404

    data = request.get_json() or {}
    is_valid, err_msg = validate_routine_data(data)
    if not is_valid:
        return jsonify({'success': False, 'error': err_msg}), 400

    routine.course_name = data['course_name'].strip()
    routine.course_code = data['course_code'].strip()
    routine.teacher_name = data['teacher_name'].strip()
    routine.day_of_week = data['day_of_week'].strip().title()
    routine.start_time = data['start_time'].strip()
    routine.end_time = data['end_time'].strip()
    routine.room = data['room'].strip()
    routine.section = data.get('section', '').strip()
    routine.semester = data.get('semester', '').strip()
    routine.notes = data.get('notes', '').strip()

    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Class routine updated successfully.',
        'routine': routine.to_dict()
    })

@routine_bp.route('/api/routines/<int:routine_id>', methods=['DELETE'])
def delete_routine(routine_id):
    routine = db.session.get(Routine, routine_id)
    if not routine:
        return jsonify({'success': False, 'error': 'Routine entry not found.'}), 404

    db.session.delete(routine)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Class routine deleted successfully.'
    })

@routine_bp.route('/api/routines/day/<string:day_name>', methods=['GET'])
def get_routines_by_day(day_name):
    formatted_day = day_name.strip().title()
    routines = Routine.query.filter(Routine.day_of_week.ilike(formatted_day)).all()
    routines.sort(key=lambda r: r.start_time)

    return jsonify({
        'success': True,
        'day': formatted_day,
        'count': len(routines),
        'routines': [r.to_dict(target_date=formatted_day) for r in routines]
    })

@routine_bp.route('/api/routines/date/<string:date_str>', methods=['GET'])
def get_schedule_by_date(date_str):
    try:
        dt = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid date format. Use YYYY-MM-DD.'}), 400

    day_of_week = dt.strftime('%A') # e.g. "Sunday"
    routines = Routine.query.filter(Routine.day_of_week.ilike(day_of_week)).all()
    routines.sort(key=lambda r: r.start_time)

    events = Event.query.filter_by(event_date=date_str).all()
    events.sort(key=lambda e: e.event_time)

    settings_obj = db.session.query(StudentSettings).first()
    off_days_list = settings_obj.to_dict().get('off_days_list', []) if settings_obj else ['Friday', 'Saturday']
    is_off_day = day_of_week in off_days_list

    return jsonify({
        'success': True,
        'date': date_str,
        'formatted_date': dt.strftime('%A, %B %d, %Y'),
        'day_of_week': day_of_week,
        'is_off_day': is_off_day,
        'classes_count': len(routines),
        'events_count': len(events),
        'routines': [r.to_dict(target_date=date_str) for r in routines],
        'events': [e.to_dict() for e in events]
    })
