from models import db

class StudentSettings(db.Model):
    __tablename__ = 'student_settings'

    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False, default='Alex Morgan')
    university_name = db.Column(db.String(150), nullable=False, default='State Tech University')
    department = db.Column(db.String(100), nullable=False, default='Computer Science & Engineering')
    batch = db.Column(db.String(50), nullable=False, default='Batch 2024')
    section = db.Column(db.String(20), nullable=False, default='20A')
    semester = db.Column(db.String(50), nullable=False, default='3rd Year')
    off_days = db.Column(db.String(100), nullable=True, default='Friday,Saturday')

    def to_dict(self):
        off_days_list = [d.strip() for d in self.off_days.split(',') if d.strip()] if self.off_days else []
        return {
            'id': self.id,
            'student_name': self.student_name,
            'university_name': self.university_name,
            'department': self.department,
            'batch': self.batch,
            'section': self.section,
            'semester': self.semester,
            'off_days': self.off_days or '',
            'off_days_list': off_days_list
        }
