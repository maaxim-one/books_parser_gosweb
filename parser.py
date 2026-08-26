from bs4 import BeautifulSoup
from models import BookData
from config import DEFAULTS


def parse_list_images(html: str) -> dict[str, str]:
    """Extract {book_id: cover_url} from list page HTML."""
    soup = BeautifulSoup(html, "lxml")
    images = {}

    for tb in soup.select("div.gw-textbook"):
        img = tb.select_one("img.gw-textbook__img")
        title_link = tb.select_one("a.gw-textbook__title")

        if img and img.get("src"):
            img_src = img["src"]
            if img_src.startswith("//"):
                img_src = "https:" + img_src
            elif img_src.startswith("/"):
                img_src = f"https://sh11-naxodka-r25.gosweb.gosuslugi.ru{img_src}"

            if title_link and title_link.get("href"):
                import re
                match = re.search(r'obrazovatelnye-materialy_(\d+)\.html', title_link["href"])
                if match:
                    book_id = match.group(1)
                    images[book_id] = img_src

    return images


def parse_detail_page(html: str) -> BookData:
    soup = BeautifulSoup(html, "lxml")
    book = BookData()

    # Cover image
    cover_img = soup.select_one("div.gw-book__image img, div.gw-book img, img.gw-textbook__img")
    if cover_img and cover_img.get("src"):
        cover_src = cover_img["src"]
        if cover_src.startswith("//"):
            cover_src = "https:" + cover_src
        elif cover_src.startswith("/"):
            cover_src = f"https://sh11-naxodka-r25.gosweb.gosuslugi.ru{cover_src}"
        book.Image = cover_src

    # Name/Title
    title = soup.select_one("h1.gw-book__title, .gw-book__title")
    if title:
        book.Name = title.get_text(strip=True)

    # Tags — first tag (subject), second purple tag (class)
    tags = soup.select("div.gw-book__tags .gw-tag, div.gw-tags .gw-tag")
    if len(tags) >= 2:
        book.Subject = tags[0].get_text(strip=True)
        class_text = tags[1].get_text(strip=True)
        # Extract only digit from "N класс"
        import re
        digit_match = re.search(r'(\d+)', class_text)
        if digit_match:
            book.ClassFrom = digit_match.group(1)
    elif len(tags) == 1:
        book.Subject = tags[0].get_text(strip=True)

    # Data sheet (key-value rows)
    rows = soup.select("div.gw-datasheet-row")
    for row in rows:
        key_el = row.select_one(".gw-datasheet-row__key .gw-datasheet-row__text")
        val_el = row.select_one(".gw-datasheet-row__value .gw-datasheet-row__text")
        if key_el and val_el:
            key = key_el.get_text(strip=True)
            val = val_el.get_text(strip=True)

            if key == "Автор":
                book.Authors = val
            elif key == "Серия":
                book.Series = val
            elif key == "Класс":
                if not book.ClassFrom:
                    digit_match = re.search(r'(\d+)', val)
                    if digit_match:
                        book.ClassFrom = digit_match.group(1)
            elif key == "Предмет":
                if not book.Subject:
                    book.Subject = val
            elif key == "Издательство":
                book.Publisher = val
            elif key == "Программа":
                book.Program = val
            elif key == "Вид материала":
                book.Type = val
            elif key == "Тип ресурса":
                book.TypeResource = val
            elif key == "Тип стоимости ресурса":
                book.TypePayResurse = val
            elif key == "Язык издания":
                book.PublicationLanguage = val

    # Description
    desc = soup.select_one("div.gw-book__description")
    if desc:
        book.Description = desc.get_text(strip=True)

    # Apply defaults
    for k, v in DEFAULTS.items():
        current = getattr(book, k, None)
        if not current:
            setattr(book, k, v)

    return book
