from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from schedule_generator import ScheduleGenerator
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Global variables
generator = None
current_schedule = None

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/setup')
def setup():
    """Setup page for data configuration"""
    return render_template('setup.html')

@app.route('/schedule')
def schedule_view():
    """Schedule viewing page"""
    return render_template('schedule.html')

@app.route('/api/setup_data', methods=['POST'])
def setup_data():
    """Setup default data"""
    global generator
    try:
        generator = ScheduleGenerator()
        generator.setup_default_data()
        
        return jsonify({
            'status': 'success',
            'message': 'Default data loaded successfully',
            'data': {
                'courses': len(generator.courses),
                'laboratories': len(generator.laboratories),
                'lecturers': len(generator.lecturers),
                'time_slots': len(generator.time_slots)
            }
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/generate_schedule', methods=['POST'])
def generate_schedule():
    """Generate new schedule"""
    global current_schedule, generator
    
    if not generator:
        return jsonify({
            'status': 'error',
            'message': 'Please setup data first'
        }), 400
    
    try:
        max_solutions = request.json.get('max_solutions', 5)
        
        best_schedule, all_schedules = generator.generate_schedule(max_solutions=max_solutions)
        
        if best_schedule is None:
            return jsonify({
                'status': 'error',
                'message': 'No valid schedule found. Please check constraints.'
            }), 400
        
        current_schedule = best_schedule
        
        # Prepare schedule data for frontend
        schedule_data = {
            'scheduled_classes': [],
            'quality_score': best_schedule.quality_score,
            'individual_scores': best_schedule.individual_scores,
            'total_schedules_found': len(all_schedules)
        }
        
        for cls in best_schedule.scheduled_classes:
            schedule_data['scheduled_classes'].append({
                'course_id': cls.course.course_id,
                'course_name': cls.course.name,
                'lecturer': cls.course.assigned_lecturer.name,
                'laboratory': cls.laboratory.name,
                'lab_id': cls.laboratory.lab_id,
                'day': cls.time_slot.day,
                'start_time': cls.time_slot.start_time.strftime('%H:%M'),
                'end_time': cls.time_slot.end_time.strftime('%H:%M'),
                'course_type': cls.course.course_type.value,
                'credit_hours': cls.course.credit_hours
            })
        
        return jsonify({
            'status': 'success',
            'message': 'Schedule generated successfully',
            'schedule': schedule_data
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/validate_schedule', methods=['POST'])
def validate_schedule():
    """Validate current schedule"""
    global current_schedule, generator
    
    if not current_schedule or not generator:
        return jsonify({
            'status': 'error',
            'message': 'No schedule to validate'
        }), 400
    
    try:
        is_valid, violations = generator.validate_schedule(current_schedule)
        
        return jsonify({
            'status': 'success',
            'is_valid': is_valid,
            'violations': violations
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/analyze_quality', methods=['POST'])
def analyze_quality():
    """Analyze schedule quality"""
    global current_schedule, generator
    
    if not current_schedule or not generator:
        return jsonify({
            'status': 'error',
            'message': 'No schedule to analyze'
        }), 400
    
    try:
        quality_analysis = generator.analyze_schedule_quality(current_schedule)
        
        return jsonify({
            'status': 'success',
            'analysis': quality_analysis
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/export_schedule', methods=['POST'])
def export_schedule():
    """Export schedule to JSON"""
    global current_schedule, generator
    
    if not current_schedule or not generator:
        return jsonify({
            'status': 'error',
            'message': 'No schedule to export'
        }), 400
    
    try:
        filename = f"schedule_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        generator.export_schedule_to_json(current_schedule, filename)
        
        return jsonify({
            'status': 'success',
            'message': f'Schedule exported to {filename}',
            'filename': filename
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/get_data_overview')
def get_data_overview():
    """Get overview of loaded data"""
    global generator
    
    if not generator:
        return jsonify({
            'status': 'error',
            'message': 'No data loaded'
        }), 400
    
    try:
        overview = {
            'courses': [
                {
                    'id': c.course_id,
                    'name': c.name,
                    'type': c.course_type.value,
                    'credit_hours': c.credit_hours,
                    'lecturer': c.assigned_lecturer.name
                }
                for c in generator.courses
            ],
            'laboratories': [
                {
                    'id': l.lab_id,
                    'name': l.name,
                    'capacity': l.capacity,
                    'type': l.lab_type
                }
                for l in generator.laboratories
            ],
            'lecturers': [
                {
                    'id': lec.lecturer_id,
                    'name': lec.name,
                    'department': lec.department
                }
                for lec in generator.lecturers
            ],
            'time_slots': [
                {
                    'id': t.slot_id,
                    'day': t.day,
                    'start': t.start_time.strftime('%H:%M'),
                    'end': t.end_time.strftime('%H:%M')
                }
                for t in generator.time_slots
            ]
        }
        
        return jsonify({
            'status': 'success',
            'overview': overview
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download exported schedule file"""
    try:
        return send_file(filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    # Create static directory if it doesn't exist
    if not os.path.exists('static'):
        os.makedirs('static')
    
    app.run(debug=True, host='0.0.0.0', port=5000)
