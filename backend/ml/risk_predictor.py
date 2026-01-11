import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os

class RiskPredictor:
    """ML model to predict astronaut error probability"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
    def create_training_data(self, n_samples=1000):
        """Generate synthetic training data based on astronaut performance research"""
        np.random.seed(42)
        
        # Features: heart_rate, spo2, cortisol, sleep_quality, stress_score, reaction_time
        data = []
        labels = []
        
        for _ in range(n_samples):
            # Normal condition (low risk)
            if np.random.random() < 0.4:
                heart_rate = np.random.normal(70, 5)
                spo2 = np.random.normal(98, 1)
                cortisol = np.random.normal(400, 50)
                sleep_quality = np.random.normal(85, 5)
                stress_score = np.random.normal(20, 10)
                reaction_time = np.random.normal(280, 20)
                error_prob = np.random.uniform(0, 0.15)
                
            # Moderate fatigue (medium risk)
            elif np.random.random() < 0.7:
                heart_rate = np.random.normal(85, 8)
                spo2 = np.random.normal(96, 1.5)
                cortisol = np.random.normal(600, 80)
                sleep_quality = np.random.normal(60, 10)
                stress_score = np.random.normal(50, 15)
                reaction_time = np.random.normal(350, 30)
                error_prob = np.random.uniform(0.15, 0.50)
                
            # High fatigue (high risk)
            else:
                heart_rate = np.random.normal(95, 10)
                spo2 = np.random.normal(94, 2)
                cortisol = np.random.normal(800, 100)
                sleep_quality = np.random.normal(40, 10)
                stress_score = np.random.normal(75, 10)
                reaction_time = np.random.normal(420, 40)
                error_prob = np.random.uniform(0.50, 0.95)
            
            data.append([heart_rate, spo2, cortisol, sleep_quality, stress_score, reaction_time])
            labels.append(1 if error_prob > 0.5 else 0)  # Binary classification
        
        return np.array(data), np.array(labels)
    
    def train(self):
        """Train the risk prediction model"""
        X, y = self.create_training_data()
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train Random Forest
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        return self.model.score(X_scaled, y)
    
    def predict_risk(self, heart_rate, spo2, cortisol, sleep_quality, stress_score, reaction_time):
        """Predict error probability for current state"""
        if not self.is_trained:
            self.train()
        
        features = np.array([[heart_rate, spo2, cortisol, sleep_quality, stress_score, reaction_time]])
        features_scaled = self.scaler.transform(features)
        
        # Get probability of high-risk class
        prob = self.model.predict_proba(features_scaled)[0][1]
        
        # Determine risk level
        if prob < 0.3:
            risk_level = "low"
        elif prob < 0.6:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        return {
            'error_probability': round(prob * 100, 2),
            'risk_level': risk_level,
            'confidence': round(max(self.model.predict_proba(features_scaled)[0]) * 100, 2)
        }
    
    def get_risk_factors(self, heart_rate, spo2, cortisol, sleep_quality, stress_score, reaction_time):
        """Identify which factors contribute most to risk"""
        factors = []
        
        if heart_rate > 85:
            factors.append({
                'factor': 'Elevated Heart Rate',
                'value': heart_rate,
                'severity': 'high' if heart_rate > 95 else 'medium'
            })
        
        if spo2 < 95:
            factors.append({
                'factor': 'Low Blood Oxygen',
                'value': spo2,
                'severity': 'high' if spo2 < 93 else 'medium'
            })
        
        if cortisol > 600:
            factors.append({
                'factor': 'High Cortisol (Stress)',
                'value': cortisol,
                'severity': 'high' if cortisol > 750 else 'medium'
            })
        
        if sleep_quality < 60:
            factors.append({
                'factor': 'Poor Sleep Quality',
                'value': sleep_quality,
                'severity': 'high' if sleep_quality < 40 else 'medium'
            })
        
        if stress_score > 60:
            factors.append({
                'factor': 'High Stress Score',
                'value': stress_score,
                'severity': 'high' if stress_score > 75 else 'medium'
            })
        
        if reaction_time > 350:
            factors.append({
                'factor': 'Slow Reaction Time',
                'value': reaction_time,
                'severity': 'high' if reaction_time > 400 else 'medium'
            })
        
        return factors

# Global instance
risk_predictor = RiskPredictor()
