import fal_client
import os
from dotenv import load_dotenv

load_dotenv()

class GenerativeStylist:
    def __init__(self):
        self.api_key = os.getenv("FAL_KEY")
        if self.api_key:
            os.environ["FAL_KEY"] = self.api_key

    async def generate_try_on(self, person_image_bytes: bytes, garment_image_url: str, description: str = "A professional outfit"):
        """
        Uses FAL.ai Virtual Try-On model to merge human image and garment.
        Now supports uploading local bytes.
        """
        if not self.api_key:
            return {"error": "FAL_KEY not configured"}

        try:
            # Upload the person image to FAL's temporary storage
            person_image_url = fal_client.upload(person_image_bytes, "image/jpeg")
            
            # Using the IDM-Vton model on FAL.ai
            result = await fal_client.subscribe_async(
                "fal-ai/idm-vton",
                arguments={
                    "human_image_url": person_image_url,
                    "garment_image_url": garment_image_url,
                    "description": description
                },
            )
            return result
        except Exception as e:
            return {"error": str(e)}

generative_agent = GenerativeStylist()
