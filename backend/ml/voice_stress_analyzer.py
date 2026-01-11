import numpy as np
import librosa
from scipy import signal

class VoiceStressAnalyzer:
    """Analyze voice for stress indicators using advanced audio features"""
    
    def __init__(self, sample_rate=22050):
        self.sample_rate = sample_rate
        self.baseline_pitch = None
        self.baseline_energy = None
        
    def analyze_audio_chunk(self, audio_data):
        """Analyze a chunk of audio for stress indicators"""
        
        # Ensure audio is float32
        audio = audio_data.astype(np.float32)
        
        # Normalize audio
        if np.max(np.abs(audio)) > 0:
            audio = audio / np.max(np.abs(audio))
        
        stress_indicators = {
            'pitch_variance': 0,
            'speech_rate': 0,
            'energy_level': 0,
            'voice_tremor': 0,
            'mfcc_variance': 0,
            'spectral_centroid': 0,
            'zero_crossing_rate': 0
        }
        
        # 1. Extract MFCC (Mel-frequency cepstral coefficients) - best for stress
        try:
            mfccs = librosa.feature.mfcc(
                y=audio,
                sr=self.sample_rate,
                n_mfcc=13,
                n_fft=2048,
                hop_length=512
            )
            
            # MFCC variance (high variance = stress/emotion)
            mfcc_variance = np.var(mfccs, axis=1).mean()
            stress_indicators['mfcc_variance'] = min(100, mfcc_variance * 10)
            
        except Exception as e:
            print(f"MFCC extraction error: {e}")
        
        # 2. Extract pitch (fundamental frequency)
        try:
            pitches, magnitudes = librosa.piptrack(
                y=audio,
                sr=self.sample_rate,
                fmin=80,
                fmax=400
            )
            
            # Get pitch variance (high variance = stress)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if len(pitch_values) > 0:
                pitch_variance = np.std(pitch_values)
                stress_indicators['pitch_variance'] = min(100, pitch_variance * 2)
            
        except Exception as e:
            print(f"Pitch extraction error: {e}")
        
        # 3. Calculate energy/volume variance
        try:
            energy = librosa.feature.rms(y=audio)[0]
            stress_indicators['energy_level'] = np.mean(energy) * 1000
            stress_indicators['energy_variance'] = np.std(energy) * 1000
        except Exception as e:
            print(f"Energy extraction error: {e}")
        
        # 4. Detect voice tremor (high-frequency variations)
        try:
            tremor = self._detect_tremor(audio)
            stress_indicators['voice_tremor'] = tremor
        except Exception as e:
            print(f"Tremor detection error: {e}")
        
        # 5. Estimate speech rate (tempo)
        try:
            onset_env = librosa.onset.onset_strength(y=audio, sr=self.sample_rate)
            tempo = librosa.beat.tempo(onset_envelope=onset_env, sr=self.sample_rate)
            stress_indicators['tempo'] = tempo[0] if len(tempo) > 0 else 0
        except Exception as e:
            print(f"Tempo extraction error: {e}")
        
        # 6. Spectral centroid (brightness of sound - higher when stressed)
        try:
            spectral_centroids = librosa.feature.spectral_centroid(
                y=audio,
                sr=self.sample_rate
            )[0]
            centroid_mean = np.mean(spectral_centroids)
            # Normalize to 0-100 (normal speech ~1000-3000 Hz)
            stress_indicators['spectral_centroid'] = min(100, (centroid_mean / 3000) * 100)
        except Exception as e:
            print(f"Spectral centroid error: {e}")
        
        # 7. Zero crossing rate (speech vs noise discrimination)
        try:
            zcr = librosa.feature.zero_crossing_rate(audio)[0]
            stress_indicators['zero_crossing_rate'] = np.mean(zcr) * 100
        except Exception as e:
            print(f"ZCR error: {e}")
        
        return stress_indicators
    
    def _detect_tremor(self, audio):
        """Detect voice tremor (micro-vibrations indicate stress)"""
        try:
            # Apply bandpass filter to isolate tremor frequencies (4-8 Hz)
            sos = signal.butter(4, [4, 8], 'bandpass', fs=self.sample_rate, output='sos')
            tremor_signal = signal.sosfilt(sos, audio)
            
            # Calculate tremor intensity
            tremor_intensity = np.std(tremor_signal) * 100
            
            return min(100, tremor_intensity)
        except:
            return 0
    
    def calculate_stress_score(self, voice_indicators):
        """Calculate overall voice stress score (0-100)"""
        
        # Extract indicators with defaults
        pitch_var = voice_indicators.get('pitch_variance', 0)
        energy_var = voice_indicators.get('energy_variance', 0)
        tremor = voice_indicators.get('voice_tremor', 0)
        tempo = voice_indicators.get('tempo', 120)
        mfcc_var = voice_indicators.get('mfcc_variance', 0)
        spectral_centroid = voice_indicators.get('spectral_centroid', 50)
        zcr = voice_indicators.get('zero_crossing_rate', 10)
        
        # Tempo stress (deviation from normal 100-150 bpm)
        tempo_stress = abs(tempo - 125) / 125 * 100 if tempo > 0 else 0
        
        # Weighted combination of all features
        stress = (
            pitch_var * 0.20 +        # Pitch variance
            energy_var * 0.10 +       # Energy variance
            tremor * 0.20 +           # Voice tremor
            tempo_stress * 0.10 +     # Speech rate deviation
            mfcc_var * 0.25 +         # MFCC variance (most important)
            spectral_centroid * 0.10 + # Spectral brightness
            zcr * 0.05                # Zero crossing rate
        )
        
        return round(max(0, min(100, stress)), 1)
    
    def get_stress_level_description(self, stress_score):
        """Get human-readable stress level"""
        if stress_score < 30:
            return {
                'level': 'Low',
                'color': 'green',
                'description': 'Voice patterns indicate calm and relaxed state'
            }
        elif stress_score < 60:
            return {
                'level': 'Moderate',
                'color': 'yellow',
                'description': 'Voice shows signs of mild stress or concentration'
            }
        else:
            return {
                'level': 'High',
                'color': 'red',
                'description': 'Voice indicates significant stress or anxiety'
            }

# Global instance
voice_analyzer = VoiceStressAnalyzer()
