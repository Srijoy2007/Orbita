from utils import BiometricSimulator
from models import BiometricData, VoiceStressMetrics, BehavioralPattern
from routes.biometrics import biometric_data, voice_data, behavioral_data
import threading
import time

class SimulatorService:
    """Background service to continuously generate simulated data"""
    
    def __init__(self):
        self.simulator = BiometricSimulator()
        self.running = False
        self.thread = None
        self.interval = 2  # Generate data every 2 seconds
        self.scenario = 'normal'  # normal, moderate_fatigue, high_fatigue
        
    def set_scenario(self, scenario):
        """Change simulation scenario"""
        scenarios = {
            'normal': 0,
            'moderate_fatigue': 50,
            'high_fatigue': 85,
            'critical': 95
        }
        
        if scenario in scenarios:
            self.scenario = scenario
            self.simulator.fatigue_level = scenarios[scenario]
            return True
        return False
    
    def start(self):
        """Start the simulation service"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._simulate_loop, daemon=True)
            self.thread.start()
            return True
        return False
    
    def stop(self):
        """Stop the simulation service"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        return True
    
    def _simulate_loop(self):
        """Main simulation loop"""
        while self.running:
            # Generate new data
            bio = self.simulator.simulate_biometrics()
            voice = self.simulator.simulate_voice_stress()
            behavior = self.simulator.simulate_behavioral()
            
            # Add to storage
            biometric_data.append(bio)
            voice_data.append(voice)
            behavioral_data.append(behavior)
            
            # Gradually increase fatigue over time (simulate mission progression)
            if self.scenario == 'normal':
                self.simulator.increase_fatigue(0.1)
            elif self.scenario == 'moderate_fatigue':
                self.simulator.increase_fatigue(0.3)
            elif self.scenario == 'high_fatigue':
                self.simulator.increase_fatigue(0.5)
            
            # Keep only last 24 hours of data (assuming 1 point per 2 sec = 43200 points)
            max_points = 43200
            if len(biometric_data) > max_points:
                biometric_data.pop(0)
                voice_data.pop(0)
                behavioral_data.pop(0)
            
            time.sleep(self.interval)
    
    def get_status(self):
        """Get simulator status"""
        return {
            'running': self.running,
            'scenario': self.scenario,
            'current_fatigue': round(self.simulator.fatigue_level, 1),
            'data_points': len(biometric_data),
            'interval_seconds': self.interval
        }

# Global instance
simulator_service = SimulatorService()
