from flask import Flask, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Import routes
from routes import biometrics, analysis, tasks, simulator
from ml.realtime_analysis import bp as realtime_bp  # ← ADD THIS LINE

# Register blueprints
app.register_blueprint(biometrics.bp)
app.register_blueprint(analysis.bp)
app.register_blueprint(tasks.bp)
app.register_blueprint(simulator.bp)
app.register_blueprint(realtime_bp)  # ← ADD THIS LINE

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'service': 'Astronaut Health Monitor',
        'version': '1.0.0'
    }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
