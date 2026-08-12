from datetime import datetime
from models import db

class FCMToken(db.Model):
    __tablename__ = 'fcm_tokens'

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(500), unique=True, nullable=False)
    device_name = db.Column(db.String(150), nullable=True, default='Web Browser')
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'token': self.token,
            'device_name': self.device_name,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class NotificationLog(db.Model):
    __tablename__ = 'notification_logs'

    id = db.Column(db.Integer, primary_key=True)
    notification_type = db.Column(db.String(50), nullable=False) # tomorrow_classes, class_reminder, event_reminder, test
    reference_id = db.Column(db.String(100), nullable=True) # e.g. "routine_1_2026-08-09" or "event_3"
    scheduled_for = db.Column(db.String(50), nullable=True)
    sent_at = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(20), default='sent')

    def to_dict(self):
        return {
            'id': self.id,
            'notification_type': self.notification_type,
            'reference_id': self.reference_id,
            'scheduled_for': self.scheduled_for,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None,
            'status': self.status
        }
