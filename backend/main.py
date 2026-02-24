from fastapi import FastAPI, UploadFile, File, Form, Body
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
from ai_utils import AIProcessor
import database as db
import models
import uvicorn

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

processor = AIProcessor()

@app.get("/")
async def root():
    return {"message": "GenStyle AI API is running"}

@app.post("/process-frame")
async def process_frame(
    file: UploadFile = File(...),
    outfit_id: str = Form(None),
    makeup_id: str = Form(None),
    preferences: str = Form(None)
):
    contents = await file.read()
    
    import json
    prefs_dict = None
    if preferences:
        try:
            prefs_dict = json.loads(preferences)
        except:
            pass

    result = await processor.process_frame(contents, prefs_dict)
    if result is None:
        return {"error": "Failed to process frame"}
    
    frame, landmarks, analysis = result
    
    if outfit_id:
        # Load outfit asset
        asset_path = f"assets/outfits/{outfit_id}.png"
        outfit_img = cv2.imread(asset_path, cv2.IMREAD_UNCHANGED)
        if outfit_img is not None:
            frame = processor.apply_outfit(frame, outfit_img, landmarks)
        
    if makeup_id:
        # Apply makeup effects
        frame = processor.apply_makeup(frame, makeup_id, landmarks)

    _, buffer = cv2.imencode('.jpg', frame)
    jpg_as_text = base64.b64encode(buffer).decode('utf-8')
    
    return {
        "processed_image": f"data:image/jpeg;base64,{jpg_as_text}",
        "landmarks": landmarks,
        "analysis": analysis
    }

@app.post("/deep-analyze")
async def deep_analyze(
    file: UploadFile = File(...),
    occasion: str = Form("College"),
    budget: str = Form("Medium"),
    gender: str = Form(None),
    state: str = Form("India")
):
    contents = await file.read()
    analysis = await chatbot_agent.analyze_look(contents)
    
    # Add visual recommendations to deep scan response
    effective_gender = gender if gender and gender != "null" else analysis.get("archetype", "Neutral")
    analysis["visual_recommendations"] = get_curated_suggestions(effective_gender, occasion, budget, state)
    
    return analysis

@app.get("/get-inspiration")
async def get_inspiration(occasion: str = "College", gender: str = "Female", location: str = "India"):
    # Curated high-quality inspiration based on search findings
    inspiration_database = {
        "College": {
            "Female": [
                {"title": "Boho Fusion Kurti", "desc": "Earthy tones with modern denim.", "image": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=800&q=80"},
                {"title": "Oversized Streetwear", "desc": "Urban chic for campus comfort.", "image": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=800&q=80"},
                {"title": "Chic MIDI Skirt", "desc": "Elegant and casual for lectures.", "image": "https://images.unsplash.com/photo-1539008835279-43468df93035?w=800&q=80"}
            ],
            "Male": [
                {"title": "Layered Techwear", "desc": "Modern utility with style.", "image": "https://images.unsplash.com/photo-1617137968427-85924c800a22?w=800&q=80"},
                {"title": "Smart Casual Chinos", "desc": "Polished look for presentations.", "image": "https://images.unsplash.com/photo-1507673107517-484236062181?w=800&q=80"}
            ]
        },
        "Wedding": {
            "Female": [
                {"title": "Royal Bridal Lehenga", "desc": "Intricate gold embroidery for the big day.", "image": "https://images.unsplash.com/photo-1583939003579-730e3918a45a?w=800&q=80"},
                {"title": "Banarasi Silk Saree", "desc": "Traditional grace and heritage.", "image": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=800&q=80"}
            ],
            "Male": [
                {"title": "Luxury Ivory Sherwani", "desc": "Classic elegance for a royal groom.", "image": "https://images.unsplash.com/photo-1597935214946-52d6741270c1?w=800&q=80"},
                {"title": "Bespoke Midnight Tux", "desc": "Sharp and timeless for receptions.", "image": "https://images.unsplash.com/photo-1593032465175-481ac7f401a0?w=800&q=80"}
            ]
        },
        "Office": {
            "Female": [
                {"title": "Power Blazer Suit", "desc": "Dominant corporate aesthetic.", "image": "https://images.unsplash.com/photo-1485462214660-8f6451a9418e?w=800&q=80"},
                {"title": "Minimalist MIDI Dress", "desc": "Sophisticated workday fashion.", "image": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=800&q=80"}
            ],
            "Male": [
                {"title": "Slim Fit Corporate Suit", "desc": "Sharp tailoring for the boardroom.", "image": "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=800&q=80"},
                {"title": "Oxbridge Oxford Shirt", "desc": "Professional and comfortable staple.", "image": "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?w=800&q=80"}
            ]
        },
        "Party": {
            "Female": [
                {"title": "Sequin Evening Gown", "desc": "Dazzle during night celebrations.", "image": "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=800&q=80"},
                {"title": "Bold Cocktail Dress", "desc": "Chic and high-energy for events.", "image": "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=800&q=80"}
            ],
            "Male": [
                {"title": "Leather Biker Jacket", "desc": "Edgy and modern for night outs.", "image": "https://images.unsplash.com/photo-1520612224448-614777a06a28?w=800&q=80"},
                {"title": "Velvet Night Blazer", "desc": "Ultra-premium party aesthetic.", "image": "https://images.unsplash.com/photo-1594938334465-be3c150ed395?w=800&q=80"}
            ]
        }
    }
    
    # Fallback to general inspiration if specific match not found
    occ_data = inspiration_database.get(occasion, inspiration_database["College"])
    items = occ_data.get(gender, occ_data.get("Female"))
    
    return {"items": items}

from chatbot import chatbot_agent

@app.post("/chatbot-style", response_model=models.ChatSuggestion)
async def chatbot_style(
    message: str = Form(...), 
    user_id: str = Form(None),
    analysis: str = Form(None),
    gender: str = Form("Female"),
    state: str = Form("India")
):
    # print(f"Chatbot Request: {message}")
    import json
    analysis_dict = None
    if analysis and analysis != "null":
        try:
            analysis_dict = json.loads(analysis)
        except:
            # print("Failed to parse analysis JSON")

    suggestion_data = chatbot_agent.get_suggestion(message, analysis_dict, gender, state)
    
    # Map internal keys to expected model keys
    suggestion = models.ChatSuggestion(
        text=suggestion_data["text"],
        outfit_id=suggestion_data["outfit_id"],
        makeup_id=suggestion_data.get("makeup_id")
    )
    # print(f"Chatbot Response: {suggestion.text}")
    return suggestion

@app.post("/save-look")
async def save_look(history: models.StyleHistory):
    new_history = await db.add_history(history.dict())
    return {"status": "success", "data": new_history}

@app.get("/history/{user_id}")
async def get_history(user_id: str):
    history = await db.get_user_history(user_id)
    return history

@app.post("/suggest-style", response_model=models.StyleRecommendation)
async def suggest_style(
    occasion: str = Form("College"),
    gender: str = Form("Female"),
    skin_tone: str = Form("Medium"),
    location: str = Form("India"),
    budget: str = Form("Medium")
):
    recommendation = {
        "outfit_color": "Pastel Blue" if "College" in occasion else "Royal Gold",
        "lipstick": "Nude" if "College" in occasion else "Deep Red",
        "makeup_intensity": "Light" if "College" in occasion else "Bold",
        "accessory": "Classic Watch" if gender == "Male" else "Dainty Necklace",
        "text": f"For a {occasion} look in {location}, we suggest a {budget}-friendly ensemble featuring a {'Pastel Blue' if 'College' in occasion else 'Royal Gold'} palette.",
        "visual_recommendations": get_curated_suggestions(gender, occasion, budget)
    }
    return recommendation

def get_curated_suggestions(gender, occasion="College", budget="Medium", state="India"):
    # Database of high-quality suggestions mapped by Occasion -> Gender -> Items
    # Cultural Layer: Regional overrides
    cultural_db = {
        "tamilnadu": {
            "Male": {
                "Wedding": [
                    {"title": "Pure Silk Veshti with Gold Border", "image": "https://images.unsplash.com/photo-1583939003579-730e3918a45a?w=500", "category": "Outfit", "price": "₹3,500", "shop": "Amazon", "link": "https://www.amazon.in/s?k=pure+silk+veshti"},
                    {"title": "Angavastram Set", "image": "https://images.unsplash.com/photo-1597935214946-52d6741270c1?w=500", "category": "Accessory", "price": "₹1,200", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=angavastram"},
                    {"title": "Traditional Leather Sandals", "image": "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=500", "category": "Shoes", "price": "₹1,800", "shop": "Amazon", "link": "https://www.amazon.in/s?k=traditional+sandals+men"}
                ],
                "Festival": [
                    {"title": "Cotton Silk Kurta", "image": "https://images.unsplash.com/photo-1624314138470-5a2f25fa9323?w=500", "category": "Outfit", "price": "₹1,800", "shop": "Amazon", "link": "https://www.amazon.in/s?k=cotton+silk+kurta+men"},
                    {"title": "Panchakacham Set", "image": "https://images.unsplash.com/photo-1597935214946-52d6741270c1?w=500", "category": "Outfit", "price": "₹4,200", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=panchakacham"}
                ]
            },
            "Female": {
                "Wedding": [
                    {"title": "Kanchipuram Silk Saree", "image": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=500", "category": "Outfit", "price": "₹15,000", "shop": "Amazon", "link": "https://www.amazon.in/s?k=kanchipuram+silk+saree"},
                    {"title": "Temple Jewelry Set", "image": "https://images.unsplash.com/photo-1515562141207-7a18b5ce7142?w=500", "category": "Accessory", "price": "₹5,500", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=temple+jewelry"}
                ]
            }
        }
    }

    db = {
        "Wedding": {
            "Female": [
                {"title": "Royal Silk Lehenga", "image": "https://images.unsplash.com/photo-1583939003579-730e3918a45a?w=500", "category": "Outfit", "price": "₹12,499", "shop": "Amazon", "link": "https://www.amazon.in/s?k=wedding+lehenga"},
                {"title": "Kundan Jewelry Set", "image": "https://images.unsplash.com/photo-1515562141207-7a18b5ce7142?w=500", "category": "Accessory", "price": "₹4,500", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=kundan+set"},
                {"title": "Gold Embroidered Juttis", "image": "https://images.unsplash.com/photo-1610030469983-98e550d6193c?w=500", "category": "Shoes", "price": "₹1,200", "shop": "Amazon", "link": "https://www.amazon.in/s?k=bridal+juttis"}
            ],
            "Male": [
                {"title": "Royal Ivory Sherwani", "image": "https://images.unsplash.com/photo-1597935214946-52d6741270c1?w=500", "category": "Outfit", "price": "₹8,999", "shop": "Amazon", "link": "https://www.amazon.in/s?k=wedding+sherwani"},
                {"title": "Embroidered Mojaris", "image": "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=500", "category": "Shoes", "price": "₹1,500", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=mojaris"},
                {"title": "Gold Finished Watch", "image": "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=500", "category": "Accessory", "price": "₹3,200", "shop": "Amazon", "link": "https://www.amazon.in/s?k=gold+watch+men"}
            ]
        },
        "Party": {
            "Female": [
                {"title": "Sequin Evening Gown", "image": "https://images.unsplash.com/photo-1566174053879-31528523f8ae?w=500", "category": "Outfit", "price": "₹4,200", "shop": "Amazon", "link": "https://www.amazon.in/s?k=party+gown"},
                {"title": "Crystal Clutch Bag", "image": "https://images.unsplash.com/photo-1583939003579-730e3918a45a?w=500", "category": "Accessory", "price": "₹1,800", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=party+clutch"},
                {"title": "Stiletto Heels", "image": "https://images.unsplash.com/photo-1543163532-173079df30ad?w=500", "category": "Shoes", "price": "₹2,500", "shop": "Amazon", "link": "https://www.amazon.in/s?k=stiletto+heels"}
            ],
            "Male": [
                {"title": "Leather Biker Jacket", "image": "https://images.unsplash.com/photo-1520612224448-614777a06a28?w=500", "category": "Outfit", "price": "₹6,500", "shop": "Amazon", "link": "https://www.amazon.in/s?k=leather+jacket+men"},
                {"title": "Chelsea Suede Boots", "image": "https://images.unsplash.com/photo-1560343090-f0409e92791a?w=500", "category": "Shoes", "price": "₹3,800", "shop": "Amazon", "link": "https://www.amazon.in/s?k=chelsea+boots"},
                {"title": "Minimalist Chain", "image": "https://images.unsplash.com/photo-1611085583191-a3b1a30a2106?w=500", "category": "Accessory", "price": "₹950", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=men+chain"}
            ]
        },
        "College": {
            "Female": [
                {"title": "Boho Fusion Kurti", "image": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=500", "category": "Outfit", "price": "₹1,500", "shop": "Amazon", "link": "https://www.amazon.in/s?k=boho+kurti"},
                {"title": "Denim Tote Bag", "image": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=500", "category": "Accessory", "price": "₹750", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=denim+tote"},
                {"title": "Classic Canvas Sneakers", "image": "https://images.unsplash.com/photo-1562273138-f46be4ebdf33?w=500", "category": "Shoes", "price": "₹1,200", "shop": "Amazon", "link": "https://www.amazon.in/s?k=canvas+sneakers"}
            ],
            "Male": [
                {"title": "Oversized Graphic Tee", "image": "https://images.unsplash.com/photo-1617137968427-85924c800a22?w=500", "category": "Outfit", "price": "₹899", "shop": "Amazon", "link": "https://www.amazon.in/s?k=oversized+tee"},
                {"title": "Minimalist Backpack", "image": "https://images.unsplash.com/photo-1507673107517-484236062181?w=500", "category": "Accessory", "price": "₹1,800", "shop": "Flipkart", "link": "https://www.flipkart.com/search?q=minimalist+backpack"},
                {"title": "Streetwear High-Tops", "image": "https://images.unsplash.com/photo-1533867617858-e7b97e060509?w=500", "category": "Shoes", "price": "₹2,400", "shop": "Amazon", "link": "https://www.amazon.in/s?k=high+top+sneakers"}
            ]
        }
    }

    # Normalize inputs
    occ_key = "Wedding" if "Wedding" in occasion else ("Party" if "Party" in occasion else ("Festival" if "Festival" in occasion else "College"))
    gen_key = "Female" if "Female" in gender or "Feminine" in gender else "Male"
    state_key = state.lower().replace(" ", "")

    # Check Cultural DB first
    if state_key in cultural_db and gen_key in cultural_db[state_key] and occ_key in cultural_db[state_key][gen_key]:
        return cultural_db[state_key][gen_key][occ_key]
    
    # Fallback to general DB
    occ_data = db.get(occ_key, db["College"])
    items = occ_data.get(gen_key, occ_data["Female"])
    
    return items

@app.post("/upload-image", response_model=models.PhotoAnalysis)
async def upload_image(
    file: UploadFile = File(...),
    occasion: str = Form("College"),
    budget: str = Form("Medium"),
    gender: str = Form(None),
    state: str = Form("India")
):
    contents = await file.read()
    # Process the uploaded image for face/pose landmarks
    result = await processor.process_frame(contents)
    if not result:
        return {"error": "Failed to analyze image"}
    
    _, landmarks, analysis = result
    
    effective_gender = gender if gender and gender != "null" else analysis.get("gender", "Neutral")
    
    return {
        "recommended_makeup": "Soft Glow" if "Feminine" in effective_gender else "Matte Finish",
        "lipstick": "Peach" if "Feminine" in effective_gender else "Natural",
        "accessory": "Minimalist Earrings" if "Feminine" in effective_gender else "Silver Chain",
        "improvement": "Slightly warmer tones would complement your detected skin tone.",
        "face_shape": analysis.get("face_shape", "Oval"),
        "visual_recommendations": get_curated_suggestions(effective_gender, occasion, budget, state)
    }

from fastapi.staticfiles import StaticFiles
import os

# Create assets directories if they don't exist
os.makedirs("assets/outfits", exist_ok=True)

# Mount static files
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

from gen_ai_service import generative_agent

@app.post("/generate-try-on")
async def generate_high_fidelity(
    person_image: UploadFile = File(...),
    garment_image_url: str = Form(...),
    description: str = Form("Modern fashion outfit")
):
    """
    High-fidelity Generative Try-On using FAL.ai
    """
    contents = await person_image.read()
    result = await generative_agent.generate_try_on(contents, garment_image_url, description)
    return result

import httpx

@app.get("/weather-style")
async def get_weather_style(lat: float = 19.076, lon: float = 72.877):
    # Live Weather Fetch from Open-Meteo (No API Key Required)
    # Live City Name Fetch from Nominatim (Reverse Geocoding)
    
    location_name = "Mumbai"
    temp = 25
    cond = "Clear"
    
    try:
        async with httpx.AsyncClient() as client:
            # 1. Fetch City Name
            geo_res = await client.get(
                f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}",
                headers={"User-Agent": "GenStyleAI-Hackathon"}
            )
            geo_data = geo_res.json()
            location_name = geo_data.get("address", {}).get("city") or \
                           geo_data.get("address", {}).get("town") or \
                           geo_data.get("address", {}).get("village") or "Your Location"
            
            # 2. Fetch Weather Data
            weather_res = await client.get(
                f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
            )
            weather_data = weather_res.json()
            curr = weather_data.get("current_weather", {})
            temp = curr.get("temperature", 25)
            # Map description codes to human readable
            codes = {0: "Clear", 1: "Partly Cloudy", 2: "Cloudy", 3: "Overcast", 45: "Foggy", 51: "Drizzle", 61: "Rainy", 71: "Snowy", 95: "Stormy"}
            cond = codes.get(curr.get("weathercode", 0), "Clear")

    except Exception as e:
        # print(f"Weather Fetch Error: {e}")

    # AI Reasoning
    if temp > 28:
        tip = f"It's currently {temp}°C and {cond} in {location_name}. We recommend breathable linens and light colors to stay cool."
        items = get_curated_suggestions("Neutral", "College", "Medium")
    elif temp < 15:
        tip = f"Brace for the cold! It's {temp}°C in {location_name}. Prioritize layering with woolens and thermal accessories."
        items = get_curated_suggestions("Neutral", "Party", "High")
    else:
        tip = f"Pleasant weather in {location_name} at {temp}°C. Perfect for smart casuals and versatile denim looks."
        items = get_curated_suggestions("Neutral", "College", "Low")

    return {
        "location": location_name,
        "temp": temp,
        "condition": cond,
        "styling_tip": tip,
        "visual_recommendations": items[:3]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
