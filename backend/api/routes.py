from fastapi import APIRouter, HTTPException
from models.schemas import SensorWindow, ChatMessage
from services.react_engine import ReactEngine

router = APIRouter()
react_engine = ReactEngine()

@router.post("/sensor-data", response_model=dict)
async def ingest_sensor_data(window: SensorWindow):
    """
    Ingest a window array (~3s) of real-time accelerometer/gyro data vectors.
    Signal processing runs to deduce heart rate logic and falls.
    """
    try:
        result = await react_engine.process_sensor_window(window)
        return {
            "status": "processed sensor array",
            "action_taken": result["action"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stethoscope", response_model=dict)
async def use_digital_stethoscope(window: SensorWindow):
    """
    Dedicated endpoint for the Digital Stethoscope feature.
    User places phone on chest for precision Gyrocardiography reading.
    """
    try:
        result = await react_engine.process_digital_stethoscope(window)
        return {
            "status": "completed stethoscope reading",
            "action_taken": result["action"],
            "bpm": result["bpm"],
            "risk": result["risk"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat", response_model=dict)
async def chat_interaction(payload: ChatMessage):
    """
    The Agentic Symptom Checker endpoint. Combats Silent Attacks by using NLP
    to extract symptoms. The Engine acts directly if symptoms indicate critical failure.
    """
    try:
        result = await react_engine.process_chat_message(payload.user_id, payload.message)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
