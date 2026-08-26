import asyncio
import os
import aiohttp
from pathlib import Path
from config import TOTAL_PAGES
from http_client import get_list_pages, get_textbook_links, fetch_textbook_detail
from parser import parse_list_images, parse_detail_page
from models import BookData
from exporter import save_csv, create_zip, download_all_images


async def main():
    # Ensure images directory exists
    os.makedirs("images", exist_ok=True)

    print("=" * 60)
    print("BOOKS PARSER — Школа Nakhodka")
    print("=" * 60)

    async with aiohttp.ClientSession() as session:
        # Step 1: Fetch all list pages
        print("\n[1/4] Fetching list pages...")
        pages = await get_list_pages(session)
        print(f"  Fetched {len(pages)} pages")

        # Step 2: Extract textbook links + preview images
        print("\n[2/4] Extracting textbook links...")
        links = await get_textbook_links(session, pages)
        print(f"  Found {len(links)} textbooks")

        # Step 3: Fetch each detail page and parse
        print("\n[3/4] Fetching and parsing detail pages...")
        books: list[BookData] = []

        for book_id, url in links.items():
            html = await fetch_textbook_detail(session, url)
            book = parse_detail_page(html)
            books.append(book)

        print(f"  Parsed {len(books)} books")

        # Sort by ClassFrom ascending
        books.sort(key=lambda b: int(b.ClassFrom) if b.ClassFrom.isdigit() else 99)

        # Download images
        print("\n  Downloading images...")
        books = await download_all_images(session, books)

        # Step 4: Export
        print("\n[4/4] Exporting...")
        save_csv(books, "component_import.csv")
        create_zip("component_import.csv", "images", "books.zip")

    print("\n" + "=" * 60)
    print("DONE!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
