# ClassMate - Student Class Routine & Academic Reminder System

ClassMate is a modern, full-stack student productivity application designed to organize weekly class routines and track upcoming academic events (quizzes, assignments, presentations, exams, projects) in one centralized place.

---

## 1. Features

- **Dynamic Dashboard**:
  - Automatically calculates Today's and Tomorrow's schedules based on current system date.
  - Displays dynamic summary statistics (Today's classes, Tomorrow's classes, Upcoming events, Next class).
  - Smart reminder banner highlighting upcoming classes and events.
  - Quick date search widget to jump directly to any schedule date.

- **Weekly Routine Management**:
  - Day-by-day weekly view sorted chronologically by class start time.
  - Interactive **List View** and **Weekly Grid View** toggle.
  - Filter classes by day, teacher, room, course, or search keywords.
  - Full CRUD modal interface: Add, Edit, and Delete class entries with start/end time validation.

- **Academic Event Tracker**:
  - Event categorization: **Quiz**, **Assignment**, **Presentation**, **Exam**, **Project**, **Other**.
  - Flexible timeframe filters: **Today**, **Tomorrow**, **This Week**, **This Month**, **Custom Date**.
  - Sorted chronologically by event date and time.
  - Full CRUD operations with color-coded event badges.

- **Smart Date Search & Calendar**:
  - Interactive date picker that automatically calculates the day of the week (e.g. `2026-08-09` -> `Sunday`).
  - Fetches matching weekly routines and exact-date academic events simultaneously.
  - Quick action buttons for **Today** and **Tomorrow**.

- **Student Profile & Settings**:
  - Customize Student Name, University Name, Department, Batch, Section, and Semester.
  - Updates navigation header and welcome banners across the app.

- **Responsive Modern UI**:
  - Clean card layouts, modern typography (`Plus Jakarta Sans`), glassmorphism accents, hover states, and smooth slide-in toast notifications.
  - Mobile drawer navigation for phones and tablets.

---

## 2. Technology Stack

- **Frontend**: HTML5, Vanilla CSS3, Vanilla JavaScript (Fetch REST APIs)
- **Backend**: Python 3, Flask, Flask-SQLAlchemy
- **Database**: SQLite (`database.db`) with SQLAlchemy ORM
- **API**: RESTful JSON endpoints

---

## 3. Project Structure

```
student-routine-system/
│
├── app.py                   # Main Flask Application & DB Seed initialization
├── config.py                # App & Database Configuration
├── requirements.txt         # Dependency Manifest
├── test_backend.py          # Backend Unit Test Suite
├── README.md                # Comprehensive Project Documentation
├── database.db              # SQLite Database (Auto-generated)
│
├── models/                  # SQLAlchemy ORM Data Models
│   ├── __init__.py
│   ├── routine.py           # Class Routine Model
│   ├── event.py             # Academic Event Model
│   └── settings.py          # Student Settings Model
│
├── routes/                  # REST API & Template Routes
│   ├── __init__.py
│   ├── routine_routes.py    # Routine CRUD & Date Endpoints
│   ├── event_routes.py      # Event CRUD & Timeframe Endpoints
│   ├── dashboard_routes.py  # Dashboard Summary Endpoint
│   ├── setting_routes.py    # Student Profile Endpoints
│   └── view_routes.py       # HTML Page Rendering Routes
│
├── templates/               # Jinja2 HTML Templates
│   ├── base.html            # Shared Layout & Sidebar Navigation
│   ├── index.html           # Dashboard View
│   ├── routine.html         # Weekly Routine Page & Modals
│   ├── events.html          # Academic Events Page & Modals
│   ├── calendar.html        # Date Search Page
│   └── settings.html        # Settings Page
│
└── static/                  # Static Web Assets
    ├── css/
    │   └── style.css        # Modern CSS Design System
    └── js/
        ├── app.js           # Core Shared Utilities & Toast Alerts
        ├── dashboard.js     # Dashboard Metrics & Reminders
        ├── routine.js       # Routine Filters, Grid View & CRUD
        ├── events.js        # Event Filters & CRUD
        ├── calendar.js      # Date Picker & Schedule Loader
        └── settings.js      # Profile Form Handling
```

---

## 4. Installation & Setup Instructions

### Prerequisites
- Python 3.8 or higher installed on your system.

### Step 1: Clone or Navigate to Project Directory
```bash
cd "c:\Users\hp\OneDrive\Documents\Desktop\Smart Class Planner & Academic Reminder"
```

### Step 2: Create a Python Virtual Environment

**On Windows (PowerShell / CMD):**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**On Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application
```bash
python app.py
```

The application will start locally at:
`http://127.0.0.1:5000/`

---

## 5. Database Initialization & Seed Data

When `app.py` runs for the first time:
1. SQLite database `database.db` and all tables (`routines`, `events`, `student_settings`) are created automatically.
2. Initial realistic sample data (courses like *DBMS*, *Computer Networks*, *AI*, *Software Engineering*, and sample quizzes/assignments) is seeded automatically if the database is fresh.

---

## 6. REST API Endpoints

### Dashboard
- `GET /api/dashboard`: Returns summary stats, today's schedule, tomorrow's schedule, upcoming events, reminders, and profile info.

### Routine APIs
- `GET /api/routines`: Get all routines (Supports query params: `q`, `day`, `teacher`, `room`, `course`).
- `POST /api/routines`: Add new class routine (Validates `start_time` < `end_time`).
- `PUT /api/routines/<id>`: Update existing class routine.
- `DELETE /api/routines/<id>`: Delete class routine.
- `GET /api/routines/day/<day_name>`: Get routines for specific weekday (e.g. `Sunday`).
- `GET /api/routines/date/<date_str>`: Calculate weekday for `YYYY-MM-DD` and return routines + events.

### Event APIs
- `GET /api/events`: Get events (Supports query params: `timeframe`, `event_type`, `course`, `q`, `date`).
- `GET /api/events/upcoming`: Get future academic events sorted chronologically.
- `POST /api/events`: Add new academic event.
- `PUT /api/events/<id>`: Update academic event.
- `DELETE /api/events/<id>`: Delete academic event.

### Settings APIs
- `GET /api/settings`: Get student profile settings.
- `PUT /api/settings`: Update student profile settings.

---

## 7. How to Use the System

### Adding a Class Routine
1. Navigate to **Weekly Routine** from the sidebar.
2. Click **+ Add Class**.
3. Fill in Course Name, Course Code, Teacher Name, Day of Week, Start Time, End Time, and Room.
4. Click **Save Class**.

### Adding an Academic Event
1. Navigate to **Academic Events** from the sidebar.
2. Click **+ Add Event**.
3. Select Title, Event Type (Quiz, Assignment, Presentation, Exam, Project, Other), Date, Time, and Description.
4. Click **Save Event**.

### Searching Schedule by Date
1. Navigate to **Date Search**.
2. Select any date from the date picker.
3. The system automatically calculates the day of the week and displays all scheduled classes and events for that day.

---

## 8. Future Improvements (Version 2+)

- Web push notifications & browser alerts before classes.
- AI-assisted study planner & exam preparation schedules.
- Attendance tracker and course progress analytics.
- Export schedule to Google Calendar / iCal (`.ics`).
- Multi-user authentication & user accounts.
