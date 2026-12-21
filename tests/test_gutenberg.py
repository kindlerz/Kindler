import pytest

from kindler.api import gutenberg_project
from kindler.api.gutenberg_project import gutenberg_bp
from kindler.api.home import home_bp

BOOK = {
    "id": 7,
    "title": "Pride and Prejudice",
    "author": "Jane Austen",
    "coverImageUrl": "https://www.gutenberg.org/cache/epub/1342/pg1342.cover.medium.jpg",
    "epubUrl": "https://www.gutenberg.org/ebooks/1342.epub3.images",
    "koboUrl": None,
    "mobiUrl": "https://www.gutenberg.org/ebooks/1342.kindle.images",
    "azwUrl": "https://www.gutenberg.org/ebooks/1342.kf8.images",
    "htmlUrl": "https://www.gutenberg.org/ebooks/1342.html.images",
    "summary": "A novel about Elizabeth Bennet.",
}


@pytest.fixture
def client(app):
    app.register_blueprint(home_bp)
    app.register_blueprint(gutenberg_bp)
    return app.test_client()


def test_search_renders_metasearch_results(client, monkeypatch):
    monkeypatch.setattr(
        gutenberg_project, "search_book_by_provider", lambda provider, q: [BOOK]
    )

    html = client.get("/gutenberg/search?q=pride").get_data(as_text=True)

    assert "Pride and Prejudice" in html
    assert "Jane Austen" in html
    assert "/gutenberg/readability?id=7" in html
    assert 'src="/gutenberg/cover/cache/epub/1342/pg1342.cover.medium.jpg"' in html


def test_readability_renders_links_and_summary(client, monkeypatch):
    monkeypatch.setattr(gutenberg_project, "get_book_details", lambda book_id: BOOK)

    html = client.get("/gutenberg/readability?id=7&q=pride").get_data(as_text=True)

    assert BOOK["epubUrl"] in html
    assert BOOK["azwUrl"] in html
    assert BOOK["mobiUrl"] in html
    assert BOOK["summary"] in html


def test_readability_without_summary(client, monkeypatch):
    monkeypatch.setattr(
        gutenberg_project, "get_book_details", lambda book_id: {**BOOK, "summary": ""}
    )

    resp = client.get("/gutenberg/readability?id=7&q=pride")

    assert resp.status_code == 200
    assert "<p></p>" not in resp.get_data(as_text=True)
