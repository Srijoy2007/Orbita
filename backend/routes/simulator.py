from flask import Blueprint, jsonify, request
from services import simulator_service

bp = Blueprint('simulator', __name__, url_prefix='/api/simulator')

@bp.route('/start', methods=['POST'])
def start_simulation():
    """Start the data simulation"""
    success = simulator_service.start()
    
    if success:
        return jsonify({
            'status': 'started',
            'message': 'Simulation started successfully'
        }), 200
    else:
        return jsonify({
            'status': 'already_running',
            'message': 'Simulation is already running'
        }), 200

@bp.route('/stop', methods=['POST'])
def stop_simulation():
    """Stop the data simulation"""
    success = simulator_service.stop()
    
    return jsonify({
        'status': 'stopped',
        'message': 'Simulation stopped'
    }), 200

@bp.route('/scenario', methods=['POST'])
def set_scenario():
    """Change simulation scenario"""
    data = request.json
    scenario = data.get('scenario', 'normal')
    
    success = simulator_service.set_scenario(scenario)
    
    if success:
        return jsonify({
            'status': 'success',
            'scenario': scenario,
            'message': f'Scenario changed to {scenario}'
        }), 200
    else:
        return jsonify({
            'status': 'error',
            'message': 'Invalid scenario. Use: normal, moderate_fatigue, high_fatigue, or critical'
        }), 400

@bp.route('/status', methods=['GET'])
def get_status():
    """Get simulator status"""
    status = simulator_service.get_status()
    return jsonify(status), 200
