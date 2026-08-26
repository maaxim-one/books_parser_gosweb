import aiohttp
import asyncio
from bs4 import BeautifulSoup
from config import BASE_URL, MAIN_LIST_URL, CATEGORY_PARAM, ITEMS_PER_PAGE, TOTAL_PAGES


async def fetch_page(session: aiohttp.ClientSession, url: str) -> str:
    async with session.get(url, timeout=aiohttp.ClientTimeout(total=60)) as response:
        response.raise_for_status()
        return await response.text()


async def get_list_pages(session: aiohttp.ClientSession) -> list[dict]:
    pages = []
    for i in range(TOTAL_PAGES):
        if i == 0:
            url = f"{MAIN_LIST_URL}?{CATEGORY_PARAM}"
        else:
            cur_pos = i * ITEMS_PER_PAGE
            url = f"{MAIN_LIST_URL}?{CATEGORY_PARAM}&curPos={cur_pos}"

        print(f"[P] Fetching list page {i+1}/{TOTAL_PAGES}: {url}")
        html = await fetch_page(session, url)
        pages.append((url, html))
        await asyncio.sleep(0.5)

    return pages


async def get_textbook_links(session: aiohttp.ClientSession, pages: list[tuple]) -> dict[str, str]:
    """Returns {textbook_id: full_url}"""
    links = {}
    for _, html in pages:
        soup = BeautifulSoup(html, "lxml")
        textbooks = soup.select("div.gw-textbook")

        for tb in textbooks:
            title_link = tb.select_one("a.gw-textbook__title")
            img_link = tb.select_one("a.gw-textbook__img")

            if title_link and title_link.get("href"):
                link = title_link["href"]
                if not link.startswith("http"):
                    link = f"{BASE_URL}{link}"
                # Extract ID from URL: obrazovatelnye-materialy_{ID}.html
                import re
                match = re.search(r'obrazovatelnye-materialy_(\d+)\.html', link)
                if match:
                    book_id = match.group(1)
                    links[book_id] = link
                else:
                    links[link] = link

    return links


async def fetch_textbook_detail(session: aiohttp.ClientSession, url: str) -> str:
    print(f"[P] Fetching detail page: {url}")
    html = await fetch_page(session, url)
    await asyncio.sleep(0.5)
    return html
