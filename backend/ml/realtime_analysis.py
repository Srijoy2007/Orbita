
from flask import Blueprint, jsonify, request
import cv2
import numpy as np
import base64
from datetime import datetime

from ml.facial_stress_detector import facial_detector
from ml.voice_stress_analyzer import voice_analyzer
from models import VoiceStressMetrics, BehavioralPattern

bp = Blueprint("realtime", __name__, url_prefix="/api/realtime")

# ---------------- CONFIG ---------------- #
MAX_FRAME_SIZE = 5_000_000      # 5 MB
MAX_AUDIO_SIZE = 2_000_000      # 2 MB
# ---------------------------------------- #


# --------- UTIL FUNCTIONS --------- #
def safe_base64_decode(data: str) -> bytes:
    """Safely decode base64 (with or without data URI)"""
    if "," in data:
        data = data.split(",")[1]
    return base64.b64decode(data)
# ---------------------------------- #


@bp.route("/analyze-frame", methods=["POST"])
def analyze_frame():
    """Analyze a single video frame for facial stress (demo-grade)"""
    try:
        data = request.json
        if not data or "frame" not in data:
            return jsonify({"error": "No frame provided"}), 400

        if len(data["frame"]) > MAX_FRAME_SIZE:
            return jsonify({"error": "Frame too large"}), 413

        image_bytes = safe_base64_decode(data["frame"])
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "Invalid image"}), 400

        indicators = facial_detector.analyze_frame(frame)
        stress_score = facial_detector.calculate_overall_stress(indicators)

        return jsonify({
            "status": "success",
            "stress_score": round(stress_score, 2),
            "emotions": indicators.get("emotions", {}),
            "facial_tension": indicators.get("facial_tension", 0),
            "timestamp": datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/analyze-audio", methods=["POST"])
def analyze_audio():
    """Analyze short audio chunk for voice stress (browser-compatible)"""
    try:
        data = request.json
        if not data or "audio" not in data:
            return jsonify({"error": "No audio provided"}), 400

        if len(data["audio"]) > MAX_AUDIO_SIZE:
            return jsonify({"error": "Audio too large"}), 413

        audio_bytes = base64.b64decode(data["audio"])

        # Browser-safe decoding (PCM16 → float32)
        audio = np.frombuffer(audio_bytes, dtype=np.int16)
        audio = audio.astype(np.float32) / 32768.0

        if audio.size == 0:
            return jsonify({"error": "Empty audio"}), 400

        indicators = voice_analyzer.analyze_audio_chunk(audio)
        stress_score = voice_analyzer.calculate_stress_score(indicators)
        stress_info = voice_analyzer.get_stress_level_description(stress_score)

        metrics = VoiceStressMetrics(
            timestamp=datetime.utcnow(),
            pitch_variance=indicators.get("pitch_variance", 0),
            speech_rate=indicators.get("tempo", 0),
            pause_frequency=0,
            stress_score=stress_score
        )

        return jsonify({
            "status": "success",
            "stress_score": round(stress_score, 2),
            "stress_level": stress_info["level"],
            "description": stress_info["description"],
            "indicators": indicators,
            "metrics": metrics.to_dict(),
            "timestamp": datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/combined-analysis", methods=["POST"])
def combined_analysis():
    """
    Multimodal stress fusion.
    NOTE: Behavioral outputs are heuristic-based for demo purposes.
    """
    try:
        data = request.json or {}

        facial_score = 0.0
        voice_score = 0.0
        facial_data = {}
        voice_data = {}

        # ---- Facial ---- #
        if data.get("frame"):
            try:
                image_bytes = safe_base64_decode(data["frame"])
                frame = cv2.imdecode(
                    np.frombuffer(image_bytes, np.uint8),
                    cv2.IMREAD_COLOR
                )
                if frame is not None:
                    facial_data = facial_detector.analyze_frame(frame)
                    facial_score = facial_detector.calculate_overall_stress(facial_data)
            except Exception:
                pass

        # ---- Voice ---- #
        if data.get("audio"):
            try:
                audio_bytes = base64.b64decode(data["audio"])
                audio = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0
                if audio.size > 0:
                    voice_data = voice_analyzer.analyze_audio_chunk(audio)
                    voice_score = voice_analyzer.calculate_stress_score(voice_data)
            except Exception:
                pass

        if facial_score == 0 and voice_score == 0:
            return jsonify({"error": "No valid input"}), 400

        combined = round((facial_score * 0.6 + voice_score * 0.4), 2)

        behavioral = BehavioralPattern(
            timestamp=datetime.utcnow(),
            reaction_time=250 + combined * 2,
            error_rate=combined * 0.15,
            task_completion_time=30 + combined * 0.5,
            attention_score=max(0, 100 - combined)
        )

        risk = "low" if combined < 30 else "medium" if combined < 60 else "high"

        return jsonify({
            "status": "success",
            "combined_stress": combined,
            "facial_stress": round(facial_score, 2),
            "voice_stress": round(voice_score, 2),
            "emotions": facial_data.get("emotions", {}),
            "behavioral_prediction": behavioral.to_dict(),
            "risk_level": risk,
            "timestamp": datetime.utcnow().isoformat()
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@bp.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "module": "realtime-analysis",
        "capabilities": ["facial", "voice", "fusion"]
    })
