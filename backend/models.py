from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class User(BaseModel):
    user_id: str
    gender: str
    skin_tone: Optional[str] = None
    preferred_style: Optional[str] = None

class StyleHistory(BaseModel):
    user_id: str
    user_name: Optional[str] = "Fashionista"
    occasion: str
    outfit_id: str
    outfit_name: Optional[str] = None
    outfit_image: Optional[str] = None
    makeup_id: Optional[str] = None
    chat_context: Optional[List[dict]] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ChatSuggestion(BaseModel):
    text: str
    outfit_id: str
    makeup_id: Optional[str] = None

class VisualRecommendation(BaseModel):
    title: str
    image: str
    category: str # "Outfit", "Accessory", or "Shoes"
    price: str
    shop: str # "Amazon", "Flipkart", etc.
    link: str

class StyleRecommendation(BaseModel):
    outfit_color: str
    lipstick: str
    makeup_intensity: str
    accessory: str
    text: Optional[str] = None
    visual_recommendations: List[VisualRecommendation] = []

class PhotoAnalysis(BaseModel):
    recommended_makeup: str
    lipstick: str
    accessory: str
    improvement: str
    face_shape: Optional[str] = None
    visual_recommendations: List[VisualRecommendation] = []

class HelpResponse(BaseModel):
    steps: List[str]
    tips: List[str]
