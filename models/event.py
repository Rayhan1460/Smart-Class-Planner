from datetime import datetime
from models import db

class Event(db.Model):
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    event_type = db.Column(db.String(50), nullable=False) # Quiz, Assignment, Presentation, Exam, Project, Other
    course_name = db.Column(db.String(100), nullable=True, default='')
    event_date = db.Column(db.String(10), nullable=False)  # YYYY-MM-DD
    event_time = db.Column(db.String(10), nullable=False)  # HH:MM (24-hour format)
    description = db.Column(db.Text, nullable=True, default='')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'event_type': self.event_type,
            'course_name': self.course_name or '',
            'event_date': self.event_date,
            'event_time': self.event_time,
            'description': self.description or '',
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
