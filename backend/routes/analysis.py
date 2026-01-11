from flask import Blueprint, jsonify, request
from ml import risk_predictor, fatigue_mapper
from routes.biometrics import biometric_data, voice_data, behavioral_data

bp = Blueprint('analysis', __name__, url_prefix='/api/analysis')

@bp.route('/risk', methods=['GET'])
def calculate_risk():
    """Calculate error probability based on current state"""
    if not biometric_data or not voice_data or not behavioral_data:
        return jsonify({
            'error': 'Insufficient data for risk analysis',
            'error_probability': 0,
            'risk_level': 'unknown'
        }), 400
    
    # Get latest readings
    latest_bio = biometric_data[-1]
    latest_voice = voice_data[-1]
    latest_behavior = behavioral_data[-1]
    
    # Calculate risk
    risk_result = risk_predictor.predict_risk(
        heart_rate=latest_bio.heart_rate,
        spo2=latest_bio.spo2,
        cortisol=latest_bio.cortisol_level,
        sleep_quality=latest_bio.sleep_quality,
        stress_score=latest_voice.stress_score,
        reaction_time=latest_behavior.reaction_time
    )
    
    # Get contributing factors
    factors = risk_predictor.get_risk_factors(
        heart_rate=latest_bio.heart_rate,
        spo2=latest_bio.spo2,
        cortisol=latest_bio.cortisol_level,
        sleep_quality=latest_bio.sleep_quality,
        stress_score=latest_voice.stress_score,
        reaction_time=latest_behavior.reaction_time
    )
    
    return jsonify({
        **risk_result,
        'factors': factors,
        'timestamp': latest_bio.timestamp.isoformat()
    }), 200

@bp.route('/fatigue', methods=['GET'])
def get_fatigue_map():
    """Generate fatigue body map"""
    if not biometric_data or not voice_data or not behavioral_data:
        return jsonify({
            'error': 'Insufficient data for fatigue analysis',
            'overall_score': 0
        }), 400
    
    # Get latest readings
    latest_bio = biometric_data[-1]
    latest_voice = voice_data[-1]
    latest_behavior = behavioral_data[-1]
    
    # Calculate overall fatigue
    overall_score = fatigue_mapper.calculate_overall_fatigue(
        heart_rate=latest_bio.heart_rate,
        cortisol=latest_bio.cortisol_level,
        sleep_quality=latest_bio.sleep_quality,
        stress_score=latest_voice.stress_score
    )
    
    # Generate body map
    body_map = fatigue_mapper.generate_body_map(
        overall_fatigue=overall_score,
        reaction_time=latest_behavior.reaction_time,
        attention_score=latest_behavior.attention_score
    )
    
    # Get recommendations
    recommendations = fatigue_mapper.get_fatigue_recommendations(overall_score)
    
    return jsonify({
        'overall_score': round(overall_score, 1),
        'body_regions': body_map,
        'recommendations': recommendations,
        'timestamp': latest_bio.timestamp.isoformat()
    }), 200

@bp.route('/train-model', methods=['POST'])
def train_model():
    """Train/retrain the ML model"""
    accuracy = risk_predictor.train()
    
    return jsonify({
        'status': 'success',
        'model_accuracy': round(accuracy * 100, 2),
        'message': 'Risk prediction model trained successfully'
    }), 200
