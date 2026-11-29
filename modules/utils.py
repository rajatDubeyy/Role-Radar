import re


def clean_text(text: str) -> str:
    """Lower-case and normalise whitespace (punctuation is kept so c++, c#, node.js still match)."""
    text = (text or "").lower()
    text = text.replace("•", " ").replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip()


def google_search_url(query: str) -> str:
    from urllib.parse import quote_plus
    return "https://www.google.com/search?q=" + quote_plus(query)
