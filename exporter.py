import csv
import os
import asyncio
import zipfile
from pathlib import Path
from models import BookData
from config import IMAGES_DIR, OUTPUT_CSV, OUTPUT_ZIP
from downloader import download_image


def extract_image_filename(url: str) -> str:
    """Extract filename from image URL: {id}_{hash}.{ext}"""
    import re

    if not url:
        return ""

    # Pattern: /netcat_files/generated/70/115/176x235/{ID}/{HASH}.{ext}?...
    match = re.search(r'(\d+)/([^/?\.]+)\.(jpeg|jpg|png|gif|webp)', url)
    if match:
        book_id = match.group(1)
        ext = match.group(3)
        return f"{book_id}_{match.group(2)}.{ext}"

    # Fallback: just basename
    basename = url.split("?")[0].split("/")[-1]
    if basename:
        return basename

    return f"image_{hash(url)}.jpg"


def save_csv(books: list[BookData], filepath: str):
    fields = [
        "Image", "Name", "Authors", "Series", "ClassFrom", "ClassTo",
        "Subject", "Program", "Publisher", "Description",
        "Type", "File1", "File2",
        "TypeResource", "IsOVZ", "TypePayResurse",
        "UrlResurse", "PublicationLanguage"
    ]

    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, delimiter=";")
        writer.writeheader()
        for book in books:
            d = book.model_dump()
            writer.writerow(d)

    print(f"\n[CSV] Saved {len(books)} books to {filepath}")


async def download_all_images(session, books: list[BookData]) -> list[BookData]:
    """Download all images and replace URL with filename in books."""
    for i, book in enumerate(books):
        if book.Image:
            filename = extract_image_filename(book.Image)
            result = await download_image(session, book.Image, filename)
            book.Image = result

            print(f"  [{i+1}/{len(books)}] Image saved: {book.Image}")
        else:
            book.Image = ""

    return books


def create_zip(csv_path: str, images_dir: str, zip_path: str):
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(csv_path, os.path.basename(csv_path))

        img_dir = Path(images_dir)
        if img_dir.exists():
            for img_file in img_dir.iterdir():
                if img_file.is_file():
                    zf.write(img_file, img_file.name)

    print(f"[ZIP] Created {zip_path}")
