from flask import Blueprint, request, jsonify
from models import db
from models.settings import StudentSettings

setting_bp = Blueprint('setting_bp', __name__)

@setting_bp.route('/api/settings', methods=['GET'])
def get_settings():
    settings = StudentSettings.query.first()
    if not settings:
        settings = StudentSettings()
        db.session.add(settings)
        db.session.commit()

    return jsonify({
        'success': True,
        'settings': settings.to_dict()
    })

@setting_bp.route('/api/settings', methods=['POST', 'PUT'])
def update_settings():
    data = request.get_json() or {}
    settings = StudentSettings.query.first()
    if not settings:
        settings = StudentSettings()
        db.session.add(settings)

    if 'student_name' in data and str(data['student_name']).strip():
        settings.student_name = data['student_name'].strip()
    if 'university_name' in data and str(data['university_name']).strip():
        settings.university_name = data['university_name'].strip()
    if 'department' in data and str(data['department']).strip():
        settings.department = data['department'].strip()
    if 'batch' in data:
        settings.batch = data['batch'].strip()
    if 'section' in data:
        settings.section = data['section'].strip()
    if 'semester' in data:
        settings.semester = data['semester'].strip()

    if 'off_days' in data:
        if isinstance(data['off_days'], list):
            settings.off_days = ','.join([d.strip() for d in data['off_days'] if d.strip()])
        else:
            settings.off_days = str(data['off_days']).strip()

    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Student profile updated successfully.',
        'settings': settings.to_dict()
    })
