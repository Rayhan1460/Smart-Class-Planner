import unittest
import json
import os
from app import create_app
from models import db
from models.routine import Routine
from models.event import Event
from models.settings import StudentSettings

class ClassMateTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_dashboard_api(self):
        res = self.client.get('/api/dashboard')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        self.assertIn('today', data)
        self.assertIn('tomorrow', data)
        self.assertIn('summary', data)
        self.assertIn('settings', data)
        print("Dashboard API OK:", data['summary'])

    def test_routine_crud(self):
        # Create valid routine
        payload = {
            'course_name': 'Test Software Testing',
            'course_code': 'CIS 999',
            'teacher_name': 'Dr. Test',
            'day_of_week': 'Monday',
            'start_time': '10:00',
            'end_time': '11:30',
            'room': 'LAB-101',
            'section': '20A',
            'semester': '3rd Year',
            'notes': 'Unit test creation'
        }
        res = self.client.post('/api/routines', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res.status_code, 201)
        res_data = res.get_json()
        self.assertTrue(res_data['success'])
        routine_id = res_data['routine']['id']

        # Invalid start >= end time test
        invalid_payload = payload.copy()
        invalid_payload['start_time'] = '12:00'
        invalid_payload['end_time'] = '11:00'
        res_inv = self.client.post('/api/routines', data=json.dumps(invalid_payload), content_type='application/json')
        self.assertEqual(res_inv.status_code, 400)

        # Update routine
        payload['room'] = 'LAB-202'
        res_upd = self.client.put(f'/api/routines/{routine_id}', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res_upd.status_code, 200)
        self.assertEqual(res_upd.get_json()['routine']['room'], 'LAB-202')

        # Delete routine
        res_del = self.client.delete(f'/api/routines/{routine_id}')
        self.assertEqual(res_del.status_code, 200)

        # Test date lookup endpoint
        res_date = self.client.get('/api/routines/date/2026-08-08')
        self.assertEqual(res_date.status_code, 200)
        self.assertTrue(res_date.get_json()['success'])
        print("Routine CRUD & Date API OK")

    def test_event_crud(self):
        # Create event
        payload = {
            'title': 'Test Lab Quiz',
            'event_type': 'Quiz',
            'course_name': 'Test Software Testing',
            'event_date': '2026-09-01',
            'event_time': '14:00',
            'description': 'Chapter 1-3'
        }
        res = self.client.post('/api/events', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res.status_code, 201)
        event_id = res.get_json()['event']['id']

        # Get upcoming events
        res_up = self.client.get('/api/events/upcoming')
        self.assertEqual(res_up.status_code, 200)

        # Delete event
        res_del = self.client.delete(f'/api/events/{event_id}')
        self.assertEqual(res_del.status_code, 200)
        print("Event CRUD API OK")

    def test_settings_api(self):
        res = self.client.get('/api/settings')
        self.assertEqual(res.status_code, 200)
        
        payload = {'student_name': 'Jane Doe', 'university_name': 'Tech Uni'}
        res_upd = self.client.put('/api/settings', data=json.dumps(payload), content_type='application/json')
        self.assertEqual(res_upd.status_code, 200)
        self.assertEqual(res_upd.get_json()['settings']['student_name'], 'Jane Doe')
        print("Settings API OK")

if __name__ == '__main__':
    unittest.main()
