# AI Palm Reader

A production-quality AI-powered palm reading web application built with FastAPI, OpenCV, MediaPipe Hands, and Gemma 3 4B (via Ollama).

## Features

- **Webcam Integration:** Capture palm images directly from the browser.
- **Hand Detection:** Uses MediaPipe Hands to detect 21 landmarks and bound the palm region.
- **Palm Analysis:** Uses OpenCV to extract heuristic palm metrics (symmetry, finger spacing, thumb openness) and analyze palm lines (heart, life, head, fate).
- **Hand Classification:** Classifies the palm into Fire, Water, Earth, or Air elements based on palm geometry.
- **AI Narrative:** Passes the extracted metrics to a local Gemma 3 4B model (via Ollama) to generate a personalized, mystical palm reading.
- **Mystical UI:** A premium, glassmorphic design system using emerald and gold accents.

## Prerequisites

1. **Python 3.10+** (Required by MediaPipe).
2. **Ollama** installed and running locally.

### Setup Ollama & Gemma

Download and install [Ollama](https://ollama.com/).
Then, in your terminal, run:

```bash
ollama serve
```

In a new terminal, download the Gemma model:

```bash
ollama pull gemma3:4b
```

## Installation

1. Go to the backend folder, create a virtual environment, and install dependencies:
```bash
cd palm-reader-ai/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run the application:
```bash
uvicorn main:app --reload
```

3. Open your browser and go to: `http://localhost:8000`

## Project Structure

- `frontend/`: HTML, CSS, JS for the web interface.
- `backend/`: FastAPI application.
- `backend/analysis/`: The computer vision and AI pipeline modules.
  - `hand_detector.py`: MediaPipe landmark detection.
  - `palm_classifier.py`: Element classification.
  - `palm_geometry.py`: Palm metric extraction.
  - `palm_line_detector.py`: Line prominence heuristics.
  - `gemma_prompt_engine.py`: Ollama API integration.
- `uploads/`: Temporary storage for processed images (gitignored).

## Disclaimer

This application is designed for entertainment purposes. The AI-generated insights are not scientifically proven and should not be taken as factual life advice.
