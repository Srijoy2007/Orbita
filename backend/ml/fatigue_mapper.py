import numpy as np

class FatigueMapper:
    """Generate fatigue heatmap for body regions"""
    
    def __init__(self):
        self.body_regions = [
            'head', 'neck', 'shoulders', 'chest', 'upper_back',
            'lower_back', 'arms', 'hands', 'legs', 'feet'
        ]
    
    def calculate_overall_fatigue(self, heart_rate, cortisol, sleep_quality, stress_score):
        """Calculate overall fatigue score (0-100)"""
        # Weighted combination of factors
        hr_factor = min((heart_rate - 60) / 40 * 100, 100)  # Normal: 60-100 bpm
        cortisol_factor = min((cortisol - 200) / 800 * 100, 100)  # Normal: 200-1000
        sleep_factor = 100 - sleep_quality  # Inverse of quality
        stress_factor = stress_score
        
        overall = (
            hr_factor * 0.25 +
            cortisol_factor * 0.25 +
            sleep_factor * 0.30 +
            stress_factor * 0.20
        )
        
        return max(0, min(100, overall))
    
    def generate_body_map(self, overall_fatigue, reaction_time, attention_score):
        """Generate fatigue levels for each body region"""
        base_fatigue = overall_fatigue
        
        # Add variability and specific patterns
        body_map = {}
        
        # Head/cognitive regions affected by attention and stress
        cognitive_factor = (100 - attention_score) / 100
        body_map['head'] = min(100, base_fatigue * 0.9 + cognitive_factor * 30)
        body_map['neck'] = min(100, base_fatigue * 0.8 + np.random.uniform(-10, 10))
        
        # Upper body - affected by prolonged sitting/zero-g
        body_map['shoulders'] = min(100, base_fatigue * 0.85 + np.random.uniform(-5, 15))
        body_map['chest'] = min(100, base_fatigue * 0.7)
        body_map['upper_back'] = min(100, base_fatigue * 0.9 + np.random.uniform(0, 20))
        body_map['lower_back'] = min(100, base_fatigue * 0.95 + np.random.uniform(0, 15))
        
        # Arms/hands - affected by fine motor control (reaction time)
        motor_factor = min((reaction_time - 250) / 200 * 100, 100)
        body_map['arms'] = min(100, base_fatigue * 0.75 + motor_factor * 0.2)
        body_map['hands'] = min(100, base_fatigue * 0.8 + motor_factor * 0.25)
        
        # Legs/feet - less affected in zero-g but general fatigue applies
        body_map['legs'] = min(100, base_fatigue * 0.6 + np.random.uniform(-10, 5))
        body_map['feet'] = min(100, base_fatigue * 0.5 + np.random.uniform(-10, 5))
        
        return {region: round(max(0, score), 1) for region, score in body_map.items()}
    
    def get_fatigue_recommendations(self, overall_fatigue):
        """Get recommendations based on fatigue level"""
        recommendations = []
        
        if overall_fatigue < 30:
            recommendations.append({
                'priority': 'low',
                'action': 'Continue normal operations',
                'description': 'Fatigue levels are within acceptable range'
            })
        elif overall_fatigue < 60:
            recommendations.append({
                'priority': 'medium',
                'action': 'Schedule rest period within 2 hours',
                'description': 'Moderate fatigue detected - consider lighter tasks'
            })
            recommendations.append({
                'priority': 'medium',
                'action': 'Hydration check',
                'description': 'Ensure adequate fluid intake'
            })
        else:
            recommendations.append({
                'priority': 'high',
                'action': 'IMMEDIATE REST REQUIRED',
                'description': 'Critical fatigue levels - suspend non-essential operations'
            })
            recommendations.append({
                'priority': 'high',
                'action': 'Medical evaluation',
                'description': 'Consult with flight surgeon'
            })
            recommendations.append({
                'priority': 'high',
                'action': 'Reassign critical tasks',
                'description': 'Transfer responsibilities to backup crew member'
            })
        
        return recommendations

# Global instance
fatigue_mapper = FatigueMapper()
