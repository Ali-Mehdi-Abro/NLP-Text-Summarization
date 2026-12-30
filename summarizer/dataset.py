"""Load the project dataset from JSON or CSV."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = ROOT / "data" / "articles.json"

_REQUIRED = ("id", "title", "article", "reference_summary")


def load_articles(path=None) -> list:
    """Load articles from the bundled JSON file or from a CSV file.

    A replacement CSV from a public source such as Kaggle should use
    the columns id, title, category, article, and reference_summary.
    The columns text and summary are also accepted.
    """
    dataset_path = Path(path) if path else DEFAULT_DATASET
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")

    if dataset_path.suffix.lower() == ".csv":
        articles = _load_csv(dataset_path)
    else:
        with dataset_path.open(encoding="utf-8") as handle:
            articles = json.load(handle)

    if not isinstance(articles, list) or not articles:
        raise ValueError("The dataset must be a non-empty list of articles.")

    cleaned = []
    for index, article in enumerate(articles, start=1):
        if not str(article.get("article", "")).strip():
            continue
        record = {
            "id": str(article.get("id") or f"A{index:02d}"),
            "title": str(article.get("title") or "Untitled"),
            "category": str(article.get("category") or "General"),
            "article": str(article["article"]).strip(),
            "reference_summary": str(article.get("reference_summary") or "").strip(),
        }
        missing = [field for field in _REQUIRED if not record[field] and field != "reference_summary"]
        if missing:
            raise ValueError(f"Article {record['id']} is missing: {', '.join(missing)}")
        cleaned.append(record)

    if not cleaned:
        raise ValueError("No usable articles were found in the dataset.")
    return cleaned


def _load_csv(path: Path) -> list:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    articles = []
    for row in rows:
        articles.append(
            {
                "id": row.get("id") or row.get("article_id") or "",
                "title": row.get("title") or "Untitled",
                "category": row.get("category") or "General",
                "article": row.get("article") or row.get("text") or "",
                "reference_summary": row.get("reference_summary") or row.get("summary") or "",
            }
        )
    return articles


def find_article(articles: list, article_id: str) -> dict:
    """Return the article with this id, ignoring letter case."""
    key = article_id.strip().lower()
    for article in articles:
        if article["id"].lower() == key:
            return article
    known = ", ".join(article["id"] for article in articles)
    raise KeyError(f"No article with id '{article_id}'. Available ids: {known}")
