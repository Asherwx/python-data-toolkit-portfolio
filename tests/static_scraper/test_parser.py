from data_toolkit.static_scraper.parser import parse_quotes


HTML = """
<article class="quote"><span class="text">Alpha</span>
<small class="author">Ada</small><a class="tag">python</a></article>
<article class="quote"><span class="text">Alpha</span>
<small class="author">Ada</small><a class="tag">python</a></article>
<article class="quote"><span class="text">Beta</span>
<small class="author">Lin</small><a class="tag">data</a></article>
"""


def test_parse_quotes_extracts_fields_and_deduplicates() -> None:
    records = parse_quotes(HTML, source_url="https://quotes.toscrape.com/page/1/")
    assert [(r.text, r.author, r.tags) for r in records] == [
        ("Alpha", "Ada", ("python",)),
        ("Beta", "Lin", ("data",)),
    ]


def test_parse_quotes_returns_empty_list_for_no_matches() -> None:
    assert parse_quotes("<html></html>", source_url="https://example.test") == []

