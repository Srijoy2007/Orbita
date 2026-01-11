from flask import Blueprint, jsonify, request
from datetime import datetime
from models import BiometricData, VoiceStressMetrics, BehavioralPattern

bp = Blueprint('biometrics', __name__, url_prefix='/api/biometrics')

# In-memory storage for MVP
biometric_data = []
voice_data = []
behavioral_data = []

@bp.route('/current', methods=['GET'])
def get_current_biometrics():
    """Get the latest biometric readings"""
    if not biometric_data:
        return jsonify({'message': 'No data available'}), 404
    
    return jsonify({
        'biometrics': biometric_data[-1].to_dict(),
        'voice_stress': voice_data[-1].to_dict() if voice_data else None,
        'behavioral': behavioral_data[-1].to_dict() if behavioral_data else None
    }), 200

@bp.route('/history', methods=['GET'])
def get_history():
    """Get historical biometric data"""
    hours = request.args.get('hours', default=24, type=int)
    
    return jsonify({
        'biometrics': [b.to_dict() for b in biometric_data[-hours*60:]],
        'voice_stress': [v.to_dict() for v in voice_data[-hours*60:]],
        'behavioral': [b.to_dict() for b in behavioral_data[-hours*60:]]
    }), 200

@bp.route('/add', methods=['POST'])
def add_biometric_data():
    """Add new biometric reading (for simulation)"""
    data = request.json
    
    bio = BiometricData(
        timestamp=datetime.now(),
        heart_rate=data['heart_rate'],
        spo2=data['spo2'],
        blood_pressure_sys=data['blood_pressure_sys'],
        blood_pressure_dia=data['blood_pressure_dia'],
        body_temp=data['body_temp'],
        cortisol_level=data['cortisol_level'],
        sleep_quality=data['sleep_quality']
    )
    
    biometric_data.append(bio)
    
    return jsonify({'status': 'success', 'data': bio.to_dict()}), 201
