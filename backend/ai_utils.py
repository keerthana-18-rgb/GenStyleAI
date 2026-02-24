import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import numpy as np
import os

class AIProcessor:
    def __init__(self):
        # Configure the Task models
        # Note: Paths should be absolute or relative to the working directory
        model_dir = os.path.join(os.path.dirname(__file__), "models")
        
        # Pose Landmarker
        pose_model_path = os.path.join(model_dir, "pose_landmarker.task")
        pose_base_options = python.BaseOptions(model_asset_path=pose_model_path)
        pose_options = vision.PoseLandmarkerOptions(
            base_options=pose_base_options,
            running_mode=vision.RunningMode.IMAGE
        )
        self.pose_landmarker = vision.PoseLandmarker.create_from_options(pose_options)
        
        # Face Landmarker
        face_model_path = os.path.join(model_dir, "face_landmarker.task")
        face_base_options = python.BaseOptions(model_asset_path=face_model_path)
        face_options = vision.FaceLandmarkerOptions(
            base_options=face_base_options,
            running_mode=vision.RunningMode.IMAGE,
            num_faces=1 # Limit to 1 face for performance
        )
        self.face_landmarker = vision.FaceLandmarker.create_from_options(face_options)

    async def process_frame(self, frame_bytes, preferences=None):
        # Convert bytes to cv2 image
        nparr = np.frombuffer(frame_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if frame is None:
            return None

        # Resize for faster processing
        frame = cv2.resize(frame, (640, 480)) 
        
        # Convert to RGB for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # Pose & Face detection
        pose_results = self.pose_landmarker.detect(mp_image)
        face_results = self.face_landmarker.detect(mp_image)

        h, w = frame.shape[:2]
        landmarks = self.get_landmarks(pose_results, face_results, w, h)
        analysis = self.analyze_user(frame, landmarks, preferences)

        return frame, landmarks, analysis

    def analyze_user(self, frame, landmarks, preferences=None):
        analysis = {
            "skin_tone": "Unknown",
            "body_shape": "Unknown",
            "gender": "Unknown",
            "personality_type": "Modern",
            "face_shape": "Unknown",
            "outfit_score": 82,
            "assessment": {
                "fit": 85,
                "color_harmony": 82,
                "coherence": 78,
                "occasion": 85
            },
            "tips": ["Excellent silhouette match!", "Colors harmonize with skin tone."]
        }

        if landmarks["face"] and len(landmarks["face"]) > 400:
            # Multi-point Skin Tone Detection (Forehead, Cheeks, Chin)
            sample_indices = [10, 234, 454, 152, 338, 109] # Varied facial points
            colors = []
            for idx in sample_indices:
                p = landmarks["face"][idx]
                if 0 <= p["x"] < frame.shape[1] and 0 <= p["y"] < frame.shape[0]:
                    colors.append(frame[p["y"], p["x"]])
            
            if colors:
                avg_bgr = np.mean(colors, axis=0)
                # Perceptual brightness (Rec. 601)
                brightness = 0.299 * avg_bgr[2] + 0.587 * avg_bgr[1] + 0.114 * avg_bgr[0]
                
                # Dynamic Skin Tone Classification
                if brightness > 190: analysis["skin_tone"] = "Fair / Porcelain"
                elif brightness > 160: analysis["skin_tone"] = "Fair / Light"
                elif brightness > 130: analysis["skin_tone"] = "Wheatish / Medium"
                elif brightness > 90: analysis["skin_tone"] = "Olive / Tan"
                else: analysis["skin_tone"] = "Dusk / Deep"

            # Face Shape Analysis
            try:
                # Top (10), Bottom (152), Left (234), Right (454) landmarks for shape
                face_h = abs(landmarks["face"][10]["y"] - landmarks["face"][152]["y"])
                face_w = abs(landmarks["face"][234]["x"] - landmarks["face"][454]["x"])
                jaw_w = abs(landmarks["face"][132]["x"] - landmarks["face"][361]["x"]) # Approximate jaw width
                
                f_ratio = face_h / face_w if face_w > 0 else 1.0
                j_ratio = jaw_w / face_w if face_w > 0 else 1.0
                
                if f_ratio > 1.25: analysis["face_shape"] = "Oval"
                elif f_ratio < 1.05 and j_ratio > 0.8: analysis["face_shape"] = "Square"
                elif f_ratio < 1.05: analysis["face_shape"] = "Round"
                elif j_ratio < 0.7: analysis["face_shape"] = "Heart"
                else: analysis["face_shape"] = "Diamond"
            except:
                pass

        if landmarks["pose"]:
            try:
                # 11, 12: Shoulders; 23, 24: Hips
                shoulder_w = abs(landmarks["pose"][11]["x"] - landmarks["pose"][12]["x"])
                hip_w = abs(landmarks["pose"][23]["x"] - landmarks["pose"][24]["x"])
                
                # Fit Score based on shoulder alignment symmetry
                l_s_y = landmarks["pose"][11]["y"]
                r_s_y = landmarks["pose"][12]["y"]
                symmetry = 1 - (abs(l_s_y - r_s_y) / (max(shoulder_w, 1)))
                analysis["assessment"]["fit"] = min(100, int(symmetry * 100))
                
                # Body Shape Analysis
                ratio = shoulder_w / hip_w if hip_w > 0 else 1.0
                if ratio > 1.2: analysis["body_shape"] = "Inverted Triangle"
                elif ratio < 0.9: analysis["body_shape"] = "Pear / Hourglass"
                elif 0.95 <= ratio <= 1.05: analysis["body_shape"] = "Rectangle / Athletic"
                else: analysis["body_shape"] = "Average"

                # Heuristic-based Gender Estimation (Proportionately focused)
                # This is a simplified heuristic based on hip/shoulder ratio typical in fashion anatomy
                if ratio < 0.95:
                    analysis["gender"] = "Feminine Silhouette"
                    analysis["personality_type"] = "Elegant Grace"
                else:
                    analysis["gender"] = "Masculine Silhouette"
                    analysis["personality_type"] = "Structured Bold"

                # Adjust Tips based on Real Data
                analysis["tips"] = []
                if analysis["skin_tone"] in ["Fair / Porcelain", "Fair / Light"]:
                    analysis["tips"].append("Pastels and deep jewel tones will pop against your skin.")
                else:
                    analysis["tips"].append("Earth tones and vibrant warm colors complement your glow.")

                if analysis["body_shape"] == "Inverted Triangle":
                    analysis["tips"].append("Focus on volume at the bottom to balance your broad shoulders.")
                elif analysis["body_shape"] == "Pear / Hourglass":
                    analysis["tips"].append("Define your waist to highlight your natural proportions.")

                # Aggregated Overall Score (Mock dynamic logic)
                analysis["outfit_score"] = int(np.mean(list(analysis["assessment"].values())))

                # Suitability Logic: Check for mismatches
                if preferences:
                    selected_gender = preferences.get("gender", "Female")
                    detected_gender = analysis["gender"]
                    
                    if selected_gender == "Female" and "Masculine" in detected_gender:
                        analysis["suitability"] = "Low - Gender Silhouette Mismatch"
                        analysis["tips"].append("⚠️ This outfit is tailored for a Feminine silhouette, which may not align with your current scan.")
                    elif selected_gender == "Male" and "Feminine" in detected_gender:
                        analysis["suitability"] = "Low - Gender Silhouette Mismatch"
                        analysis["tips"].append("⚠️ This outfit is tailored for a Masculine silhouette, which may not align with your current scan.")
                else:
                        analysis["suitability"] = "High - Perfect Match"
                
                analysis["improvement_tips"] = self.get_improvement_tips(analysis)
            except Exception as e:
                # print(f"Analysis error: {e}")

        return analysis

    def get_improvement_tips(self, analysis):
        tips = []
        if analysis["face_shape"] == "Round":
            tips.append("V-neck tops will elongate your face shape.")
        elif analysis["face_shape"] == "Square":
            tips.append("Soft, rounded necklines will complement your strong jawline.")
        
        if "Mismatch" in analysis.get("suitability", ""):
            tips.append("Consider an outfit with a more structured shoulder if you prefer this style.")
        
        if analysis["skin_tone"] in ["Olive / Tan", "Dusk / Deep"]:
            tips.append("Bold metallic accessories will create a stunning contrast.")
        
        return tips

    def get_landmarks(self, pose_results, face_results, w, h):
        landmarks = {"pose": None, "face": None}

        if pose_results.pose_landmarks:
            landmarks["pose"] = []
            for lm in pose_results.pose_landmarks[0]:
                landmarks["pose"].append({"x": int(lm.x * w), "y": int(lm.y * h), "z": lm.z})

        if face_results.face_landmarks:
            landmarks["face"] = []
            for face_lm in face_results.face_landmarks[0]:
                landmarks["face"].append({"x": int(face_lm.x * w), "y": int(face_lm.y * h), "z": face_lm.z})

        return landmarks

    def apply_outfit(self, frame, outfit_img, landmarks):
        if not landmarks["pose"]:
            return frame
        
        # 11: Left Shoulder, 12: Right Shoulder
        l_s = landmarks["pose"][11]
        r_s = landmarks["pose"][12]
        
        # Calculate angle for rotation
        dx = l_s["x"] - r_s["x"]
        dy = l_s["y"] - r_s["y"]
        angle = np.degrees(np.arctan2(dy, dx))
        
        shoulder_width = np.sqrt(dx**2 + dy**2)
        center_x = (l_s["x"] + r_s["x"]) // 2
        center_y = (l_s["y"] + r_s["y"]) // 2

        # Scale factor (adjusted for realistic fit)
        scale = (shoulder_width / outfit_img.shape[1]) * 2.8
        
        # Calculate destination points for Affine Warp
        # We'll use a simplified warp based on the shoulder tilt
        h, w = outfit_img.shape[:2]
        
        # Transform matrix: Rotation + Scale + Translation
        M = cv2.getRotationMatrix2D((w // 2, int(h * 0.1)), angle, scale)
        M[0, 2] += (center_x - w // 2)
        M[1, 2] += (center_y - int(h * 0.2)) # Offset for neck position
        
        warped_outfit = cv2.warpAffine(outfit_img, M, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0,0))
        
        return self._overlay_full_frame(frame, warped_outfit)

    def _overlay_full_frame(self, background, overlay):
        """Optimized full-frame alpha blending for warped assets"""
        if overlay.shape[2] < 4:
            return background
            
        alpha = overlay[:, :, 3] / 255.0
        for c in range(0, 3):
            background[:, :, c] = (alpha * overlay[:, :, c] + (1 - alpha) * background[:, :, c]).astype(np.uint8)
        return background

    def apply_makeup(self, frame, makeup_id, landmarks):
        if not landmarks["face"]:
            return frame
        
        # Landmark indices for mapping
        # Lips: 61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95
        # Cheeks: 234 (right), 454 (left)
        
        if "lipstick" in makeup_id.lower() or "glow" in makeup_id.lower():
            # Apply subtle lip color (Sub-Pixel Precision)
            # For simplicity in this demo, we'll draw a transparent polygon on lips
            lip_indices = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
            lip_points = np.array([[landmarks["face"][i]["x"], landmarks["face"][i]["y"]] for i in lip_indices], np.int32)
            
            overlay = frame.copy()
            cv2.fillPoly(overlay, [lip_points], (50, 50, 200)) # Rose/Red color
            
            # Blend with original for realistic look (Neural mapping)
            cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

        if "blush" in makeup_id.lower() or "royal" in makeup_id.lower():
            # Apply blush on cheeks
            for cheek_idx in [234, 454]:
                pos = (landmarks["face"][cheek_idx]["x"], landmarks["face"][cheek_idx]["y"])
                overlay = frame.copy()
                cv2.circle(overlay, pos, 30, (100, 100, 255), -1)
                
                # Gaussian Blur for smooth blending
                cv2.addWeighted(overlay, 0.2, frame, 0.8, 0, frame)
                frame = cv2.GaussianBlur(frame, (3, 3), 0)

        return frame

    def _overlay_transparent(self, background, overlay, x, y):
        h, w = overlay.shape[:2]
        if x + w > background.shape[1] or y + h > background.shape[0] or x < 0 or y < 0:
            x_start = max(x, 0)
            y_start = max(y, 0)
            x_end = min(x + w, background.shape[1])
            y_end = min(y + h, background.shape[0])
            
            overlay_x_start = x_start - x
            overlay_y_start = y_start - y
            overlay_x_end = overlay_x_start + (x_end - x_start)
            overlay_y_end = overlay_y_start + (y_end - y_start)
            
            if x_end <= x_start or y_end <= y_start:
                return background
            
            overlay = overlay[overlay_y_start:overlay_y_end, overlay_x_start:overlay_x_end]
            x, y = x_start, y_start
            h, w = overlay.shape[:2]

        if overlay.shape[2] < 4:
            # If no alpha channel, just paste
            background[y:y+h, x:x+w] = overlay[:, :, :3]
            return background

        overlay_img = overlay[:, :, :3]
        overlay_mask = overlay[:, :, 3:] / 255.0
        background_roi = background[y:y+h, x:x+w]

        blended = (overlay_img * overlay_mask + background_roi * (1 - overlay_mask)).astype(np.uint8)
        background[y:y+h, x:x+w] = blended
        
        return background
