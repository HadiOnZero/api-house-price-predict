from flask import Flask, render_template, request, jsonify, redirect, url_for
import requests
import json
from datetime import datetime, date
import os

app = Flask(__name__)

# API Configuration
API_BASE_URL = "http://localhost:3000/api"

@app.route('/')
def dashboard():
    """Main dashboard"""
    return render_template('dashboard.html')

@app.route('/employees')
def employees():
    """Employee management page"""
    return render_template('employees.html')

@app.route('/attendance')
def attendance():
    """Attendance page"""
    return render_template('attendance.html')

@app.route('/face-recognition')
def face_recognition():
    """Face recognition attendance page"""
    return render_template('face_recognition.html')

@app.route('/reports')
def reports():
    """Attendance reports page"""
    return render_template('reports.html')

# API Proxy Routes
@app.route('/api/employees/list')
def get_employees_list():
    """Get employees list from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/employees")
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/attendance/today')
def get_today_attendance_api():
    """Get today's attendance from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/attendance/today")
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/attendance/mark', methods=['POST'])
def mark_attendance_api():
    """Mark attendance via API"""
    try:
        data = request.get_json()
        response = requests.post(f"{API_BASE_URL}/attendance", json=data)
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)