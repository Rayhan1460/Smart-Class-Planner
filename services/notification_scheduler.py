import logging
from datetime import datetime, timedelta
import pytz
from apscheduler.schedulers.background import BackgroundScheduler
from models import db
from models.routine import Routine
from models.event import Event
from models.settings import StudentSettings
from models.notification import FCMToken, NotificationLog
from services.fcm_service import send_push_notification

logger = logging.getLogger(__name__)

DHAKA_TZ = pytz.timezone('Asia/Dhaka')
_scheduler = None

def get_dhaka_now():
    return datetime.now(DHAKA_TZ)

def check_and_send_tomorrow_classes(app):
    with app.app_context():
        try:
            now = get_dhaka_now()
            today_str = now.strftime('%Y-%m-%d')
            tomorrow_dt = now + timedelta(days=1)
            tomorrow_str = tomorrow_dt.strftime('%Y-%m-%d')
            tomorrow_day = tomorrow_dt.strftime('%A')

            # Check if notification already sent for tomorrow
            existing_log = NotificationLog.query.filter_by(
                notification_type='tomorrow_classes',
                scheduled_for=tomorrow_str
            ).first()

            if existing_log:
                return

            # Check if tomorrow is an off day
            settings = StudentSettings.query.first()
            off_days_list = settings.to_dict().get('off_days_list', []) if settings else ['Friday', 'Saturday']

            if tomorrow_day in off_days_list:
                return

            # Query tomorrow's classes
            tomorrow_classes = Routine.query.filter(Routine.day_of_week.ilike(tomorrow_day)).all()
            tomorrow_classes.sort(key=lambda r: r.start_time)

            if not tomorrow_classes:
                return

            # Active tokens
            tokens = FCMToken.query.filter_by(is_active=True).all()
            if not tokens:
                return

            first_cls = tomorrow_classes[0]
            cls_count = len(tomorrow_classes)
            cls_word = "class" if cls_count == 1 else "classes"

            title = "Tomorrow's Classes 📚"
            body = f"You have {cls_count} {cls_word} tomorrow. First class: {first_cls.course_code} at {first_cls.start_time}. Room: {first_cls.room}."

            send_push_notification(tokens, title, body, data={'type': 'tomorrow_classes', 'date': tomorrow_str})

            # Record log
            log_entry = NotificationLog(
                notification_type='tomorrow_classes',
                reference_id=f"tomorrow_{tomorrow_str}",
                scheduled_for=tomorrow_str,
                status='sent'
            )
            db.session.add(log_entry)
            db.session.commit()
            logger.info(f"Tomorrow's classes notification sent for {tomorrow_str}")

        except Exception as e:
            logger.error(f"Error in check_and_send_tomorrow_classes: {e}")

def check_and_send_class_reminders(app):
    with app.app_context():
        try:
            now = get_dhaka_now()
            today_str = now.strftime('%Y-%m-%d')
            today_day = now.strftime('%A')

            # Look ahead ~25 to 35 minutes
            target_start = now + timedelta(minutes=25)
            target_end = now + timedelta(minutes=35)
            
            target_start_str = target_start.strftime('%H:%M')
            target_end_str = target_end.strftime('%H:%M')

            today_classes = Routine.query.filter(Routine.day_of_week.ilike(today_day)).all()

            tokens = FCMToken.query.filter_by(is_active=True).all()
            if not tokens:
                return

            for cls in today_classes:
                if target_start_str <= cls.start_time <= target_end_str:
                    ref_id = f"routine_{cls.id}_{today_str}"
                    existing_log = NotificationLog.query.filter_by(
                        notification_type='class_reminder',
                        reference_id=ref_id
                    ).first()

                    if existing_log:
                        continue

                    title = "Class Reminder 🔔"
                    body = f"{cls.course_name} starts in 30 minutes. Room: {cls.room}. Teacher: {cls.teacher_name}."

                    send_push_notification(tokens, title, body, data={'type': 'class_reminder', 'routine_id': str(cls.id)})

                    log_entry = NotificationLog(
                        notification_type='class_reminder',
                        reference_id=ref_id,
                        scheduled_for=today_str,
                        status='sent'
                    )
                    db.session.add(log_entry)
                    db.session.commit()
                    logger.info(f"Class reminder sent for {cls.course_name} ({cls.start_time})")

        except Exception as e:
            logger.error(f"Error in check_and_send_class_reminders: {e}")

def check_and_send_event_reminders(app):
    with app.app_context():
        try:
            now = get_dhaka_now()
            tomorrow_str = (now + timedelta(days=1)).strftime('%Y-%m-%d')

            events = Event.query.filter_by(event_date=tomorrow_str).all()
            if not events:
                return

            tokens = FCMToken.query.filter_by(is_active=True).all()
            if not tokens:
                return

            for ev in events:
                ref_id = f"event_{ev.id}_{tomorrow_str}"
                existing_log = NotificationLog.query.filter_by(
                    notification_type='event_reminder',
                    reference_id=ref_id
                ).first()

                if existing_log:
                    continue

                title = f"{ev.event_type} Reminder 📝"
                body = f"{ev.title} is tomorrow at {ev.event_time}."

                send_push_notification(tokens, title, body, data={'type': 'event_reminder', 'event_id': str(ev.id)})

                log_entry = NotificationLog(
                    notification_type='event_reminder',
                    reference_id=ref_id,
                    scheduled_for=tomorrow_str,
                    status='sent'
                )
                db.session.add(log_entry)
                db.session.commit()
                logger.info(f"Event reminder sent for {ev.title}")

        except Exception as e:
            logger.error(f"Error in check_and_send_event_reminders: {e}")

def start_notification_scheduler(app):
    global _scheduler
    if _scheduler and _scheduler.running:
        return

    try:
        _scheduler = BackgroundScheduler(timezone=DHAKA_TZ)

        # 1) Tomorrow's classes at 20:00 (8:00 PM Asia/Dhaka)
        _scheduler.add_job(
            func=check_and_send_tomorrow_classes,
            trigger='cron',
            hour=20,
            minute=0,
            args=[app],
            id='job_tomorrow_classes',
            replace_existing=True
        )

        # 2) 30-minute class reminder every 5 minutes
        _scheduler.add_job(
            func=check_and_send_class_reminders,
            trigger='interval',
            minutes=5,
            args=[app],
            id='job_class_reminders',
            replace_existing=True
        )

        # 3) Academic event reminder check every 30 minutes
        _scheduler.add_job(
            func=check_and_send_event_reminders,
            trigger='interval',
            minutes=30,
            args=[app],
            id='job_event_reminders',
            replace_existing=True
        )

        _scheduler.start()
        logger.info("Notification scheduler started successfully (Asia/Dhaka timezone)")

    except Exception as e:
        logger.error(f"Failed to start notification scheduler: {e}")
