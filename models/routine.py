from datetime import datetime
from models import db

class Routine(db.Model):
    __tablename__ = 'routines'

    id = db.Column(db.Integer, primary_key=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_code = db.Column(db.String(20), nullable=False)
    teacher_name = db.Column(db.String(100), nullable=False)
    day_of_week = db.Column(db.String(15), nullable=False)  # Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday
    start_time = db.Column(db.String(10), nullable=False)   # HH:MM (24-hour format)
    end_time = db.Column(db.String(10), nullable=False)     # HH:MM (24-hour format)
    room = db.Column(db.String(50), nullable=False)
    section = db.Column(db.String(20), nullable=True, default='')
    semester = db.Column(db.String(50), nullable=True, default='')
    notes = db.Column(db.Text, nullable=True, default='')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def get_status(self, target_date=None):
        try:
            now = datetime.now()
            today_str = now.strftime('%Y-%m-%d')
            today_weekday = now.strftime('%A')
            current_time = now.strftime('%H:%M')

            # Determine relative day context
            if target_date:
                if isinstance(target_date, str):
                    try:
                        parsed_date = datetime.strptime(target_date, '%Y-%m-%d').date()
                        today_date = now.date()
                        if parsed_date < today_date:
                            return 'Completed'
                        elif parsed_date > today_date:
                            return 'Upcoming'
                    except ValueError:
                        # Could be weekday name like 'Monday'
                        if target_date.title() != today_weekday:
                            return 'Upcoming'

            # If routine day is not today
            if self.day_of_week.title() != today_weekday:
                return 'Upcoming'

            # Routine day is today: compare clock time
            if current_time < self.start_time:
                return 'Upcoming'
            elif self.start_time <= current_time < self.end_time:
                return 'Ongoing'
            else:
                return 'Completed'
        except Exception:
            return 'Upcoming'

    def to_dict(self, target_date=None):
        return {
            'id': self.id,
            'course_name': self.course_name,
            'course_code': self.course_code,
            'teacher_name': self.teacher_name,
            'day_of_week': self.day_of_week,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'room': self.room,
            'section': self.section or '',
            'semester': self.semester or '',
            'notes': self.notes or '',
            'status': self.get_status(target_date),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
