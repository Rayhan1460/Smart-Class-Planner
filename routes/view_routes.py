from flask import Blueprint, render_template

view_bp = Blueprint('view_bp', __name__)

@view_bp.route('/')
def index():
    return render_template('index.html', page_title='Dashboard')

@view_bp.route('/routine')
def routine():
    return render_template('routine.html', page_title='Weekly Routine')

@view_bp.route('/events')
def events():
    return render_template('events.html', page_title='Academic Events')

@view_bp.route('/calendar')
def calendar():
    return render_template('calendar.html', page_title='Date Search & Calendar')

@view_bp.route('/settings')
def settings():
    return render_template('settings.html', page_title='Settings')
