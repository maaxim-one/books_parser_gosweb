import aiohttp
import os
from config import IMAGES_DIR
from pathlib import Path


async def download_image(session: aiohttp.ClientSession, url: str, filename: str) -> str:
    """Download image and save to images/{filename}. Returns filename or empty string."""
    if not url:
        return ""

    try:
        img_data = await session.get(url, timeout=aiohttp.ClientTimeout(total=30))
        img_data.raise_for_status()
        content = img_data.content

        img_path = os.path.join(IMAGES_DIR, filename)
        with open(img_path, "wb") as f:
            while True:
                chunk = await content.read(8192)
                if not chunk:
                    break
                f.write(chunk)

        print(f"  [D] Downloaded: {filename}")
        return filename
    except Exception as e:
        print(f"  [D] ERROR downloading {filename}: {e}")
        return ""
