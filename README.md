# GenStyle AI: The Future of Cultural & Contextual Fashion 👗✨

**GenStyle AI** is a premium, state-of-the-art AI Stylist and Virtual Try-On platform designed to bridge the gap between traditional culture and modern fashion technology. Built for the modern individual, it provides real-time, context-aware styling advice using advanced computer vision and generative AI.

---

## 🚀 Key Features

### 1. 🤖 Contextual AI Stylist
- **Live Atmosphere Sensing**: Automatically fetches real-time weather and location data to suggest outfits that are both stylish and practical for your environment.
- **Cultural Intelligence**: State-based styling awareness (e.g., Tamil Nadu) that recommends authentic traditional attire for weddings and festivals.

### 2. 🪞 High-Fidelity Virtual Try-On (VTO)
- **Generative AI VTO**: Powered by FAL.ai, users can see themselves in any garment with photorealistic accuracy.
- **AR Overlays**: Real-time augmented reality filters for instant visual feedback on outfits and accessories.

### 3. 🔍 Deep AI Silhouette Scan
- **Computer Vision Analysis**: Analyzes body proportions, skin tone, and face shape using MediaPipe to provide personalized fitness and style scores.
- **Suitability Metrics**: Real-time feedback on how well a selected garment matches your detected physique and complexion.

### 4. 📊 Personalized Style Profiler
- **Styling History**: A rich dashboard to track your fashion journey, including saved looks and AI conversation snippets.
- **Persistent Identity**: Secure local storage for a personalized experience across multiple sessions.

---

## 🛠️ Tech Stack

- **Frontend**: Next.js 14, React, Tailwind CSS, Framer Motion (for fluid animations), Lucide React.
- **Backend**: FastAPI (Python), Motor (Asynchronous MongoDB), OpenCV, MediaPipe.
- **AI Brain**: Google Gemini 1.5 Pro/Flash (Vision & LLM), FAL.ai (Generative Try-On).
- **APIs**: Open-Meteo (Weather), Nominatim (Geolocation).

---

## 🏗️ Architecture

```mermaid
graph TD
    A[User Frontend] --> B[FastAPI Gateway]
    B --> C[Computer Vision Engine - MediaPipe]
    B --> D[AI Logic - Google Gemini]
    B --> E[Generative VTO - FAL.ai]
    B --> F[MongoDB Persistence]
    B --> G[External APIs - Weather/Geo]
```

---

## 📦 Installation & Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- MongoDB instance (local or Atlas)

### Backend Setup
1. `cd backend`
2. `python -m venv venv`
3. `source venv/bin/activate` (or `.\venv\Scripts\activate` on Windows)
4. `pip install -r requirements.txt`
5. Create a `.env` file with:
   ```env
   MONGO_URL=your_mongodb_url
   GEMINI_API_KEY=your_gemini_key
   FAL_KEY=your_fal_ai_key
   ```
6. `python main.py`

### Frontend Setup
1. `cd frontend`
2. `npm install`
3. `npm run dev`

---

## 🏆 Hackathon Submission
This project was developed with a focus on **visual excellence**, **cultural inclusivity**, and **practical utility**. It represents a scalable solution for the future of e-commerce and personal styling.

**Developed by: Team GenStyle**
