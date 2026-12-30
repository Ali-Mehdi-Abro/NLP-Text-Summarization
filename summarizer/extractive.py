"""Extractive summarization.

An extractive summary is built by selecting original sentences.
Two ranking methods are included:

* tfidf: score lemmas by cosine similarity to the article's TF-IDF centroid,
  then add a small lead-sentence bonus.
* frequency: score stems with normalized word frequency.

Selected sentences are put back in their original order so the
summary still reads from start to finish.
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from summarizer import DEFAULT_SENTENCE_COUNT, POSITION_WEIGHT, TFIDF_WEIGHT
from summarizer.preprocess import content_tokens, preprocess_sentence, split_sentences, word_count

METHODS = ("tfidf", "frequency")


def summarize(text: str, sentence_count: int = DEFAULT_SENTENCE_COUNT, method: str = "tfidf") -> dict:
    """Summarize text by ranking its sentences and keeping the best ones."""
    if method not in METHODS:
        raise ValueError(f"method must be one of: {', '.join(METHODS)}")
    if sentence_count < 1:
        raise ValueError("sentence_count must be at least 1.")

    # Input handling: reject blank text and normalize whitespace inside split_sentences.
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("Input text is empty.")

    keep = min(sentence_count, len(sentences))
    token_form = "lemmas" if method == "tfidf" else "stems"
    token_lists = [content_tokens(sentence, token_form) for sentence in sentences]

    if method == "tfidf":
        scores = _tfidf_scores(token_lists, len(sentences))
    else:
        scores = _frequency_scores(token_lists)

    selected = _select_indices(scores, keep)
    summary_sentences = [sentences[index] for index in selected]
    summary = " ".join(summary_sentences)
    original_words = word_count(" ".join(sentences))
    summary_words = word_count(summary)

    return {
        "method": method,
        "summary": summary,
        "sentences": sentences,
        "selected_indices": selected,
        "selected_sentences": summary_sentences,
        "scores": [round(float(score), 4) for score in scores],
        "original_sentence_count": len(sentences),
        "summary_sentence_count": len(summary_sentences),
        "original_word_count": original_words,
        "summary_word_count": summary_words,
        "retained_ratio": round(summary_words / original_words, 4) if original_words else 0.0,
    }


def explain_first_sentence(text: str) -> dict:
    """Return every preprocessing stage for the first sentence."""
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("Input text is empty.")
    return preprocess_sentence(sentences[0])


def _tfidf_scores(token_lists: list, sentence_total: int) -> list:
    """Score each sentence by its similarity to the whole article.

    TF-IDF turns every sentence into a weighted word vector. The centroid
    is the average of those vectors, so it represents the article topic.
    A sentence close to that centroid repeats the main ideas. A small
    position bonus favors earlier sentences, which usually carry the lead.
    """
    usable = [index for index, tokens in enumerate(token_lists) if tokens]
    similarities = np.zeros(sentence_total, dtype=float)
    if usable:
        documents = [" ".join(token_lists[index]) for index in usable]
        matrix = TfidfVectorizer().fit_transform(documents)
        centroid = np.asarray(matrix.mean(axis=0)).reshape(1, -1)
        usable_scores = cosine_similarity(matrix, centroid).ravel()
        for index, score in zip(usable, usable_scores):
            similarities[index] = float(score)

    peak = float(similarities.max()) if sentence_total else 0.0
    normalized = similarities / peak if peak > 0 else similarities
    if sentence_total == 1:
        position = np.asarray([1.0])
    else:
        position = np.asarray(
            [1.0 - (index / (sentence_total - 1)) for index in range(sentence_total)]
        )
    combined = (TFIDF_WEIGHT * normalized) + (POSITION_WEIGHT * position)
    return combined.tolist()


def _frequency_scores(token_lists: list) -> list:
    """Score each sentence by the average normalized frequency of its stems.

    This is the baseline. A word that appears often in the article
    contributes more, and dividing by sentence length stops a long
    sentence from winning only because it has more words.
    """
    counts = {}
    for tokens in token_lists:
        for token in tokens:
            counts[token] = counts.get(token, 0) + 1
    if not counts:
        return [0.0] * len(token_lists)

    max_frequency = max(counts.values())
    scores = []
    for tokens in token_lists:
        if not tokens:
            scores.append(0.0)
            continue
        total = sum(counts[token] / max_frequency for token in tokens)
        scores.append(total / len(tokens))
    return scores


def _select_indices(scores: list, keep: int) -> list:
    """Pick the highest scoring sentences and restore reading order."""
    ranked = sorted(range(len(scores)), key=lambda index: (-scores[index], index))
    return sorted(ranked[:keep])
