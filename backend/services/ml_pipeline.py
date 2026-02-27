import math
from typing import List
from models.schemas import Vector3D

class SignalProcessingPipeline:
    def detect_fall(self, accel_data: List[Vector3D]) -> dict:
        """
        Fall Detection: Analyzes accelerometer arrays to detect collapses.
        Returns a dictionary with 'is_fall' (boolean) and 'impact_power' (float).
        """
        result = {"is_fall": False, "impact_power": 0.0}
        if not accel_data or len(accel_data) < 10: return result
        
        # 1. Calculate magnitudes (x^2 + y^2 + z^2)^(1/2)
        magnitudes = [math.sqrt(v.x**2 + v.y**2 + v.z**2) for v in accel_data]
        
        # Calculate exactly how hard the impact was
        max_impact = max(magnitudes)
        result["impact_power"] = max_impact
        
        # 2. Check for standard impact (Spike > ~2.5g. 1g = 9.8 m/s^2)
        impact_threshold = 24.0 # m/s^2
        
        # 3. If impact threshold crossed, assess post-impact activity
        if max_impact >= impact_threshold:
            # Check last 30% of the window for inactivity (variance indicates stillness)
            tail_idx = int(len(magnitudes) * 0.7)
            tail = magnitudes[tail_idx:]
            if tail:
                mean_tail = sum(tail) / len(tail)
                variance = sum((m - mean_tail)**2 for m in tail) / len(tail)
                
                # If variance is low, they are lying still
                if variance < 8.0: 
                    result["is_fall"] = True
                
                # Even if variance isn't totally zero, a devastating drop force 
                # overrides the stillness check because the phone might be bouncing/rolling.
                if max_impact > 45.0:
                    result["is_fall"] = True 
        return result

    def extract_footsteps(self, accel_data: List[Vector3D]) -> int:
        """
        Footsteps Tracker: Counts peaks in accelerometer magnitude crossing the walking threshold.
        Used to determine if a person is actively moving / retrieved their footing after a fall.
        """
        if not accel_data: return 0
        magnitudes = [math.sqrt(v.x**2 + v.y**2 + v.z**2) for v in accel_data]
        
        steps = 0
        walking_threshold = 12.0 # Slightly above gravity (9.8) to register a step impact
        for i in range(1, len(magnitudes) - 1):
            if magnitudes[i] > walking_threshold and magnitudes[i] > magnitudes[i-1] and magnitudes[i] > magnitudes[i+1]:
                steps += 1
        return steps

    def extract_heart_rate_from_gyro(self, gyro_data: List[Vector3D], sample_rate_hz: int = 60) -> float:
        """
        Gyrocardiography (GCG): Estimates heart rate by analyzing micro-rotations of the chest wall.
        Detects periodic peaks in the Y-axis angular velocity that align with aortic valve opening (AO).
        """
        if len(gyro_data) < sample_rate_hz * 2:
            return 0.0 # Not enough data for a clean signal
            
        y_vals = [v.y for v in gyro_data]
        
        # Critical Fix: Raw hardware sensors have intense high-frequency static noise.
        # Apply a simple 5-point moving average filter to smooth out static jitters.
        smoothed = []
        window_size = 5
        for i in range(len(y_vals)):
            start = max(0, i - window_size // 2)
            end = min(len(y_vals), i + window_size // 2 + 1)
            smoothed.append(sum(y_vals[start:end]) / (end - start))
            
        mean_y = sum(smoothed) / len(smoothed)
        detrended = [y - mean_y for y in smoothed] # Remove DC offset
        
        # Anti-Motion Artifact Filter: 
        # Increase the threshold so we don't accidentally reject minor resting breathing as "noise"
        variance = sum(y**2 for y in detrended) / len(detrended)
        if variance > 5.0:  # Loosened from 0.5 to 5.0 
            return 0.0 # Phone is not resting on the chest. Too much noise.
        
        peaks = 0
        threshold = 0.05 # rad/s. A strong sensitivity threshold to ignore ambient sensor noise.
        
        # We need a realistic minimum time between heartbeats. 
        # For a max possible HR of 200 BPM, time between beats is 0.3 seconds.
        # At 60Hz, 0.3 seconds is ~18 samples. 
        # At 50Hz, 0.3 seconds is ~15 samples.
        min_distance_between_peaks = int(sample_rate_hz * 0.3) 
        last_peak_idx = -min_distance_between_peaks
        
        # Peak Detection: Finding the local maxima
        for i in range(1, len(detrended) - 1):
            if detrended[i] > threshold and detrended[i] > detrended[i-1] and detrended[i] > detrended[i+1]:
                if (i - last_peak_idx) > min_distance_between_peaks: 
                    peaks += 1
                    last_peak_idx = i
                
        # Convert peaks in this exact time window to Beats Per Minute (BPM)
        duration_minutes = len(gyro_data) / float(sample_rate_hz) / 60.0
        if duration_minutes > 0:
            estimated_bpm = peaks / duration_minutes
            
            # Clamp the output to realistic human biology if it glitches out (e.g. maxing at 220)
            if estimated_bpm > 220.0:
                estimated_bpm = 220.0
                
            return estimated_bpm
        return 0.0

class MLRiskModel:
    def calculate_cardiac_risk(self, gcg_bpm: float, symptoms: List[str], vitals: dict = None) -> float:
        """
        Hierarchical ML Risk Model.
        Combines processed sensor vitals with LLM-extracted symptoms to flag Silent Attacks.
        """
        risk = 10.0 # Base nominal risk
        
        # Feature 1: GCG Heart Rate Anomaly
        if gcg_bpm > 0: # 0 means we couldn't get a clean gyroscope reading (Motion artifact)
            if gcg_bpm < 40 or gcg_bpm > 150:
                risk += 65.0 # Extreme vitals: Immediate Danger (Pushes risk to 75.0, triggering Critical Dispatch)
            elif gcg_bpm < 50 or gcg_bpm > 120:
                risk += 35.0 # Concerning vitals: Moderate Danger (Pushes risk to 45.0, triggering Safety Loop/Doctor)
            else:
                risk -= 10.0 # Normal healthy vitals: Reduce baseline risk to 0
                
        # Feature 2: Silent Attack NLP Symptom mapping
        critical_symptoms = ["chest pain", "pressure", "sweating", "jaw pain", "arm pain", "shortness of breath"]
        sym_text = " ".join(symptoms).lower()
        
        matches = [sym for sym in critical_symptoms if sym in sym_text]
        risk += len(matches) * 25.0 # Weight per critical symptom
        
        return min(risk, 100.0)

class MLPipelineFacade:
    def __init__(self):
        self.dsp = SignalProcessingPipeline()
        self.ml_risk = MLRiskModel()
