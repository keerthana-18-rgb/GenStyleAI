import cv2
import numpy as np
import os

def generate_placeholder_asset(path, color, text):
    # Create a 500x500 transparent image
    img = np.zeros((500, 500, 4), dtype=np.uint8)
    
    # Draw a colored rectangle for the "outfit"
    cv2.rectangle(img, (100, 100), (400, 450), color + (200,), -1)
    
    # Add text
    cv2.putText(img, text, (120, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255, 255), 2)
    
    cv2.imwrite(path, img)

if __name__ == "__main__":
    os.makedirs("backend/assets/outfits", exist_ok=True)
    os.makedirs("backend/assets/makeup", exist_ok=True)
    
    generate_placeholder_asset("backend/assets/outfits/id_wedding_sherwani.png", (0, 215, 255), "Sherwani")
    generate_placeholder_asset("backend/assets/outfits/style_01.png", (128, 0, 128), "Style 01")
    generate_placeholder_asset("backend/assets/outfits/id_formal_suit.png", (50, 50, 50), "Formal Suit")
    
    print("Placeholder assets generated.")
