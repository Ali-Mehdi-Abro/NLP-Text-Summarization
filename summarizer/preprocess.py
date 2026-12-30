"""Preprocessing steps used before a summary is scored.

The pipeline is:
    sentence tokenization, word tokenization, lowercasing,
    stopword removal, lemmatization, and stemming.
Lemmas are used by the TF-IDF summarizer. Stems are used by the
word-frequency baseline. Both views are produced for every sentence
so each technique is part of the working system.
"""

import re
import string

import nltk
from nltk import pos_tag
from nltk.corpus import stopwords, wordnet
from nltk.stem import PorterStemmer
from nltk.tokenize import sent_tokenize, word_tokenize

_READY = False
_STOPWORDS = None
_STEMMER = PorterStemmer()

def _needs_download(check) -> bool:
    try:
        check()
    except LookupError:
        return True
    return False


def ensure_nltk_data() -> None:
    """Download any missing NLTK resource once, and skip resources already present.

    Packages are checked by using them. Looking up the name punkt_tab
    through nltk.data.find is avoided, because this NLTK release rewrites
    that name into a path that does not exist.
    """
    global _READY
    if _READY:
        return

    checks = (
        ("punkt", lambda: sent_tokenize("Hello world. This is a test.")),
        ("stopwords", lambda: stopwords.words("english")),
        ("wordnet", lambda: wordnet.synsets("test")),
        ("omw-1.4", lambda: wordnet.synsets("test")),
        ("averaged_perceptron_tagger", lambda: pos_tag(["running"])),
    )
    for package, check in checks:
        if _needs_download(check):
            try:
                nltk.download(package, quiet=True)
            except Exception:
                continue
    _READY = True


def get_stopwords() -> set:
    """Return the English stopword list provided by NLTK."""
    global _STOPWORDS
    if _STOPWORDS is None:
        ensure_nltk_data()
        _STOPWORDS = set(stopwords.words("english"))
    return _STOPWORDS


def _lemmatize(token: str, tag: str) -> str:
    """Return the WordNet lemma closest to the original word.

    NLTK's lemmatizer returns the shortest candidate. That choice turns
    "coding" into "cod" and "installed" into "instal". The longest
    candidate avoids those cuts and is still a real lemma.
    """
    lemmas = wordnet._morphy(token, _wordnet_pos(tag))
    if not lemmas:
        return token
    return max(lemmas, key=len)


def _wordnet_pos(tag: str) -> str:
    """Map a Penn Treebank tag to the matching WordNet POS."""
    if tag.startswith("J"):
        return wordnet.ADJ
    if tag.startswith("V"):
        return wordnet.VERB
    if tag.startswith("N"):
        return wordnet.NOUN
    if tag.startswith("R"):
        return wordnet.ADV
    return wordnet.NOUN


def split_sentences(text: str) -> list:
    """Split raw text into sentences and drop empty pieces."""
    ensure_nltk_data()
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    return [sentence.strip() for sentence in sent_tokenize(cleaned) if sentence.strip()]


def word_count(text: str) -> int:
    """Count alphanumeric word tokens in text."""
    ensure_nltk_data()
    return sum(1 for token in word_tokenize(text) if any(char.isalnum() for char in token))


def preprocess_sentence(sentence: str) -> dict:
    """Run one sentence through every required preprocessing step.

    The returned dictionary keeps each stage so the demo can show
    how the sentence changes before scoring.
    """
    ensure_nltk_data()
    raw_tokens = [
        token for token in word_tokenize(sentence) if any(char.isalnum() for char in token)
    ]
    try:
        tagged = pos_tag(raw_tokens)
    except LookupError:
        tagged = [(token, "NN") for token in raw_tokens]

    stops = get_stopwords()
    content = []
    for token, tag in tagged:
        lowered = token.lower()
        if lowered in stops or lowered in string.punctuation:
            continue
        content.append((lowered, tag))

    lemmas = [_lemmatize(token, tag) for token, tag in content]
    stems = [_STEMMER.stem(token) for token, _tag in content]
    return {
        "sentence": sentence,
        "tokens": raw_tokens,
        "without_stopwords": [token for token, _tag in content],
        "lemmas": lemmas,
        "stems": stems,
    }


def content_tokens(sentence: str, form: str) -> list:
    """Return lemmas or stems for one sentence.

    form must be "lemmas" or "stems".
    """
    prepared = preprocess_sentence(sentence)
    if form not in ("lemmas", "stems"):
        raise ValueError("form must be 'lemmas' or 'stems'.")
    return prepared[form]
