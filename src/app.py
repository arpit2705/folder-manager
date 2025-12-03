from flask import Flask, render_template, jsonify, request, redirect, url_for
import threading
import logging
from src.organizer import Organizer
from src.utils import load_config

app = Flask(__name__)
organizer = Organizer()

from datetime import datetime

@app.route('/')
def index():
    recent_actions = organizer.get_recent_actions()
    # Format timestamps
    for action in recent_actions:
        dt = datetime.fromtimestamp(action['timestamp'])
        action['formatted_time'] = dt.strftime('%Y-%m-%d %H:%M:%S')
    # Calculate stats
    total_organized = len(recent_actions) # In a real app, this might be a count from DB
    pending_count = len(organizer.get_pending_actions())

    return render_template('index.html', actions=recent_actions, total_organized=total_organized, pending_count=pending_count)

@app.route('/pending')
def pending():
    pending_actions = organizer.get_pending_actions()
    for action in pending_actions:
        dt = datetime.fromtimestamp(action['timestamp'])
        action['formatted_time'] = dt.strftime('%Y-%m-%d %H:%M:%S')
        action['filename'] = action['filepath'].split('\\')[-1]
    return render_template('pending.html', pending=pending_actions)

@app.route('/approve/<action_id>', methods=['POST'])
def approve(action_id):
    if organizer.approve_pending(action_id):
        return redirect(url_for('pending'))
    return "Failed to approve", 400

@app.route('/reject/<action_id>', methods=['POST'])
def reject(action_id):
    if organizer.reject_pending(action_id):
        return redirect(url_for('pending'))
    return "Failed to reject", 400

@app.route('/undo', methods=['POST'])
def undo():
    if organizer.undo_last_action():
        return redirect(url_for('index'))
    else:
        return "Failed to undo or nothing to undo", 400

@app.route('/logs')
def logs():
    log_file = load_config().get('logging', {}).get('file', 'activity.log')
    try:
        with open(log_file, 'r') as f:
            content = f.read()
        return f"<pre>{content}</pre>"
    except:
        return "Log file not found."

def run_app():
    app.run(debug=False, port=5000, use_reloader=False)
