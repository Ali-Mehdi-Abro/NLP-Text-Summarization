"""
Text Summarization
Natural Language Processing course project

Group members:
    Ali Mehdi (134)
    Abdullah Iqbal (216)

Instructor: Ma'am Mahnoor

The program has four visible stages:
    1. Input handling: dataset row, text file, typed text, or a direct string.
    2. Text preprocessing: tokenization, stopword removal, lemmatization, stemming.
    3. Processing logic: TF-IDF ranking, with a word-frequency baseline.
    4. Output generation: the summary, sentence scores, and ROUGE results.

Run "python main.py" to summarize the sample dataset and save the charts.
"""

import argparse
import json
import sys
from pathlib import Path

from summarizer import DEFAULT_SENTENCE_COUNT, TEAM
from summarizer.dataset import find_article, load_articles
from summarizer.evaluate import average_scores, evaluate_summary
from summarizer.extractive import explain_first_sentence, summarize
from summarizer.visualize import save_charts

ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"
EXAMPLE_IDS = ("A01", "A03")


def build_results(articles: list, sentence_count: int) -> dict:
    """Summarize every article with both methods and score the output."""
    rows = []
    for article in articles:
        tfidf = summarize(article["article"], sentence_count, "tfidf")
        frequency = summarize(article["article"], sentence_count, "frequency")
        rouge = {
            "tfidf": evaluate_summary(tfidf["summary"], article["reference_summary"]),
            "frequency": evaluate_summary(frequency["summary"], article["reference_summary"]),
        }
        rows.append(
            {
                "id": article["id"],
                "title": article["title"],
                "category": article["category"],
                "article": article["article"],
                "reference_summary": article["reference_summary"],
                "tfidf": tfidf,
                "frequency": frequency,
                "rouge": rouge,
            }
        )

    by_id = {row["id"]: row for row in rows}
    examples = [by_id[article_id] for article_id in EXAMPLE_IDS if article_id in by_id]
    if not examples:
        examples = rows[:2]

    return {
        "sentence_count": sentence_count,
        "team": [{"name": name, "roll": roll} for name, roll in TEAM],
        "preprocess_example": explain_first_sentence(examples[0]["article"]),
        "examples": examples,
        "articles": rows,
        "averages": {
            "tfidf": average_scores(rows, "tfidf"),
            "frequency": average_scores(rows, "frequency"),
        },
    }


def format_report(results: dict) -> str:
    """Build the text report printed in the terminal and saved to disk."""
    lines = [
        "Text Summarization",
        "Natural Language Processing",
        "Ali Mehdi (134) and Abdullah Iqbal (216)",
        "",
        f"Summary length: {results['sentence_count']} sentences",
        "",
        "PREPROCESSING EXAMPLE",
        _format_preprocess(results["preprocess_example"]),
        "",
    ]
    for example in results["examples"]:
        lines.append(_format_article(example))
        lines.append("")
    lines.append("EVALUATION ON THE FULL DATASET")
    lines.append(_format_table(results))
    lines.append("")
    lines.append(_format_averages(results["averages"]))
    lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def save_outputs(results: dict, report: str) -> None:
    """Write the report, the JSON results, and the chart images."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    results["charts"] = save_charts(results, OUTPUT_DIR / "figures")
    (OUTPUT_DIR / "demo_output.txt").write_text(report, encoding="utf-8")
    (OUTPUT_DIR / "results.json").write_text(
        json.dumps(results, indent=2),
        encoding="utf-8",
    )


def read_user_text() -> str:
    """Read an article from the keyboard. A blank line ends the input."""
    print("Paste the article, then press Enter on an empty line.")
    lines = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)
    return " ".join(lines)


def format_single(text: str, sentence_count: int, method: str) -> str:
    """Format preprocessing and the summary for one piece of text."""
    lines = ["PREPROCESSING OF THE FIRST SENTENCE", _format_preprocess(explain_first_sentence(text)), ""]
    methods = ("tfidf", "frequency") if method == "both" else (method,)
    for chosen in methods:
        result = summarize(text, sentence_count, chosen)
        lines.append(_format_result(chosen, result))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Summarize English text by selecting the most informative sentences."
    )
    parser.add_argument("--text", help="Article text to summarize.")
    parser.add_argument("--file", help="Path to a plain-text article.")
    parser.add_argument("--id", dest="article_id", help="Id of an article in the dataset, such as A01.")
    parser.add_argument("--dataset", help="Optional JSON or CSV dataset path.")
    parser.add_argument("--sentences", type=int, default=DEFAULT_SENTENCE_COUNT, help="Sentences to keep.")
    parser.add_argument(
        "--method",
        choices=("tfidf", "frequency", "both"),
        default="both",
        help="Ranking method. The dataset demo always runs both.",
    )
    parser.add_argument("--interactive", action="store_true", help="Type an article in the terminal.")
    parser.add_argument("--evaluate", action="store_true", help="Print only the evaluation table.")
    args = parser.parse_args()

    try:
        report = _dispatch(args)
    except (ValueError, FileNotFoundError, KeyError, OSError) as error:
        print(f"Error: {error}")
        sys.exit(1)

    print(report, end="")


def _dispatch(args) -> str:
    # Input handling. Exactly one custom source is allowed; otherwise the dataset demo runs.
    sources = [bool(args.text), bool(args.file), bool(args.article_id), args.interactive]
    if sum(sources) > 1:
        raise ValueError("Use only one of --text, --file, --id, or --interactive.")

    if args.interactive:
        text = read_user_text()
        return format_single(text, args.sentences, args.method)
    if args.text:
        return format_single(args.text, args.sentences, args.method)
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
        return format_single(text, args.sentences, args.method)

    articles = load_articles(args.dataset)
    if args.article_id:
        article = find_article(articles, args.article_id)
        report = format_single(article["article"], args.sentences, args.method)
        report += f"\nReference summary:\n{article['reference_summary']}\n"
        return report

    results = build_results(articles, args.sentences)
    report = format_report(results)
    if args.evaluate:
        report = "EVALUATION ON THE FULL DATASET\n" + _format_table(results) + "\n\n"
        report += _format_averages(results["averages"]) + "\n"
    save_outputs(results, report)
    report += f"\nSaved results to {OUTPUT_DIR}\n"
    return report


def _format_preprocess(trace: dict) -> str:
    return "\n".join(
        [
            f"Sentence: {trace['sentence']}",
            f"Tokens: {', '.join(trace['tokens'])}",
            f"After stopword removal: {', '.join(trace['without_stopwords'])}",
            f"Lemmas: {', '.join(trace['lemmas'])}",
            f"Stems: {', '.join(trace['stems'])}",
        ]
    )


def _format_article(article: dict) -> str:
    selected = ", ".join(str(index + 1) for index in article["tfidf"]["selected_indices"])
    frequency_selected = ", ".join(
        str(index + 1) for index in article["frequency"]["selected_indices"]
    )
    tfidf = article["tfidf"]
    lines = [
        f"ARTICLE {article['id']}: {article['title']} [{article['category']}]",
        f"TF-IDF selected sentences: {selected}",
        f"Frequency selected sentences: {frequency_selected}",
        (
            f"Words kept by TF-IDF: {tfidf['summary_word_count']} of "
            f"{tfidf['original_word_count']} ({tfidf['retained_ratio'] * 100:.1f}%)"
        ),
        "",
        "TF-IDF summary:",
        article["tfidf"]["summary"],
        "",
        "Frequency summary:",
        article["frequency"]["summary"],
        "",
        "Reference summary:",
        article["reference_summary"],
        (
            f"ROUGE-1 F1: TF-IDF {article['rouge']['tfidf']['rouge1']['f1']:.3f}, "
            f"frequency {article['rouge']['frequency']['rouge1']['f1']:.3f}"
        ),
    ]
    return "\n".join(lines)


def _format_result(method: str, result: dict) -> str:
    selected = ", ".join(str(index + 1) for index in result["selected_indices"])
    score_text = ", ".join(
        f"{index + 1}:{score:.3f}" for index, score in enumerate(result["scores"])
    )
    return "\n".join(
        [
            f"METHOD: {method}",
            f"Selected sentences: {selected}",
            f"Sentence scores: {score_text}",
            (
                f"Words: {result['original_word_count']} reduced to "
                f"{result['summary_word_count']} ({result['retained_ratio'] * 100:.1f}% retained)"
            ),
            "",
            "Summary:",
            result["summary"],
        ]
    )


def _format_table(results: dict) -> str:
    header = f"{'ID':<6}{'TF-IDF R1':>12}{'TF-IDF R2':>12}{'TF-IDF RL':>12}{'Freq R1':>10}{'Freq R2':>10}{'Freq RL':>10}"
    lines = [header, "-" * len(header)]
    for article in results["articles"]:
        tfidf = article["rouge"]["tfidf"]
        frequency = article["rouge"]["frequency"]
        lines.append(
            f"{article['id']:<6}"
            f"{tfidf['rouge1']['f1']:>12.3f}"
            f"{tfidf['rouge2']['f1']:>12.3f}"
            f"{tfidf['rougeL']['f1']:>12.3f}"
            f"{frequency['rouge1']['f1']:>10.3f}"
            f"{frequency['rouge2']['f1']:>10.3f}"
            f"{frequency['rougeL']['f1']:>10.3f}"
        )
    return "\n".join(lines)


def _format_averages(averages: dict) -> str:
    lines = ["Average F1"]
    for method in ("tfidf", "frequency"):
        scores = averages[method]
        lines.append(
            f"{method:<12} ROUGE-1 {scores['rouge1']['f1']:.3f}   "
            f"ROUGE-2 {scores['rouge2']['f1']:.3f}   "
            f"ROUGE-L {scores['rougeL']['f1']:.3f}"
        )
    return "\n".join(lines)


if __name__ == "__main__":
    main()
