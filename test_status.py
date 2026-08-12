import unittest
from datetime import datetime
from app import create_app
from models.routine import Routine

class ClassStatusTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()

    def test_status_scenarios(self):
        r = Routine(
            course_name='Test DBMS',
            course_code='CSE311',
            teacher_name='Dr. Rahman',
            day_of_week=datetime.now().strftime('%A'), # Today's day of week
            start_time='09:00',
            end_time='10:30',
            room='AB4-302'
        )

        now = datetime.now()
        current_time = now.strftime('%H:%M')

        # Scenario 1: Upcoming if current_time < start_time
        if current_time < '09:00':
            self.assertEqual(r.get_status(), 'Upcoming')
        # Scenario 2: Ongoing if start_time <= current_time < end_time
        elif '09:00' <= current_time < '10:30':
            self.assertEqual(r.get_status(), 'Ongoing')
        # Scenario 3: Completed if current_time >= end_time
        else:
            self.assertEqual(r.get_status(), 'Completed')

        # Scenario 4: Different day (Future date string e.g. 2029-01-01)
        self.assertEqual(r.get_status(target_date='2029-01-01'), 'Upcoming')
        self.assertEqual(r.get_status(target_date='2020-01-01'), 'Completed')

        print("Class Status Scenarios OK")

    def test_api_status_integration(self):
        res = self.client.get('/api/routines')
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertTrue(data['success'])
        if data['routines']:
            first_routine = data['routines'][0]
            self.assertIn('status', first_routine)
            self.assertIn(first_routine['status'], ['Upcoming', 'Ongoing', 'Completed'])
            print(f"API Routine Status Integration OK (Sample status: {first_routine['status']})")

        res_dash = self.client.get('/api/dashboard')
        self.assertEqual(res_dash.status_code, 200)
        dash_data = res_dash.get_json()
        self.assertTrue(dash_data['success'])
        if dash_data['today']['classes']:
            today_first = dash_data['today']['classes'][0]
            self.assertIn('status', today_first)
            print(f"Dashboard Today Status Integration OK (Sample status: {today_first['status']})")

if __name__ == '__main__':
    unittest.main()
