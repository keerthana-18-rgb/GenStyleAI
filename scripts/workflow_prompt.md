# GenStyle AI: Project Workflow & Technical Specification

This document serves as a comprehensive prompt and technical blueprint for rebuilding or extending the **GenStyle AI** application. Use this prompt with a capable coding AI to recreate the system.

---

## **1. App Vision**
**GenStyle AI** is a premium fashion assistant that combines real-time AR try-ons with generative AI recommendations. It analyzes user video feeds to detect skin tone, body shape, and proportions, then suggests and overlays outfits/makeup dynamically.

## **2. Technology Stack**
- **Frontend:** Next.js 15+ (App Router), React 19, Tailwind CSS, Framer Motion (for premium UI/UX).
- **Backend:** Python 3.12+, FastAPI, Uvicorn.
- **Database:** MongoDB (using `motor` for async operations).
- **AI/CV Engine:**
  - **MediaPipe:** Pose and Face Landmarking.
  - **OpenCV:** Real-time frame processing and asset overlay.
  - **Google Gemini 1.5 Flash:** Fashion styling intelligence (LLM).
  - **FAL.ai (IDM-Vton):** High-fidelity generative virtual try-on.

## **3. Backend Architecture**
- **`main.py`**: The entry point. Handles FastAPI routes for frame processing, chatbot interaction, and generative try-on.
- **`ai_utils.py`**: Core Computer Vision logic.
  - Uses `PoseLandmarker` and `FaceLandmarker` to find body/face coordinates.
  - Implements `analyze_user` for skin tone (average BGR brightness) and body shape (shoulder-to-hip ratio).
  - Implements `apply_outfit` and `apply_makeup` using image processing (transparent overlays).
- **`chatbot.py`**: Integration with Google Generative AI.
  - Provides contextual prompts to Gemini including user analysis data.
  - Returns structured JSON suggestions (text, outfit_id, makeup_id).
- **`gen_ai_service.py`**: Wrapper for FAL.ai's IDM-Vton model for high-res image generation.
- **`database.py`**: Async MongoDB connection for user history and profiles.

## **4. Frontend Architecture**
- **`/app/page.tsx`**: Main dashboard with video feed and real-time AR visualization.
- **`/app/history/page.tsx`**: List of saved looks and styles.
- **Components & Styling**:
  - Glassmorphic UI elements.
  - Smooth transitions using Framer Motion.
  - Desktop-first responsive design.

## **5. Environment Variables (.env)**
```env
MONGO_URL=mongodb://localhost:27017
FAL_KEY=your_fal_api_key
GEMINI_API_KEY=your_gemini_api_key
```

## **6. Setup & Execution Steps**
### **Step 1: Backend Setup**
1. Initialize a Python virtual environment.
2. Install dependencies: `fastapi uvicorn google-generativeai motor python-dotenv opencv-python numpy fal-client pydantic mediapipe`.
3. Download MediaPipe models (`pose_landmarker.task`, `face_landmarker.task`) into a `backend/models/` folder.
4. Run `python main.py`.

### **Step 2: Frontend Setup**
1. Navigate to `frontend`.
2. Run `npm install`.
3. Start dev server: `npm run dev`.

---

## **7. Core Implementation Prompt (For AI Agents)**
> "Build a full-stack fashion AI app called 'GenStyle AI'. 
> Use a FastAPI backend that processes webcam frames using MediaPipe and OpenCV. 
> Implement an 'AIProcessor' class that overlays PNG outfits onto body landmarks and detects skin tone. 
> Integrate Google Gemini 1.5 Flash to provide styling tips based on the CV analysis. 
> Create a Next.js frontend with a glassmorphic design that streams processed frames and displays AI suggestions. 
> Ensure all backend responses are JSON structured and the system includes a MongoDB history log."
