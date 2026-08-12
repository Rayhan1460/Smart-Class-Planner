import urllib.request
import json

BASE_URL = 'http://127.0.0.1:5000'

def check_url(path):
    url = f"{BASE_URL}{path}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req) as response:
            status = response.status
            content_type = response.headers.get('Content-Type')
            data = response.read().decode('utf-8')
            print(f"[SUCCESS] {path} -> Status: {status}, Content-Type: {content_type}")
            return data
    except Exception as e:
        print(f"[FAIL] {path} -> Error: {e}")
        return None

if __name__ == '__main__':
    print("Verifying Live Running Server Pages & APIs...")
    check_url('/')
    check_url('/routine')
    check_url('/events')
    check_url('/calendar')
    check_url('/settings')
    
    dash_json = check_url('/api/dashboard')
    if dash_json:
        parsed = json.loads(dash_json)
        print("  -> Dashboard today classes:", len(parsed.get('today', {}).get('classes', [])))
        print("  -> Dashboard tomorrow classes:", len(parsed.get('tomorrow', {}).get('classes', [])))
        print("  -> Dashboard upcoming events:", len(parsed.get('upcoming_events', [])))
    
    routine_json = check_url('/api/routines')
    if routine_json:
        parsed = json.loads(routine_json)
        print("  -> Total routines stored in DB:", parsed.get('count'))

    event_json = check_url('/api/events')
    if event_json:
        parsed = json.loads(event_json)
        print("  -> Total events stored in DB:", parsed.get('count'))

    date_json = check_url('/api/routines/date/2026-08-08')
    if date_json:
        parsed = json.loads(date_json)
        print("  -> Date search classes count:", parsed.get('classes_count'), "| day:", parsed.get('day_of_week'), "| is_off_day:", parsed.get('is_off_day'))

    notif_json = check_url('/api/notifications/settings')
    if notif_json:
        parsed = json.loads(notif_json)
        print("  -> Notification settings API status:", parsed.get('success'), "| active_devices:", parsed.get('active_devices_count'))
