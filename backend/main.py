from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from api.routes import router as api_router

app = FastAPI(
    title="Hridhaya Backend",
    description="Agentic AI First-Responder Re+Act Engine for Heart Attacks",
    version="1.0.0"
)

# CORS middleware for allowing frontend/dashboard connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"status": "Hridhaya Backend is running"}

@app.get("/app")
def read_mobile_app():
    return FileResponse("mobile_client.html")

# Setup Hospital ER Dashboard WebSocket
@app.websocket("/ws/dashboard")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            # Here we would stream real-time emergency data
            data = await websocket.receive_text()
            await websocket.send_text(f"Message text was: {data}")
    except Exception as e:
        print(f"WebSocket Error: {e}")
