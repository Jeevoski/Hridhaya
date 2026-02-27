from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class Vector3D(BaseModel):
    x: float
    y: float
    z: float

class SensorWindow(BaseModel):
    user_id: str
    timestamp: float
    # Expecting a window of 2-3 seconds of sensor data at ~50Hz (e.g., 100-150 samples)
    accelerometer: List[Vector3D] = Field(..., description="Array of accelerometer readings (m/s^2)")
    gyroscope: List[Vector3D] = Field(..., description="Array of gyroscope readings (rad/s)")
    location_lat: float
    location_lng: float

class VitalsAndSymptoms(BaseModel):
    user_id: str
    age: int = 40
    gender: str = "Unknown"
    reported_symptoms: List[str] = [] # e.g., ["chest pain", "sweating"]

class ChatMessage(BaseModel):
    user_id: str
    message: str
