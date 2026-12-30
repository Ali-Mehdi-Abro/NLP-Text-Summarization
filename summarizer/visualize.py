"""Save the charts that are embedded in the presentation."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAVY = "#1F4E79"
STEEL = "#5B7C99"
TEAL = "#2A9D8F"
LIGHT = "#D9E2EC"


def save_charts(results: dict, figure_dir: Path) -> dict:
    """Write result charts and return their file paths."""
    figure_dir.mkdir(parents=True, exist_ok=True)
    return {
        "sentence_scores": str(_sentence_chart(results, figure_dir / "sentence_scores.png")),
        "rouge_comparison": str(_average_chart(results, figure_dir / "rouge_comparison.png")),
        "rouge_by_article": str(_article_chart(results, figure_dir / "rouge_by_article.png")),
    }


def _sentence_chart(results: dict, path: Path) -> Path:
    example = results["examples"][0]
    scores = example["tfidf"]["scores"]
    selected = set(example["tfidf"]["selected_indices"])
    labels = [str(index + 1) for index in range(len(scores))]
    colors = [TEAL if index in selected else LIGHT for index in range(len(scores))]

    fig, axis = plt.subplots(figsize=(10.2, 4.8))
    axis.bar(labels, scores, color=colors, edgecolor=NAVY, linewidth=0.6)
    axis.set_title(
        f"TF-IDF sentence scores for {example['id']}: {example['title']}",
        fontsize=13,
        color=NAVY,
        pad=12,
    )
    axis.set_xlabel("Sentence number in the article")
    axis.set_ylabel("Combined score")
    axis.set_ylim(0, max(scores + [1]) * 1.12)
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.tick_params(colors="#334E68")
    fig.text(
        0.01,
        0.01,
        "Highlighted bars are the sentences copied into the summary.",
        fontsize=9,
        color="#52606D",
    )
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def _average_chart(results: dict, path: Path) -> Path:
    metrics = ["rouge1", "rouge2", "rougeL"]
    labels = ["ROUGE-1", "ROUGE-2", "ROUGE-L"]
    tfidf = [results["averages"]["tfidf"][metric]["f1"] * 100 for metric in metrics]
    frequency = [results["averages"]["frequency"][metric]["f1"] * 100 for metric in metrics]
    positions = range(len(labels))
    width = 0.36

    fig, axis = plt.subplots(figsize=(8.8, 4.8))
    axis.bar([item - width / 2 for item in positions], tfidf, width, label="TF-IDF", color=NAVY)
    axis.bar(
        [item + width / 2 for item in positions],
        frequency,
        width,
        label="Word frequency",
        color=STEEL,
    )
    axis.set_xticks(list(positions), labels)
    axis.set_ylabel("Average F1 (%)")
    axis.set_title("Average overlap with the reference summaries", fontsize=13, color=NAVY, pad=12)
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.legend(frameon=False)
    axis.set_ylim(0, max(tfidf + frequency + [1]) * 1.25)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def _article_chart(results: dict, path: Path) -> Path:
    ids = [article["id"] for article in results["articles"]]
    tfidf = [article["rouge"]["tfidf"]["rouge1"]["f1"] * 100 for article in results["articles"]]
    frequency = [
        article["rouge"]["frequency"]["rouge1"]["f1"] * 100 for article in results["articles"]
    ]
    positions = range(len(ids))
    width = 0.38

    fig, axis = plt.subplots(figsize=(10.4, 4.8))
    axis.bar([item - width / 2 for item in positions], tfidf, width, label="TF-IDF", color=NAVY)
    axis.bar(
        [item + width / 2 for item in positions],
        frequency,
        width,
        label="Word frequency",
        color=STEEL,
    )
    axis.set_xticks(list(positions), ids)
    axis.set_ylabel("ROUGE-1 F1 (%)")
    axis.set_title("ROUGE-1 by article", fontsize=13, color=NAVY, pad=12)
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.legend(frameon=False)
    axis.set_ylim(0, max(tfidf + frequency + [1]) * 1.25)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path
