import unittest
import json
from app import create_app, db
from models.notification import FCMToken, NotificationLog
from services.notification_scheduler import (
    check_and_send_tomorrow_classes,
    check_and_send_class_reminders,
    check_and_send_event_reminders
)

class NotificationSystemTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_register_token_api(self):
        payload = {
            'token': 'test_fcm_token_12345',
            'device_name': 'Test Chrome Browser'
        }
        res = self.client.post('/api/notifications/register-token', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])

        with self.app.app_context():
            token_obj = FCMToken.query.filter_by(token='test_fcm_token_12345').first()
            self.assertIsNotNone(token_obj)
            self.assertEqual(token_obj.device_name, 'Test Chrome Browser')
            print("Register Token API OK")

    def test_notification_settings_api(self):
        res = self.client.get('/api/notifications/settings')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('firebase_enabled', data)
        self.assertIn('active_devices_count', data)
        print("Notification Settings API OK:", data)

    def test_test_notification_api(self):
        # Register a token first
        payload = {'token': 'test_token_for_sending', 'device_name': 'Test Device'}
        self.client.post('/api/notifications/register-token', data=json.dumps(payload), content_type='application/json')

        # Trigger test notification
        res_test = self.client.post('/api/notifications/test', data=json.dumps({'token': 'test_token_for_sending'}), content_type='application/json')
        self.assertEqual(res_test.status_code, 200)
        data = res_test.get_json()
        self.assertTrue(data['success'])
        self.assertIn('sent_count', data)
        print("Send Test Notification API OK")

    def test_scheduler_jobs(self):
        # Test scheduler job runners to ensure error-free execution
        check_and_send_tomorrow_classes(self.app)
        check_and_send_class_reminders(self.app)
        check_and_send_event_reminders(self.app)
        print("Scheduler Jobs Check OK")

if __name__ == '__main__':
    unittest.main()
