import httpx
import json
import random
from typing import Dict, Any

class GemmaPromptEngine:
    def __init__(self, ollama_url: str = "http://localhost:11434"):
        self.api_url = f"{ollama_url}/api/chat"
        self.model = "gemma3:4b"

    async def generate_reading(self, palm_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generates a fortune-telling palm reading using Gemma 3 4B via Ollama.
        This is a dramatic, mystical fortune teller — not a generic personality quiz.
        """
        # Inject randomness seed so same hand shape doesn't get the same reading
        seed = random.randint(1000, 9999)
        
        prompt = f"""
You are Madame Seraphina, a legendary fortune teller and palm reader who has been reading palms for 40 years. You speak in a dramatic, mystical, but warm tone. You give SPECIFIC and UNIQUE predictions — never vague platitudes. You read the future written in the lines and shape of the palm.

IMPORTANT RULES:
- Give SPECIFIC predictions with timeframes (e.g. "within the next 3 months", "by the end of this year", "in your 30s")
- Reference SPECIFIC things like career changes, romantic encounters, travel destinations, financial windfalls, health warnings
- Make each reading DRAMATICALLY DIFFERENT based on the palm data below — DO NOT give the same generic reading for everyone
- Be theatrical and mystical but also surprisingly specific
- Include both positive fortunes AND gentle warnings
- Reference the actual palm metrics in your reading (hand type, line qualities, etc.)

Random seed for uniqueness: {seed}

Palm Data Analyzed:
{json.dumps(palm_metrics, indent=2)}

Generate a response strictly as a JSON object with the following keys:

- "prophecy": A dramatic 2-3 sentence opening prophecy. Start with something like "The stars have aligned..." or "Your palm speaks of..." — make it theatrical and specific to THIS person's palm data. Reference specific metrics.

- "love_fortune": A specific prediction about their love life and relationships. Include a timeframe. If the heart line is deep, predict passionate encounters. If faint, warn about emotional walls. Be SPECIFIC — mention seasons, events, encounters. 3-4 sentences.

- "career_fortune": A specific prediction about their career, money, and professional destiny. Reference the hand type (fire=entrepreneurial, earth=steady builder, air=intellectual pursuits, water=creative arts). Include financial predictions with timeframes. 3-4 sentences.

- "health_fortune": A specific prediction about their health, vitality, and physical wellbeing. Reference the life line quality. Include advice about specific body areas or habits. 2-3 sentences.

- "destiny_fortune": A dramatic revelation about their overall life path and ultimate destiny. What is their life's great purpose? What challenge must they overcome? 3-4 sentences.

- "warning": A single mysterious warning or piece of advice. Something like "Beware the offer that comes on a Wednesday" or "Do not ignore the dream about water." Make it cryptic and intriguing.

- "lucky_numbers": An array of exactly 3 lucky numbers between 1 and 99.

- "lucky_color": A single specific color (not just "blue" — say "midnight sapphire" or "burnt amber").

- "power_element": Based on their hand type, give their power element with a one-line description of what it means.

- "fortune_rating": A number from 1-10 rating their overall fortune. Be honest — not everyone gets a 10.

Return ONLY the JSON object, with no markdown formatting blocks like ```json.
"""
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are Madame Seraphina, a mystical fortune teller. You return strictly raw JSON responses. Every reading you give is unique and specific — never generic."},
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "options": {
                "temperature": 1.2,
                "top_p": 0.95
            }
        }

        try:
            async with httpx.AsyncClient(timeout=90.0) as client:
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
            # Fallback response — still fortune-teller style
            hand = palm_metrics.get('hand_type', 'earth')
            heart = palm_metrics.get('heart_line', 'clear')
            life = palm_metrics.get('life_line', 'clear')
            
            fortunes = {
                "earth": {
                    "career": "The foundations you've been building are about to pay off. Within the next 6 months, a significant financial opportunity will present itself through someone you already know. Do not hesitate — earth hands rarely get second chances at the same door.",
                    "love": f"Your {heart} heart line reveals a love that grows slowly but burns eternal. Someone from your past will re-enter your life before winter. The connection will surprise you.",
                    "destiny": "You are the mountain — unshakeable, enduring. Your life's purpose is to build something that outlasts you. A legacy of stability in a chaotic world."
                },
                "fire": {
                    "career": "Your entrepreneurial fire is about to ignite. A bold career move in the coming months will feel terrifying but will prove to be the best decision you've made in years. Trust the spark.",
                    "love": f"With your {heart} heart line, passion comes in waves. A magnetic connection is approaching — likely through travel or an unexpected social gathering. It will be intense.",
                    "destiny": "You are the flame — transformative and unstoppable. Your destiny is to inspire and lead. The resistance you feel now is the universe testing your resolve."
                },
                "air": {
                    "career": "Your intellectual gifts are about to be recognized. A new opportunity involving communication, teaching, or technology will appear within 3 months. It comes with a significant raise.",
                    "love": f"Your {heart} heart line speaks of a love built on intellectual connection. Someone who challenges your mind will enter your orbit soon. Let them in.",
                    "destiny": "You are the wind — free, curious, ever-moving. Your purpose is to bridge ideas and people. The breakthrough you've been seeking is closer than you think."
                },
                "water": {
                    "career": "Your creative intuition is your greatest asset. A project born from your imagination will gain unexpected attention. By next season, you'll see the first fruits of a passion project turning profitable.",
                    "love": f"With your {heart} heart line, you love deeply and feel everything. A soul-deep connection is written in your lines — someone who understands your unspoken words. They're coming.",
                    "destiny": "You are the ocean — deep, mysterious, powerful. Your life's purpose is to heal and create. The emotional depth you carry is not a burden — it's your superpower."
                }
            }
            
            f = fortunes.get(hand, fortunes["earth"])
            
            return {
                "prophecy": f"The lines of your palm burn with the energy of {hand}. Your {heart} heart line and {life} life line paint a vivid portrait of a soul standing at the threshold of transformation. The fates have much to reveal.",
                "love_fortune": f["love"],
                "career_fortune": f["career"],
                "health_fortune": f"Your {life} life line suggests strong vitality, but the stars warn you to pay attention to your sleep patterns. Your body is resilient, but even the strongest vessel needs rest. Prioritize stillness in the coming weeks.",
                "destiny_fortune": f["destiny"],
                "warning": "Beware the opportunity that arrives on a day of rain. Not all that glitters is meant for you — some gold belongs to another chapter.",
                "lucky_numbers": [random.randint(1, 99) for _ in range(3)],
                "lucky_color": random.choice(["midnight sapphire", "burnt amber", "twilight rose", "emerald shadow", "golden dusk", "obsidian violet"]),
                "power_element": f"{hand.title()} — the element of {'foundation and endurance' if hand == 'earth' else 'passion and transformation' if hand == 'fire' else 'intellect and freedom' if hand == 'air' else 'intuition and depth'}",
                "fortune_rating": random.randint(5, 9)
            }
