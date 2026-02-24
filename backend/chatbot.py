import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

load_dotenv()

class StyleChatbot:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Available Assets Registry
        self.assets = {
            "outfits": ["in_m_sherwani", "jp_f_furisode", "us_m_tux", "us_m_suit", "us_m_leather", "in_m_kurta", "jp_f_yukata", "us_m_denim", "in_m_dhoti"],
            "makeup": ["id_royal_glow", "id_minimalist", "id_bold_classic", "id_natural", "id_shimmer"]
        }

    def get_suggestion(self, message: str, analysis: dict = None, gender: str = "Female", state: str = "India"):
        if not self.api_key:
            return {"text": "Gemini API key not configured.", "outfit_id": "us_m_suit", "makeup_id": "id_natural"}

        try:
            # Contextual Prompting with Culture
            prompt = f"""
            You are 'GenStyle Assistant', a world-class AI Fashion Stylist.
            User Message: "{message}"
            User Preferences: Gender: {gender}, Regional Context: {state}
            User Analysis: {json.dumps(analysis) if analysis else "No analysis available"}
            
            Available Outfits: {self.assets['outfits']}
            Available Makeup: {self.assets['makeup']}
            
            Rules:
            1. Provide a friendly, expert style suggestion (at most 2 sentences).
            2. Incorporate the user's analyzed skin tone, body shape, and regional culture (State: {state}).
            3. If the state is 'Tamil Nadu' and the occasion is 'Wedding' or 'Festival', suggest traditional South Indian attire like Veshti or Kanchipuram Saree.
            4. You MUST pick the most appropriate outfit_id and makeup_id from the lists provided.
            5. Mention that the user can explore real-world trends in the 'Global Style Inspiration' gallery below the HUD for even more ideas.
            6. Return a JSON object with keys: "text", "outfit_id", "makeup_id".
            
            Example JSON:
            {{
                "text": "Based on your fair skin tone and inverted triangle build, I recommend this Navy Sherwani which balances your proportions perfectly for a wedding.",
                "outfit_id": "in_m_sherwani",
                "makeup_id": "id_royal_glow"
            }}
            """
            
            response = self.model.generate_content(prompt)
            # Remove markdown code blocks if present
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_response)
            
            return data
        except Exception as e:
            # print(f"Gemini Suggestion Error: {e}")
            return {
                "text": "I'm having trouble matching your style right now, but a classic tailored fit never fails!",
                "outfit_id": "us_m_suit",
                "makeup_id": "id_natural"
            }

    async def analyze_look(self, image_data: bytes):
        if not self.api_key:
            return {"error": "Gemini API key not configured."}

        try:
            # Prepare the image for Gemini
            import PIL.Image
            import io
            img = PIL.Image.open(io.BytesIO(image_data))

            prompt = """
            As an elite AI Fashion Stylist, perform a professional 'Deep Scan' on this user.
            Analyze:
            1. Apparent Gender & Style Archetype (e.g., Feminine Elegant, Masculine Streetwear).
            2. Exact Skin Tone & Undertone (e.g., Warm Olive, Cool Fair).
            3. Body Proportions (e.g., High-waisted, Broad-shouldered).
            4. Current Outfit Assessment (if applicable).
            
            Return a JSON object:
            {
                "archetype": "string",
                "skin_tone": "string",
                "proportions": "string",
                "occasion_match": "string",
                "expert_tip": "One powerful styling tip"
            }
            """
            
            response = self.model.generate_content([prompt, img])
            clean_response = response.text.replace("```json", "").replace("```", "").strip()
            return json.loads(clean_response)
        except Exception as e:
            # print(f"Gemini Vision Error: {e}")
            return {
                "archetype": "Modern Individual",
                "skin_tone": "Authentic",
                "proportions": "Dynamic",
                "occasion_match": "Versatile",
                "expert_tip": "Confidence is your best accessory while I refresh my vision!"
            }

chatbot_agent = StyleChatbot()
