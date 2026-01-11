import random
import numpy as np
from datetime import datetime, timedelta
from models import BiometricData, VoiceStressMetrics, BehavioralPattern

class BiometricSimulator:
    """Simulates realistic astronaut biometric data with fatigue drift"""
    
    def __init__(self):
        self.base_heart_rate = 65
        self.base_spo2 = 98
        self.base_bp_sys = 120
        self.base_bp_dia = 80
        self.base_temp = 37.0
        self.base_cortisol = 400  # nmol/L (normal range)
        self.fatigue_level = 0  # 0-100
        
    def simulate_biometrics(self) -> BiometricData:
        """Generate realistic biometric reading with fatigue effects"""
        
        # Fatigue increases heart rate and cortisol, decreases sleep quality
        fatigue_factor = self.fatigue_level / 100
        
        heart_rate = self.base_heart_rate + (fatigue_factor * 20) + random.uniform(-5, 5)
        spo2 = self.base_spo2 - (fatigue_factor * 2) + random.uniform(-1, 1)
        bp_sys = self.base_bp_sys + (fatigue_factor * 15) + random.uniform(-5, 5)
        bp_dia = self.base_bp_dia + (fatigue_factor * 10) + random.uniform(-3, 3)
        temp = self.base_temp + random.uniform(-0.3, 0.3)
        cortisol = self.base_cortisol + (fatigue_factor * 300) + random.uniform(-50, 50)
        sleep_quality = 90 - (fatigue_factor * 40) + random.uniform(-5, 5)
        
        return BiometricData(
            timestamp=datetime.now(),
            heart_rate=round(heart_rate, 1),
            spo2=round(max(90, min(100, spo2)), 1),
            blood_pressure_sys=round(bp_sys, 1),
            blood_pressure_dia=round(bp_dia, 1),
            body_temp=round(temp, 1),
            cortisol_level=round(max(0, cortisol), 1),
            sleep_quality=round(max(0, min(100, sleep_quality)), 1)
        )
    
    def simulate_voice_stress(self) -> VoiceStressMetrics:
        """Generate voice stress metrics"""
        fatigue_factor = self.fatigue_level / 100
        
        pitch_var = 20 + (fatigue_factor * 30) + random.uniform(-5, 5)
        speech_rate = 150 - (fatigue_factor * 30) + random.uniform(-10, 10)
        pause_freq = 5 + (fatigue_factor * 10) + random.uniform(-2, 2)
        stress_score = fatigue_factor * 70 + random.uniform(0, 20)
        
        return VoiceStressMetrics(
            timestamp=datetime.now(),
            pitch_variance=round(pitch_var, 2),
            speech_rate=round(speech_rate, 1),
            pause_frequency=round(max(0, pause_freq), 2),
            stress_score=round(max(0, min(100, stress_score)), 1)
        )
    
    def simulate_behavioral(self) -> BehavioralPattern:
        """Generate behavioral pattern data"""
        fatigue_factor = self.fatigue_level / 100
        
        reaction_time = 250 + (fatigue_factor * 150) + random.uniform(-20, 20)
        error_rate = fatigue_factor * 15 + random.uniform(0, 5)
        completion_time = 30 + (fatigue_factor * 20) + random.uniform(-5, 5)
        attention = 95 - (fatigue_factor * 40) + random.uniform(-5, 5)
        
        return BehavioralPattern(
            timestamp=datetime.now(),
            reaction_time=round(reaction_time, 1),
            error_rate=round(max(0, min(100, error_rate)), 2),
            task_completion_time=round(completion_time, 1),
            attention_score=round(max(0, min(100, attention)), 1)
        )
    
    def increase_fatigue(self, amount: float = 1.0):
        """Gradually increase fatigue level"""
        self.fatigue_level = min(100, self.fatigue_level + amount)
    
    def reset_fatigue(self):
        """Reset fatigue (after rest)"""
        self.fatigue_level = max(0, self.fatigue_level - 20)
