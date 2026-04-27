from fastapi import FastAPI, HTTPException, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uuid
import httpx
import os
import shutil

from analysis import (
    HandDetector, PalmClassifier, PalmGeometry, 
    PalmLineDetector, GemmaPromptEngine,
    decode_image, encode_image, resize_image
)

app = FastAPI(title="AI Palm Reader API")

# Enable CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount frontend static files
# Make sure to run this file from the backend folder or adjust the path
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
os.makedirs(FRONTEND_DIR, exist_ok=True)
# We will mount it after creating the files

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Initialize models
hand_detector = HandDetector()
palm_classifier = PalmClassifier()
palm_geometry = PalmGeometry()
palm_line_detector = PalmLineDetector()
gemma_engine = GemmaPromptEngine()

class Base64Image(BaseModel):
    image: str

@app.get("/api/health")
async def health_check():
    """Check API and Ollama health."""
    ollama_status = "unknown"
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.get("http://localhost:11434/")
            if response.status_code == 200:
                ollama_status = "connected"
    except Exception:
        ollama_status = "disconnected"
        
    return {"status": "ok", "ollama": ollama_status}

@app.post("/api/analyze")
async def analyze_palm(payload: Base64Image):
    """
    Main endpoint: receives base64 image, runs full MediaPipe + OpenCV pipeline,
    generates metrics, calls Gemma for reading, and returns full JSON.
    """
    try:
        # 1. Decode and preprocess image
        image = decode_image(payload.image)
        image = resize_image(image)
        
        # 2. Hand detection
        hand_data, annotated_img = hand_detector.detect(image)
        if not hand_data:
            raise HTTPException(status_code=400, detail="No hand detected. Please ensure your palm is clearly visible.")
            
        # 3. Extract metrics
        metrics = palm_geometry.extract_metrics(hand_data)
        
        # 4. Classify hand shape
        hand_type = palm_classifier.classify(hand_data)
        metrics["hand_type"] = hand_type
        
        # 5. Detect palm lines
        lines = palm_line_detector.detect_lines(image, hand_data)
        metrics.update(lines)
        
        # 6. Generate narrative via Gemma
        reading = await gemma_engine.generate_reading(metrics)
        
        # Encode annotated image for frontend
        annotated_base64 = encode_image(annotated_img)
        
        # Assemble response
        return {
            "success": True,
            "metrics": metrics,
            "reading": reading,
            "annotated_image": annotated_base64
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze image: {str(e)}")

# Mount static files (must be at the end to not override API routes)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
