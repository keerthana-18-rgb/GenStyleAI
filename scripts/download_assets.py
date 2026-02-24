import os
import requests

# Save to the local assets directory
outfit_dir = "assets/outfits"
os.makedirs(outfit_dir, exist_ok=True)

# Using reliable high-quality fashion images from Unsplash
styles = {
    # India
    "in_f_lehenga": "https://source.unsplash.com/featured/?lehenga",
    "in_f_saree": "https://source.unsplash.com/featured/?saree",
    "in_m_sherwani": "https://source.unsplash.com/featured/?sherwani",
    "in_m_kurta": "https://source.unsplash.com/featured/?kurta",
    "in_f_anarkali": "https://source.unsplash.com/featured/?anarkali",
    
    # USA
    "us_m_tux": "https://source.unsplash.com/featured/?tuxedo",
    "us_f_gown": "https://source.unsplash.com/featured/?gown",
    "us_m_suit": "https://source.unsplash.com/featured/?suit",
    "us_f_cocktail": "https://source.unsplash.com/featured/?cocktail-dress",
    
    # Japan
    "jp_f_furisode": "https://source.unsplash.com/featured/?furisode",
    "jp_m_hakama": "https://source.unsplash.com/featured/?hakama",
    "jp_f_yukata": "https://source.unsplash.com/featured/?yukata",
}

for name, url in styles.items():
    print(f"Downloading {name}...")
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            with open(f"{outfit_dir}/{name}.png", "wb") as f:
                f.write(response.content)
        else:
            print(f"Failed to download {name}: {response.status_code}")
    except Exception as e:
        print(f"Error downloading {name}: {e}")

print("Style acquisition complete!")
