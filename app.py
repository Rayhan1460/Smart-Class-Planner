from flask import Flask
from datetime import datetime, timedelta
from config import Config
from models import db
from models.routine import Routine
from models.event import Event
from models.settings import StudentSettings
from models.notification import FCMToken, NotificationLog

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)

    # Register Blueprints
    from routes.view_routes import view_bp
    from routes.routine_routes import routine_bp
    from routes.event_routes import event_bp
    from routes.dashboard_routes import dashboard_bp
    from routes.setting_routes import setting_bp
    from routes.notification_routes import notification_bp

    app.register_blueprint(view_bp)
    app.register_blueprint(routine_bp)
    app.register_blueprint(event_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(setting_bp)
    app.register_blueprint(notification_bp)

    with app.app_context():
        db.create_all()
        seed_sample_data()
        try:
            from services.notification_scheduler import start_notification_scheduler
            start_notification_scheduler(app)
        except Exception as err:
            app.logger.warning(f"Notification scheduler initialization warning: {err}")

    return app

def seed_sample_data():
    if StudentSettings.query.count() == 0:
        default_settings = StudentSettings(
            student_name='Alex Morgan',
            university_name='State Tech University',
            department='Computer Science & Engineering',
            batch='Batch 2024',
            section='20A',
            semester='3rd Year',
            off_days='Friday,Saturday'
        )
        db.session.add(default_settings)

    if Routine.query.count() == 0:
        sample_routines = [
            Routine(
                course_name='Database Management System',
                course_code='CIS 211',
                teacher_name='Mr. Rahman',
                day_of_week='Sunday',
                start_time='09:00',
                end_time='10:30',
                room='AB4-302',
                section='20A',
                semester='3rd Year',
                notes='Bring lab manual'
            ),
            Routine(
                course_name='Computer Networks',
                course_code='CIS 212',
                teacher_name='Mr. Karim',
                day_of_week='Sunday',
                start_time='11:00',
                end_time='12:30',
                room='AB5-401',
                section='20A',
                semester='3rd Year',
                notes='Packet Tracer setup'
            ),
            Routine(
                course_name='Artificial Intelligence',
                course_code='CIS 311',
                teacher_name='Dr. Sarah Khan',
                day_of_week='Monday',
                start_time='09:30',
                end_time='11:00',
                room='AB2-105',
                section='20A',
                semester='3rd Year',
                notes='Topic: Search Algorithms'
            ),
            Routine(
                course_name='Software Engineering',
                course_code='CIS 315',
                teacher_name='Prof. Ahmed',
                day_of_week='Monday',
                start_time='14:00',
                end_time='15:30',
                room='AB4-201',
                section='20A',
                semester='3rd Year',
                notes='Agile principles'
            ),
            Routine(
                course_name='Operating Systems',
                course_code='CIS 220',
                teacher_name='Dr. Sarah Khan',
                day_of_week='Tuesday',
                start_time='10:00',
                end_time='11:30',
                room='AB2-105',
                section='20A',
                semester='3rd Year',
                notes='Process Scheduling'
            ),
            Routine(
                course_name='Database Management System',
                course_code='CIS 211',
                teacher_name='Mr. Rahman',
                day_of_week='Wednesday',
                start_time='09:00',
                end_time='10:30',
                room='AB4-302',
                section='20A',
                semester='3rd Year',
                notes='SQL Joins Lab'
            ),
            Routine(
                course_name='Computer Networks',
                course_code='CIS 212',
                teacher_name='Mr. Karim',
                day_of_week='Wednesday',
                start_time='11:00',
                end_time='12:30',
                room='AB5-401',
                section='20A',
                semester='3rd Year',
                notes='Subnetting practice'
            ),
            Routine(
                course_name='Web Engineering',
                course_code='CIS 325',
                teacher_name='Prof. Tanvir',
                day_of_week='Thursday',
                start_time='14:00',
                end_time='15:30',
                room='AB1-304',
                section='20A',
                semester='3rd Year',
                notes='REST APIs & Flask'
            ),
            Routine(
                course_name='Machine Learning',
                course_code='CIS 401',
                teacher_name='Dr. Hasan',
                day_of_week='Saturday',
                start_time='10:00',
                end_time='11:30',
                room='AB3-202',
                section='20A',
                semester='3rd Year',
                notes='Intro to Linear Regression'
            )
        ]
        for r in sample_routines:
            db.session.add(r)

    if Event.query.count() == 0:
        now = datetime.now()
        tmrw = now + timedelta(days=1)
        next_week = now + timedelta(days=4)
        two_weeks = now + timedelta(days=7)
        midterm_date = now + timedelta(days=12)

        sample_events = [
            Event(
                title='DBMS Quiz 1',
                event_type='Quiz',
                course_name='Database Management System',
                event_date=tmrw.strftime('%Y-%m-%d'),
                event_time='10:00',
                description='SQL Syntax, ER Diagrams, and Normalization (1NF - 3NF).'
            ),
            Event(
                title='Computer Networks Assignment 1',
                event_type='Assignment',
                course_name='Computer Networks',
                event_date=next_week.strftime('%Y-%m-%d'),
                event_time='23:59',
                description='Packet Tracer subnetting lab report submission.'
            ),
            Event(
                title='AI Group Presentation',
                event_type='Presentation',
                course_name='Artificial Intelligence',
                event_date=two_weeks.strftime('%Y-%m-%d'),
                event_time='10:00',
                description='Slide deck on A* Search and Heuristic Functions.'
            ),
            Event(
                title='Software Engineering Midterm Exam',
                event_type='Exam',
                course_name='Software Engineering',
                event_date=midterm_date.strftime('%Y-%m-%d'),
                event_time='09:00',
                description='Comprehensive test covering Modules 1 to 4.'
            )
        ]
        for e in sample_events:
            db.session.add(e)

    db.session.commit()

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
