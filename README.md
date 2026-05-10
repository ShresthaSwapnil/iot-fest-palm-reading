# Madame Seraphina — AI Fortune Teller & Palm Reader

A mystical, premium AI-powered fortune telling application built with FastAPI, OpenCV, MediaPipe Hands, and Gemma 3 4B (via Ollama). Madame Seraphina reads the lines of your palm to reveal your future in love, career, health, and destiny.

## Features

- **Madame Seraphina Oracle:** A dramatic AI fortune teller that provides specific future predictions with timeframes.
- **Specific Fortunes:** Tailored readings for Love & Romance, Career & Wealth, Health & Vitality, and Destiny & Life Path.
- **Mystic Insights:** Includes lucky numbers, lucky colors, power elements, and mysterious warnings from the spirits.
- **Webcam Integration:** Capture palm images directly from the browser with a golden guide.
- **Advanced Analysis:** Uses MediaPipe Hands to detect landmarks and OpenCV to analyze palm lines and geometry.
- **Premium Mystical UI:** A high-end, dark-themed experience with floating orbs, crystal ball animations, and gold/purple accents.
- **Exportable Reading:** Save your destiny as a PDF.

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
