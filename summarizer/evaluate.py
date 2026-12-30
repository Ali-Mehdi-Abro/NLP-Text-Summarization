"""ROUGE overlap between a system summary and a reference summary.

ROUGE-1 counts shared unigrams, ROUGE-2 counts shared bigrams, and
ROUGE-L uses the longest common subsequence. The reported figure is
the F1 score, which balances precision and recall. Stopwords are kept
here, because standard ROUGE compares the full wording of the summary.
"""

from collections import Counter

from summarizer.preprocess import ensure_nltk_data
from nltk.tokenize import word_tokenize


def rouge_tokens(text: str) -> list:
    """Lowercase alphanumeric tokens for ROUGE overlap."""
    ensure_nltk_data()
    tokens = []
    for token in word_tokenize(text.lower()):
        if any(char.isalnum() for char in token):
            tokens.append(token)
    return tokens


def evaluate_summary(candidate: str, reference: str) -> dict:
    """Return ROUGE-1, ROUGE-2, and ROUGE-L precision, recall, and F1."""
    candidate_tokens = rouge_tokens(candidate)
    reference_tokens = rouge_tokens(reference)
    return {
        "rouge1": _rouge_n(candidate_tokens, reference_tokens, 1),
        "rouge2": _rouge_n(candidate_tokens, reference_tokens, 2),
        "rougeL": _rouge_l(candidate_tokens, reference_tokens),
    }


def average_scores(rows: list, method: str) -> dict:
    """Macro-average ROUGE F1, precision, and recall over articles."""
    metrics = ("rouge1", "rouge2", "rougeL")
    parts = ("precision", "recall", "f1")
    totals = {metric: {part: 0.0 for part in parts} for metric in metrics}
    if not rows:
        return totals
    for row in rows:
        scores = row["rouge"][method]
        for metric in metrics:
            for part in parts:
                totals[metric][part] += scores[metric][part]
    count = float(len(rows))
    return {
        metric: {part: round(value / count, 4) for part, value in scores.items()}
        for metric, scores in totals.items()
    }


def _ngrams(tokens: list, size: int) -> Counter:
    if len(tokens) < size:
        return Counter()
    return Counter(tuple(tokens[index : index + size]) for index in range(len(tokens) - size + 1))


def _f1(precision: float, recall: float) -> float:
    if precision + recall == 0:
        return 0.0
    return 2 * precision * recall / (precision + recall)


def _pack(overlap: float, candidate_size: int, reference_size: int) -> dict:
    precision = overlap / candidate_size if candidate_size else 0.0
    recall = overlap / reference_size if reference_size else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(_f1(precision, recall), 4),
    }


def _rouge_n(candidate: list, reference: list, size: int) -> dict:
    candidate_counts = _ngrams(candidate, size)
    reference_counts = _ngrams(reference, size)
    overlap = 0
    for gram, count in candidate_counts.items():
        overlap += min(count, reference_counts.get(gram, 0))
    return _pack(overlap, sum(candidate_counts.values()), sum(reference_counts.values()))


def _rouge_l(candidate: list, reference: list) -> dict:
    return _pack(_lcs_length(candidate, reference), len(candidate), len(reference))


def _lcs_length(left: list, right: list) -> int:
    """Length of the longest common subsequence, using one row of memory."""
    previous = [0] * (len(right) + 1)
    for left_token in left:
        current = [0]
        for index, right_token in enumerate(right, start=1):
            if left_token == right_token:
                current.append(previous[index - 1] + 1)
            else:
                current.append(max(previous[index], current[-1]))
        previous = current
    return previous[-1]
