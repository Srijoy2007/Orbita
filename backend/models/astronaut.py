from dataclasses import dataclass
from typing import List, Dict
from datetime import datetime

@dataclass
class BiometricData:
    timestamp: datetime
    heart_rate: float  # bpm
    spo2: float  # percentage
    blood_pressure_sys: float  # mmHg
    blood_pressure_dia: float  # mmHg
    body_temp: float  # celsius
    cortisol_level: float  # nmol/L
    sleep_quality: float  # 0-100 score
    
    def to_dict(self):
        return {
            'timestamp': self.timestamp.isoformat(),
            'heart_rate': self.heart_rate,
            'spo2': self.spo2,
            'blood_pressure': f"{self.blood_pressure_sys}/{self.blood_pressure_dia}",
            'body_temp': self.body_temp,
            'cortisol_level': self.cortisol_level,
            'sleep_quality': self.sleep_quality
        }

@dataclass
class VoiceStressMetrics:
    timestamp: datetime
    pitch_variance: float  # Hz
    speech_rate: float  # words per minute
    pause_frequency: float  # pauses per minute
    stress_score: float  # 0-100
    
    def to_dict(self):
        return {
            'timestamp': self.timestamp.isoformat(),
            'pitch_variance': self.pitch_variance,
            'speech_rate': self.speech_rate,
            'pause_frequency': self.pause_frequency,
            'stress_score': self.stress_score
        }

@dataclass
class BehavioralPattern:
    timestamp: datetime
    reaction_time: float  # milliseconds
    error_rate: float  # percentage
    task_completion_time: float  # minutes
    attention_score: float  # 0-100
    
    def to_dict(self):
        return {
            'timestamp': self.timestamp.isoformat(),
            'reaction_time': self.reaction_time,
            'error_rate': self.error_rate,
            'task_completion_time': self.task_completion_time,
            'attention_score': self.attention_score
        }

@dataclass
class MissionTask:
    task_id: str
    name: str
    description: str
    complexity: float  # 0-100
    estimated_duration: int  # minutes
    critical: bool
    subtasks: List[Dict] = None
    
    def to_dict(self):
        return {
            'task_id': self.task_id,
            'name': self.name,
            'description': self.description,
            'complexity': self.complexity,
            'estimated_duration': self.estimated_duration,
            'critical': self.critical,
            'subtasks': self.subtasks or []
        }
