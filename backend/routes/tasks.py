from flask import Blueprint, jsonify, request
from models import MissionTask

bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')

# In-memory task storage
tasks = []

@bp.route('/breakdown', methods=['POST'])
def breakdown_task():
    """Use AI to break down complex task"""
    data = request.json
    task_description = data.get('description', '')
    
    # Placeholder - will integrate Claude API
    return jsonify({
        'task_id': 'task_1',
        'subtasks': [],
        'recommendations': []
    }), 200

@bp.route('/list', methods=['GET'])
def list_tasks():
    """Get all mission tasks"""
    return jsonify({
        'tasks': [t.to_dict() for t in tasks]
    }), 200
