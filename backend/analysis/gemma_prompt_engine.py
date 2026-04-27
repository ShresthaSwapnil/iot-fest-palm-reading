import httpx
import json
from typing import Dict, Any

class GemmaPromptEngine:
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.api_url = f"{ollama_url}/api/chat"
        self.model = "gemma3:4b"

    async def generate_reading(self, palm_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates a palm reading using Gemma 3 4B via Ollama.
        """
        prompt = f"""
You are an AI palm-reading assistant. You provide mystical yet empowering readings.
Analyze the palm in an entertainment and personality-insight style. Do not claim scientific certainty.

Palm Data:
{json.dumps(palm_metrics, indent=2)}

Generate a response strictly as a JSON object with the following keys:
- "analysis": A 2-3 sentence overall mystical summary.
- "personality": A brief paragraph about their core personality traits.
- "emotional": A brief paragraph about their emotional landscape.
- "thinking": A brief paragraph about their cognitive style.
- "motivational": A short, inspiring quote or message tailored to them.
- "insights": A list of exactly 4 short bullet points (strings) highlighting their strengths.

Return ONLY the JSON object, with no markdown formatting blocks like ```json.
"""
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a helpful API that returns strictly raw JSON."},
                {"role": "user", "content": prompt}
            ],
            "stream": False
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.api_url, json=payload)
                response.raise_for_status()
                result = response.json()
                
                content = result["message"]["content"].strip()
                # Remove markdown code blocks if the model accidentally included them
                if content.startswith("```json"):
                    content = content[7:]
                if content.startswith("```"):
                    content = content[3:]
                if content.endswith("```"):
                    content = content[:-3]
                    
                return json.loads(content.strip())
                
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            # Fallback response
            return {
                "analysis": "Your palm reveals a journey of self-discovery. The lines suggest a balance between intuition and logic.",
                "personality": f"As a {palm_metrics.get('hand_type', 'balanced')} hand type, you possess a natural adaptability.",
                "emotional": f"Your {palm_metrics.get('heart_line', 'clear')} heart line points to deep emotional reserves.",
                "thinking": "You approach problems with a blend of creative insight and practical wisdom.",
                "motivational": "Trust the unique path written in your hands.",
                "insights": ["Intuitive thinker", "Adaptable nature", "Hidden creative depth", "Resilient spirit"]
            }
