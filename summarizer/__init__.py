"""Extractive text summarization for the NLP course project."""

PROJECT_TITLE = "Text Summarization"
COURSE_NAME = "Natural Language Processing"
INSTRUCTOR = "Ma'am Mahnoor"
SUBMISSION_DATE = "5 December 2026"
TEAM = (
    ("Ali Mehdi", "134"),
    ("Abdullah Iqbal", "216"),
)

# Most of the score comes from how close a sentence is to the article's
# overall TF-IDF topic. A small bonus keeps the news lead sentence in play.
TFIDF_WEIGHT = 0.85
POSITION_WEIGHT = 0.15
DEFAULT_SENTENCE_COUNT = 2
