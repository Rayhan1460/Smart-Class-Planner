from flask import Blueprint, request, jsonify
from datetime import datetime
from models import db
from models.notification import FCMToken, NotificationLog
from services.fcm_service import send_push_notification, init_firebase

notification_bp = Blueprint('notification_bp', __name__)

@notification_bp.route('/api/notifications/register-token', methods=['POST'])
def register_token():
    data = request.get_json() or {}
    token_str = data.get('token', '').strip()
    device_name = data.get('device_name', 'Web Browser').strip()

    if not token_str:
        return jsonify({'success': False, 'error': 'FCM Token is required.'}), 400

    existing_token = FCMToken.query.filter_by(token=token_str).first()
    if existing_token:
        existing_token.is_active = True
        existing_token.device_name = device_name
        existing_token.updated_at = datetime.now()
    else:
        new_token = FCMToken(
            token=token_str,
            device_name=device_name,
            is_active=True
        )
        db.session.add(new_token)

    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Notification token registered successfully.'
    })

@notification_bp.route('/api/notifications/test', methods=['POST'])
def send_test_notification():
    data = request.get_json() or {}
    target_token_str = data.get('token', '').strip()

    if target_token_str:
        tokens = [FCMToken(token=target_token_str, device_name='Test Device')]
    else:
        tokens = FCMToken.query.filter_by(is_active=True).all()

    if not tokens:
        return jsonify({
            'success': False,
            'error': 'No active notification tokens found. Please enable browser notifications first.'
        }), 400

    title = "Test Notification"
    body = "Your ClassMate notifications are working correctly."

    success_cnt, fail_cnt = send_push_notification(tokens, title, body, data={'type': 'test'})

    # Log test notification
    log_entry = NotificationLog(
        notification_type='test',
        reference_id='test_trigger',
        scheduled_for=datetime.now().strftime('%Y-%m-%d'),
        status='sent' if success_cnt > 0 else 'failed'
    )
    db.session.add(log_entry)
    db.session.commit()

    return jsonify({
        'success': True,
        'message': 'Test notification sent successfully.',
        'sent_count': success_cnt,
        'failed_count': fail_cnt
    })

@notification_bp.route('/api/notifications/settings', methods=['GET', 'PUT'])
def notification_settings():
    fb_status = init_firebase()
    active_tokens_count = FCMToken.query.filter_by(is_active=True).count()

    return jsonify({
        'success': True,
        'firebase_enabled': fb_status,
        'active_devices_count': active_tokens_count
    })
