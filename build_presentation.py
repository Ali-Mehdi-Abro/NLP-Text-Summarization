"""Build the course presentation from the saved summarizer results."""

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

from summarizer import COURSE_NAME, INSTRUCTOR, PROJECT_TITLE, SUBMISSION_DATE, TEAM

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "outputs" / "results.json"
OUTPUT_PATH = ROOT / "Text_Summarization_Ali_Mehdi_Abdullah_Iqbal.pptx"

NAVY = RGBColor(0x0F, 0x2C, 0x59)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
TEAL = RGBColor(0x1F, 0x6F, 0x64)
GOLD = RGBColor(0xC4, 0xA3, 0x5A)
PAPER = RGBColor(0xF8, 0xF6, 0xF3)
CARD = RGBColor(0xE8, 0xEE, 0xF4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1C, 0x28, 0x33)
MUTED = RGBColor(0x5C, 0x6B, 0x7A)

SLIDE_W = 13.333
SLIDE_H = 7.5


def build() -> Path:
    results = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    prs.core_properties.title = PROJECT_TITLE
    prs.core_properties.author = "; ".join(f"{name} ({roll})" for name, roll in TEAM)
    prs.core_properties.subject = COURSE_NAME
    prs.core_properties.category = "Course project"

    slides = [
        lambda p: title_slide(p),
        lambda p: contents_slide(p),
        lambda p: introduction_slide(p),
        lambda p: problem_slide(p),
        lambda p: objectives_slide(p),
        lambda p: dataset_slide(p, results),
        lambda p: method_steps_slide(p),
        lambda p: method_score_slide(p),
        lambda p: implementation_slide(p),
        lambda p: preprocess_slide(p, results),
        lambda p: example_slide(p, results, "A01"),
        lambda p: example_slide(p, results, "A03"),
        lambda p: average_slide(p, results),
        lambda p: sentence_slide(p, results),
        lambda p: comparison_slide(p, results),
        lambda p: reading_slide(p, results),
        lambda p: references_slide(p),
    ]
    for make in slides:
        make(prs)

    prs.save(OUTPUT_PATH)
    return OUTPUT_PATH


def title_slide(prs: Presentation) -> None:
    slide = blank(prs)
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, NAVY)
    rect(slide, 0, 0, 0.18, SLIDE_H, GOLD)
    text(slide, COURSE_NAME.upper(), 0.75, 0.42, 10, 0.32, 14, True, GOLD)
    text(slide, PROJECT_TITLE, 0.72, 1.15, 11, 0.9, 48, True, WHITE)
    text(
        slide,
        "Extractive summarization of English news articles",
        0.75,
        2.15,
        10,
        0.4,
        20,
        False,
        RGBColor(0xD6, 0xE0, 0xEA),
    )
    rect(slide, 0.75, 2.75, 2.4, 0.045, GOLD)

    text(slide, f"Instructor:  {INSTRUCTOR}", 0.75, 3.15, 6, 0.35, 18, False, WHITE)
    text(slide, f"Submission date:  {SUBMISSION_DATE}", 0.75, 3.55, 6, 0.35, 18, False, WHITE)

    card_y = 4.35
    for index, (name, roll) in enumerate(TEAM):
        x = 0.75 + index * 6.2
        rect(slide, x, card_y, 5.9, 1.2, RGBColor(0x18, 0x3A, 0x68))
        text(slide, name, x + 0.3, card_y + 0.18, 5.3, 0.42, 24, True, WHITE)
        text(slide, f"Roll No. {roll}", x + 0.3, card_y + 0.66, 5.3, 0.32, 16, False, GOLD)

    rect(slide, 0, 7.15, SLIDE_W, 0.35, RGBColor(0x0A, 0x1F, 0x40))
    text(
        slide,
        "Group project  ·  Two members  ·  Python implementation and presentation",
        0.75,
        7.15,
        11,
        0.35,
        12,
        False,
        RGBColor(0xD6, 0xE0, 0xEA),
        anchor="ctr",
    )


def contents_slide(prs: Presentation) -> None:
    slide = content(prs, "Contents")
    items = [
        ("02", "Introduction", "NLP and why summarization matters"),
        ("03", "Problem Statement", "The reading problem this system addresses"),
        ("04", "Objectives", "What the finished program should do"),
        ("05", "Dataset", "The news articles and reference summaries"),
        ("06", "Methodology", "Preprocessing and sentence ranking"),
        ("07", "Implementation", "Libraries, files, and how to run"),
        ("08", "Results", "Example summaries, charts, and ROUGE scores"),
        ("09", "References", "Sources for the methods and the tools"),
    ]
    for index, (number, title, detail) in enumerate(items):
        column = index // 4
        row = index % 4
        x = 0.55 + column * 6.35
        y = 1.45 + row * 1.25
        rect(slide, x, y, 5.95, 1.05, CARD)
        rect(slide, x, y, 0.1, 1.05, TEAL if column == 0 else NAVY)
        text(slide, number, x + 0.3, y + 0.14, 1.1, 0.4, 20, True, TEAL)
        text(slide, title, x + 1.45, y + 0.12, 4.2, 0.38, 20, True, NAVY)
        text(slide, detail, x + 1.45, y + 0.52, 4.2, 0.38, 13, False, MUTED)


def introduction_slide(prs: Presentation) -> None:
    slide = content(prs, "2.  Introduction")
    bullets(
        slide,
        [
            "Natural language processing is the part of computing that reads, organizes, and measures human language.",
            "The usual first steps are splitting text into sentences and words, removing very common words, and reducing each word to a base form.",
            "Text summarization produces a short version of a document that still carries the main facts.",
            "Newsrooms, offices, and students use summaries to scan a long article before deciding what to read in full.",
            "This project builds an extractive summarizer. It scores the original sentences and keeps the ones that best represent the article.",
        ],
        0.6,
        1.4,
        12.1,
        5.4,
        size=20,
        space=14,
    )


def problem_slide(prs: Presentation) -> None:
    slide = content(prs, "3.  Problem Statement")
    bullets(
        slide,
        [
            "A reader often needs the main fact of a news article, while the full text also contains background, quotes, and smaller details.",
            "The summary has to stay faithful to the source, use clear language, and be short enough to read in a few seconds.",
            "Choosing those sentences by hand does not scale once a person has many articles to scan.",
            "The practical difficulty is to rank sentences with methods a student can explain: word counts, TF-IDF, and sentence position.",
            "The result also needs a visible score against a human reference, so the quality of the summary can be discussed.",
        ],
        0.6,
        1.4,
        12.1,
        5.4,
        size=20,
        space=14,
    )


def objectives_slide(prs: Presentation) -> None:
    slide = content(prs, "4.  Objectives")
    objectives = [
        ("01", "Input", "Read an article from the dataset, a text file, the keyboard, or the project window."),
        ("02", "Preprocessing", "Tokenize text, remove stopwords, lemmatize words, and stem words."),
        ("03", "Ranking", "Score sentences with TF-IDF and with a word-frequency baseline."),
        ("04", "Summary", "Keep the top sentences in their original order and report the compression."),
        ("05", "Evaluation", "Measure overlap with each reference summary using ROUGE-1, ROUGE-2, and ROUGE-L."),
    ]
    for index, (number, title, detail) in enumerate(objectives):
        y = 1.35 + index * 1.05
        rect(slide, 0.55, y, 12.2, 0.92, CARD)
        text(slide, number, 0.75, y + 0.22, 0.8, 0.45, 20, True, TEAL, anchor="ctr")
        text(slide, title, 1.7, y + 0.1, 2.3, 0.7, 20, True, NAVY, anchor="ctr")
        text(slide, detail, 4.15, y + 0.16, 8.3, 0.6, 16, False, INK, anchor="ctr")


def dataset_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "5.  Dataset")
    articles = results["articles"]
    word_counts = [article["tfidf"]["original_word_count"] for article in articles]
    sentence_counts = [article["tfidf"]["original_sentence_count"] for article in articles]
    categories = sorted({article["category"] for article in articles})
    stats = [
        (str(len(articles)), "English news articles"),
        (f"{min(word_counts)}–{max(word_counts)}", "Words in each article"),
        (f"{min(sentence_counts)}–{max(sentence_counts)}", "Sentences in each article"),
        ("2", "Sentences in each reference"),
    ]
    for index, (value, label) in enumerate(stats):
        x = 0.55 + index * 3.15
        rect(slide, x, 1.35, 2.98, 1.35, NAVY if index % 2 == 0 else TEAL)
        text(slide, value, x + 0.15, 1.48, 2.68, 0.55, 26, True, WHITE, PP_ALIGN.CENTER)
        text(slide, label, x + 0.15, 2.08, 2.68, 0.4, 13, False, WHITE, PP_ALIGN.CENTER)

    bullets(
        slide,
        [
            "Each record stores an id, a title, a category, the article, and a reference summary written in two sentences.",
            "Categories covered: " + ", ".join(categories) + ".",
            "The file is data/articles.json. The loader also accepts a CSV with columns for the article and the summary, so a larger public file can replace this set.",
            "data/custom_article.txt is a separate article used to test file input outside the scored dataset.",
            "The corpus was written for this course project and follows the article-plus-reference format used in summarization research.",
        ],
        0.6,
        2.95,
        12.1,
        3.9,
        size=16,
        space=8,
    )


def method_steps_slide(prs: Presentation) -> None:
    slide = content(prs, "6.  Methodology")
    text(slide, "Every article passes through the same six steps.", 0.6, 1.25, 10, 0.35, 16, False, MUTED)
    steps = [
        ("1", "Input", "Load the article and collapse extra whitespace."),
        ("2", "Sentences", "Split the article with NLTK sentence tokenization."),
        ("3", "Words", "Tokenize, lowercase, and drop punctuation."),
        ("4", "Stopwords", "Remove common English words such as the, of, and to."),
        ("5", "Base form", "Lemmatize for TF-IDF. Stem with the Porter stemmer for the frequency baseline."),
        ("6", "Summary", "Rank sentences, keep the top two, and restore their original order."),
    ]
    for index, (number, title, detail) in enumerate(steps):
        column = index % 3
        row = index // 3
        x = 0.55 + column * 4.2
        y = 1.85 + row * 2.35
        rect(slide, x, y, 3.95, 2.1, CARD)
        oval = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.22), Inches(y + 0.22), Inches(0.48), Inches(0.48))
        oval.fill.solid()
        oval.fill.fore_color.rgb = NAVY
        oval.line.fill.background()
        text(slide, number, x + 0.22, y + 0.28, 0.48, 0.38, 16, True, WHITE, PP_ALIGN.CENTER)
        text(slide, title, x + 0.85, y + 0.28, 2.8, 0.4, 18, True, NAVY)
        text(slide, detail, x + 0.25, y + 0.9, 3.45, 0.95, 15, False, INK)


def method_score_slide(prs: Presentation) -> None:
    slide = content(prs, "6.  Methodology")
    text(slide, "Two ranking methods run on the same preprocessed sentences.", 0.6, 1.22, 12, 0.32, 16, False, MUTED)

    rect(slide, 0.5, 1.7, 6.05, 3.55, CARD)
    rect(slide, 6.75, 1.7, 6.05, 3.55, CARD)
    text(slide, "TF-IDF method", 0.75, 1.85, 5.5, 0.4, 22, True, NAVY)
    text(slide, "Word-frequency baseline", 7.0, 1.85, 5.5, 0.4, 22, True, NAVY)
    bullets(
        slide,
        [
            "Each sentence becomes a TF-IDF vector of its lemmas.",
            "The centroid is the average of those vectors and stands for the topic of the article.",
            "A sentence scores higher when its cosine similarity to the centroid is higher.",
            "A small position bonus favors the opening sentences of a news article.",
        ],
        0.75,
        2.4,
        5.55,
        2.6,
        size=15,
        space=8,
    )
    bullets(
        slide,
        [
            "Count each stem across the whole article.",
            "Divide every count by the count of the most frequent stem.",
            "The sentence score is the average of those values.",
            "Dividing by sentence length keeps a long sentence from winning only because it has more words.",
        ],
        7.0,
        2.4,
        5.55,
        2.6,
        size=15,
        space=8,
    )
    rect(slide, 0.5, 5.45, 12.3, 1.4, NAVY)
    text(slide, "TF-IDF score  =  0.85 × cosine similarity  +  0.15 × position", 0.75, 5.6, 11.8, 0.45, 20, True, WHITE)
    text(
        slide,
        "Position is 1.0 for the first sentence and 0.0 for the last sentence. The top two sentences are then printed in reading order.",
        0.75,
        6.15,
        11.8,
        0.5,
        15,
        False,
        RGBColor(0xD6, 0xE0, 0xEA),
    )


def implementation_slide(prs: Presentation) -> None:
    slide = content(prs, "7.  Implementation")
    blocks = [
        ("Language and libraries", "Python 3, NLTK, scikit-learn, matplotlib, and Streamlit."),
        ("Input", "main.py accepts the dataset, --file, --text, and --id. app.py opens the Streamlit page."),
        ("Processing", "preprocess.py prepares tokens. extractive.py ranks sentences. evaluate.py computes ROUGE."),
        ("Output", "The terminal prints the summary and scores. outputs/ stores the report, JSON, and charts."),
    ]
    for index, (title, detail) in enumerate(blocks):
        column = index % 2
        row = index // 2
        x = 0.5 + column * 6.4
        y = 1.35 + row * 1.7
        rect(slide, x, y, 6.15, 1.52, CARD)
        text(slide, title, x + 0.25, y + 0.16, 5.7, 0.4, 18, True, NAVY)
        text(slide, detail, x + 0.25, y + 0.64, 5.7, 0.7, 15, False, INK)

    rect(slide, 0.5, 4.9, 12.3, 1.9, NAVY)
    text(slide, "Run from the project folder", 0.75, 5.05, 8, 0.35, 16, True, GOLD)
    text(
        slide,
        "python main.py\npython main.py --file data/custom_article.txt --sentences 2\nstreamlit run app.py",
        0.75,
        5.45,
        11.5,
        1.15,
        16,
        False,
        WHITE,
    )


def preprocess_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "8.  Results")
    trace = results["preprocess_example"]
    text(slide, "Preprocessing of the first sentence in article A01", 0.55, 1.15, 12, 0.32, 16, False, MUTED)
    rows = [
        ("Sentence", trace["sentence"]),
        ("Tokens", ", ".join(trace["tokens"])),
        ("Stopwords removed", ", ".join(trace["without_stopwords"])),
        ("Lemmas  ·  used by TF-IDF", ", ".join(trace["lemmas"])),
        ("Stems  ·  used by frequency", ", ".join(trace["stems"])),
    ]
    for index, (label, value) in enumerate(rows):
        y = 1.55 + index * 1.02
        rect(slide, 0.5, y, 12.3, 0.94, CARD)
        text(slide, label, 0.7, y + 0.08, 12, 0.28, 12, True, TEAL)
        text(slide, value, 0.7, y + 0.36, 11.9, 0.5, 13, False, INK)


def example_slide(prs: Presentation, results: dict, article_id: str) -> None:
    article = _article(results, article_id)
    tfidf = article["tfidf"]
    slide = content(prs, "8.  Results")
    selected = _selected(tfidf["selected_indices"])
    text(
        slide,
        f"{article['id']}   {article['title']}",
        0.55,
        1.12,
        12.2,
        0.36,
        18,
        True,
        BLUE,
    )
    text(slide, "System summary", 0.55, 1.55, 6, 0.28, 13, True, TEAL)
    rect(slide, 0.5, 1.9, 12.3, 1.55, RGBColor(0xE5, 0xF3, 0xF1))
    text(slide, tfidf["summary"], 0.7, 2.02, 11.9, 1.3, 16, False, INK)

    text(slide, "Reference summary", 0.55, 3.55, 6, 0.28, 13, True, NAVY)
    rect(slide, 0.5, 3.9, 12.3, 1.35, CARD)
    text(slide, article["reference_summary"], 0.7, 4.02, 11.9, 1.1, 16, False, INK)

    chips = [
        ("Sentences kept", selected),
        ("Words", f"{tfidf['original_word_count']}  →  {tfidf['summary_word_count']}   ({tfidf['retained_ratio'] * 100:.1f}%)"),
        ("ROUGE-1 F1", f"{article['rouge']['tfidf']['rouge1']['f1']:.3f}"),
    ]
    for index, (label, value) in enumerate(chips):
        x = 0.5 + index * 4.2
        rect(slide, x, 5.45, 4.0, 0.95, NAVY)
        text(slide, label, x + 0.18, 5.52, 3.65, 0.28, 12, False, GOLD)
        text(slide, value, x + 0.18, 5.82, 3.65, 0.42, 16, True, WHITE)
    same = tfidf["selected_indices"] == article["frequency"]["selected_indices"]
    note = (
        "Both the TF-IDF method and the frequency baseline selected these sentences."
        if same
        else "The two methods selected different sentences on this article. The summary above is the TF-IDF result."
    )
    text(slide, note, 0.55, 6.5, 12.2, 0.4, 14, False, MUTED)


def average_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "8.  Results")
    text(slide, "Average overlap with the 10 reference summaries", 0.55, 1.15, 12, 0.32, 16, False, MUTED)
    labels = [("ROUGE-1", "rouge1"), ("ROUGE-2", "rouge2"), ("ROUGE-L", "rougeL")]
    for index, (label, key) in enumerate(labels):
        x = 0.5 + index * 4.2
        score = results["averages"]["tfidf"][key]["f1"]
        rect(slide, x, 1.6, 4.0, 1.15, NAVY if index != 1 else TEAL)
        text(slide, label, x + 0.2, 1.7, 3.6, 0.3, 14, False, GOLD)
        text(slide, f"{score:.3f}", x + 0.2, 2.02, 3.6, 0.5, 28, True, WHITE)
    picture(slide, results["charts"]["rouge_comparison"], 0.7, 3.0, 7.4, 3.85)
    bullets(
        slide,
        [
            "F1 balances how much of the summary is shared with the reference and how much of the reference was covered.",
            "ROUGE-2 is the strictest of the three because it requires matching word pairs.",
            "TF-IDF is ahead on every average.",
        ],
        8.3,
        3.15,
        4.5,
        3.4,
        size=15,
        space=10,
    )


def sentence_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "8.  Results")
    example = results["examples"][0]
    text(
        slide,
        f"Sentence scores for {example['id']}. Highlighted bars were copied into the summary.",
        0.55,
        1.15,
        12.2,
        0.35,
        16,
        False,
        MUTED,
    )
    picture(slide, results["charts"]["sentence_scores"], 0.45, 1.55, 12.4, 5.35)


def comparison_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "8.  Results")
    text(slide, "ROUGE-1 for every article", 0.55, 1.15, 8, 0.32, 16, False, MUTED)
    picture(slide, results["charts"]["rouge_by_article"], 0.35, 1.45, 8.5, 5.4)
    a06 = _article(results, "A06")
    bullets(
        slide,
        [
            "A01 is the strongest article for both methods, with ROUGE-1 F1 of "
            f"{_article(results, 'A01')['rouge']['tfidf']['rouge1']['f1']:.3f}.",
            f"On A06, word frequency reaches {a06['rouge']['frequency']['rouge1']['f1']:.3f} and TF-IDF reaches {a06['rouge']['tfidf']['rouge1']['f1']:.3f}.",
            "Agreement is common, and the two methods still separate on some articles.",
            "A lower bar means the reference used more different wording than the copied sentences.",
        ],
        8.9,
        1.7,
        3.95,
        4.8,
        size=14,
        space=10,
    )


def reading_slide(prs: Presentation, results: dict) -> None:
    slide = content(prs, "8.  Results")
    retained = sum(article["tfidf"]["retained_ratio"] for article in results["articles"]) / len(results["articles"])
    tfidf = results["averages"]["tfidf"]
    frequency = results["averages"]["frequency"]
    bullets(
        slide,
        [
            f"The TF-IDF summary keeps about {retained * 100:.0f}% of the words, which is a two-sentence brief of a ten-sentence article.",
            f"Average TF-IDF F1 is {tfidf['rouge1']['f1']:.3f} for ROUGE-1, {tfidf['rouge2']['f1']:.3f} for ROUGE-2, and {tfidf['rougeL']['f1']:.3f} for ROUGE-L.",
            f"The frequency baseline is close behind, at {frequency['rouge1']['f1']:.3f}, {frequency['rouge2']['f1']:.3f}, and {frequency['rougeL']['f1']:.3f}.",
            "The summaries remain grammatical because every selected sentence is copied from the article.",
            "ROUGE measures shared words. A reference written in new wording lowers the score even when the selected sentence is relevant.",
            "The same pipeline can score a larger CSV later. The course goal is a clear, explainable system on this news set.",
        ],
        0.6,
        1.4,
        12.1,
        5.4,
        size=18,
        space=12,
    )


def references_slide(prs: Presentation) -> None:
    slide = content(prs, "9.  References")
    sources = [
        "Bird, S., Klein, E., & Loper, E. (2009). Natural language processing with Python. O'Reilly Media.",
        "Lin, C.-Y. (2004). ROUGE: A package for automatic evaluation of summaries. In Text Summarization Branches Out (pp. 74–81). Association for Computational Linguistics.",
        "Luhn, H. P. (1958). The automatic creation of literature abstracts. IBM Journal of Research and Development, 2(2), 159–165.",
        "Manning, C. D., Raghavan, P., & Schütze, H. (2008). Introduction to information retrieval. Cambridge University Press.",
        "Nenkova, A., & McKeown, K. (2012). A survey of text summarization techniques. In C. C. Aggarwal & C. Zhai (Eds.), Mining text data (pp. 43–76). Springer.",
        "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.",
        "Porter, M. F. (1980). An algorithm for suffix stripping. Program, 14(3), 130–137.",
    ]
    for index, source in enumerate(sources):
        y = 1.28 + index * 0.75
        rect(slide, 0.5, y, 0.12, 0.58, TEAL if index % 2 == 0 else NAVY)
        text(slide, source, 0.85, y, 11.9, 0.68, 14, False, INK)


def content(prs: Presentation, title: str):
    slide = blank(prs)
    rect(slide, 0, 0, SLIDE_W, SLIDE_H, PAPER)
    rect(slide, 0, 0, 0.12, 7.15, NAVY)
    text(slide, title, 0.45, 0.22, 12, 0.55, 30, True, NAVY)
    rect(slide, 0.48, 0.88, 2.1, 0.045, GOLD)
    rect(slide, 0, 7.15, SLIDE_W, 0.35, NAVY)
    names = "  ·  ".join(f"{name} ({roll})" for name, roll in TEAM)
    text(
        slide,
        f"{COURSE_NAME}   |   {PROJECT_TITLE}   |   {names}",
        0.4,
        7.15,
        11.6,
        0.35,
        12,
        False,
        WHITE,
        anchor="ctr",
    )
    text(slide, str(len(prs.slides)), 12.15, 7.15, 0.85, 0.35, 12, True, WHITE, PP_ALIGN.RIGHT, anchor="ctr")
    return slide


def blank(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def rect(slide, x, y, w, h, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def text(slide, value, x, y, w, h, size, bold, color, align=PP_ALIGN.LEFT, anchor="top"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    frame._txBody.bodyPr.set("anchor", {"top": "t", "ctr": "ctr", "bottom": "b"}[anchor])
    for index, line in enumerate(value.split("\n")):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        paragraph.space_after = Pt(2)
        run = paragraph.add_run()
        run.text = line
        run.font.name = "Calibri"
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        _set_latin(run, "Calibri")
    return box


def bullets(slide, items, x, y, w, h, size=18, space=10, color=INK):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(0)
    frame.margin_right = Emu(0)
    frame.margin_top = Emu(0)
    frame.margin_bottom = Emu(0)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = PP_ALIGN.LEFT
        paragraph.space_after = Pt(space)
        paragraph.line_spacing = 1.05
        run = paragraph.add_run()
        run.text = "•   " + item
        run.font.name = "Calibri"
        run.font.size = Pt(size)
        run.font.color.rgb = color
        _set_latin(run, "Calibri")
    return box


def picture(slide, path, x, y, w, h):
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def _set_latin(run, name: str) -> None:
    run._r.get_or_add_rPr().get_or_add_latin().set(qn("a:typeface"), name)


def _article(results: dict, article_id: str) -> dict:
    for article in results["articles"]:
        if article["id"] == article_id:
            return article
    raise KeyError(article_id)


def _selected(indices: list) -> str:
    numbers = [str(index + 1) for index in indices]
    if len(numbers) == 1:
        return numbers[0]
    if len(numbers) == 2:
        return f"{numbers[0]} and {numbers[1]}"
    return ", ".join(numbers[:-1]) + f" and {numbers[-1]}"


if __name__ == "__main__":
    print(build())
