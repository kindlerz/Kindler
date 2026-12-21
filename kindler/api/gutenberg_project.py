from flask import render_template, Blueprint, request, abort

from kindler.api.standard_ebooks import COVER_EXTENSIONS
from kindler.integration.metasearch import (
    get_book_details,
    Provider,
    search_book_by_provider,
)
from kindler.util import cover_response

GUTENBERG_HOST = "https://www.gutenberg.org"

gutenberg_bp = Blueprint("gutenberg", __name__, url_prefix="/gutenberg")


@gutenberg_bp.route("/")
def home():
    return render_template("index_gutenberg.html")


@gutenberg_bp.route("/search")
def search():
    # TODO - support multiple pages
    query = request.args.get("q")
    books = search_book_by_provider(Provider.GUTENBERG, query)
    return render_template(
        "result_gutenberg.html",
        query=query,
        results=books,
        gutenberg_host=GUTENBERG_HOST,
    )


@gutenberg_bp.route("/readability")
def readability_page():
    query = request.args.get("q")
    book_id = request.args.get("id")
    book_details = get_book_details(book_id)
    return render_template("read_gutenberg.html", query=query, book=book_details)


@gutenberg_bp.route("/cover/<path:path>")
def cover(path):
    if (
        not path.startswith("cache/epub/")
        or "?" in path
        or "#" in path
        or not path.lower().endswith(COVER_EXTENSIONS)
        or ".." in path.split("/")
    ):
        abort(404)
    return cover_response(f"{GUTENBERG_HOST}/{path}")
