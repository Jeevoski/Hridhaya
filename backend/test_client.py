import requests
import json
import time

API_URL = "http://127.0.0.1:8000/api/v1"

def generate_fall_with_recovery():
    """
    Simulates a Fall where the person GETS BACK UP (Footsteps > 1)
    """
    # 1. Normal State
    accel = [{"x": 0.0, "y": 9.8, "z": 0.0} for _ in range(10)]
    
    # 2. Huge Spike: Person collapses
    accel.append({"x": 5.0, "y": 31.5, "z": 8.0}) 
    
    # 3. Quick Immobility (variance drops momentarily)
    accel.extend([{"x": 9.7, "y": 0.1, "z": -0.2} for _ in range(5)]) 
    
    # 4. Footsteps! Getting back up and walking
    for _ in range(5):
        accel.append({"x": 0.0, "y": 14.0, "z": 0.0}) # Step Peak
        accel.append({"x": 0.0, "y": 9.8, "z": 0.0})  # Normal

    gyro = [{"x": 0.0, "y": 0.0, "z": 0.0} for _ in range(30)]

    return {
        "user_id": "patient_recovered",
        "timestamp": time.time(),
        "accelerometer": accel,
        "gyroscope": gyro,
        "location_lat": 12.9716,
        "location_lng": 77.5946
    }

def generate_fatal_fall():
    """
    Simulates a Fall where the person is IMMOBILE (0 footsteps)
    """
    accel = [{"x": 0.0, "y": 9.8, "z": 0.0} for _ in range(10)]
    accel.append({"x": 5.0, "y": 31.5, "z": 8.0}) # Collapse
    accel.extend([{"x": 9.7, "y": 0.1, "z": -0.2} for _ in range(30)]) # Lying perfectly still
    gyro = [{"x": 0.0, "y": 0.0, "z": 0.0} for _ in range(41)]

    return {
        "user_id": "patient_fatal",
        "timestamp": time.time(),
        "accelerometer": accel,
        "gyroscope": gyro,
        "location_lat": 12.9716,
        "location_lng": 77.5946
    }

print("\n==========================================================")
print("1. TESTING FALL WITH RECOVERY (Footsteps Detected)")
print("==========================================================")
try:
    response1 = requests.post(f"{API_URL}/sensor-data", json=generate_fall_with_recovery())
    print("\n[Result]:", response1.json())
except Exception as e:
    print("\nFAILED: Server Offline.")

print("\n==========================================================")
print("2. TESTING FATAL FALL (0 Footsteps + Timer Expiration)")
print("==========================================================")
try:
    response2 = requests.post(f"{API_URL}/sensor-data", json=generate_fatal_fall())
    print("\n[Result]:", response2.json())
except Exception as e:
    print("\nFAILED:", e)
