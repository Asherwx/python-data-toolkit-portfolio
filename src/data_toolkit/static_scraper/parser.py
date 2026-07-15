from bs4 import BeautifulSoup

from .models import StaticRecord


def parse_quotes(html: str, source_url: str) -> list[StaticRecord]:
    soup = BeautifulSoup(html, "html.parser")
    records: list[StaticRecord] = []
    seen: set[tuple[str, str]] = set()
    for node in soup.select("article.quote, div.quote"):
        text_node = node.select_one(".text")
        author_node = node.select_one(".author")
        if text_node is None or author_node is None:
            continue
        text = text_node.get_text(strip=True)
        author = author_node.get_text(strip=True)
        key = (text, author)
        if not text or not author or key in seen:
            continue
        seen.add(key)
        records.append(
            StaticRecord(
                text=text,
                author=author,
                tags=tuple(tag.get_text(strip=True) for tag in node.select(".tag")),
                source_url=source_url,
            )
        )
    return records

