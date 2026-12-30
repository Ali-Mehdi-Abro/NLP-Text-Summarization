"""
Streamlit interface for the text summarization project.

Ali Mehdi (134)
Abdullah Iqbal (216)

The page uses the same summarizer as main.py. It does not implement
a second ranking method.
"""

import html

import altair as alt
import pandas as pd
import streamlit as st

from summarizer import COURSE_NAME, DEFAULT_SENTENCE_COUNT, INSTRUCTOR, PROJECT_TITLE, TEAM
from summarizer.dataset import load_articles
from summarizer.extractive import explain_first_sentence, summarize
from summarizer.preprocess import ensure_nltk_data

METHOD_LABELS = {
    "tfidf": "TF-IDF",
    "frequency": "Word frequency",
    "both": "Compare both",
}
KEPT_COLOR = "#1F6F64"
OTHER_COLOR = "#D5DEE8"


def main() -> None:
    st.set_page_config(page_title=PROJECT_TITLE, layout="wide")
    _inject_styles()
    articles = _startup()
    _ensure_state(articles)
    _render_banner()
    _render_sidebar(articles)
    _render_editor()
    notice = st.session_state.get("notice")
    if notice:
        st.warning(notice)
    elif st.session_state.result:
        _render_result()
    else:
        st.info("Choose a sample or paste an article, then press Summarize.")


@st.cache_resource
def _startup() -> list:
    """Load NLTK data once, then return the course articles."""
    ensure_nltk_data()
    return load_articles()


def _ensure_state(articles: list) -> None:
    if "article" in st.session_state:
        return
    first = articles[0]
    st.session_state.article = first["article"]
    st.session_state.reference = first["reference_summary"]
    st.session_state.loaded_text = first["article"]
    st.session_state.article_title = f"{first['id']}  ·  {first['title']}"
    st.session_state.result = None
    st.session_state.notice = ""
    st.session_state.method = "tfidf"
    st.session_state.sentence_count = DEFAULT_SENTENCE_COUNT


def _render_banner() -> None:
    names = "  ·  ".join(f"{name} ({roll})" for name, roll in TEAM)
    st.markdown(
        f"""
        <div class="banner">
            <div class="kicker">{html.escape(COURSE_NAME.upper())}</div>
            <h1>{html.escape(PROJECT_TITLE)}</h1>
            <p>{html.escape(names)}&nbsp;&nbsp;·&nbsp;&nbsp;Instructor: {html.escape(INSTRUCTOR)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_sidebar(articles: list) -> None:
    labels = [f"{article['id']}  ·  {article['title']}" for article in articles]
    st.sidebar.header("Controls")
    st.sidebar.selectbox(
        "Sample article",
        labels,
        key="sample_choice",
        on_change=_apply_sample,
        args=(articles,),
    )
    st.sidebar.radio("Method", list(METHOD_LABELS), format_func=lambda key: METHOD_LABELS[key], key="method")
    st.sidebar.slider("Sentences to keep", min_value=1, max_value=5, key="sentence_count")
    st.sidebar.file_uploader("Open a .txt article", type=["txt"], key="upload", on_change=_apply_upload)
    st.sidebar.button("Clear article", on_click=_clear_article, use_container_width=True)
    st.sidebar.divider()
    st.sidebar.caption(
        "TF-IDF keeps the sentences closest to the article topic. "
        "Word frequency keeps the sentences with the most repeated content words. "
        "Selected sentences stay in their original order."
    )


def _render_editor() -> None:
    if st.session_state.article_title:
        st.markdown(f"**{st.session_state.article_title}**")
    st.text_area("Article", key="article", height=280, label_visibility="collapsed", placeholder="Paste an article here.")
    if st.button("Summarize", type="primary"):
        _summarize()


def _summarize() -> None:
    text = st.session_state.article.strip()
    if not text:
        st.session_state.result = None
        st.session_state.notice = "Paste an article or choose a sample first."
        return
    st.session_state.notice = ""

    selected = st.session_state.method
    methods = ("tfidf", "frequency") if selected == "both" else (selected,)
    try:
        with st.spinner("Scoring sentences"):
            items = [summarize(text, int(st.session_state.sentence_count), method) for method in methods]
            trace = explain_first_sentence(text)
    except ValueError as error:
        st.session_state.result = None
        st.session_state.notice = str(error)
        return

    reference = ""
    if text == st.session_state.loaded_text.strip():
        reference = st.session_state.reference
    st.session_state.result = {"items": items, "trace": trace, "reference": reference}


def _render_result() -> None:
    result = st.session_state.result
    items = result["items"]
    if len(items) == 1:
        _render_method(items[0], result["reference"])
    else:
        tabs = st.tabs([METHOD_LABELS[item["method"]] for item in items])
        for tab, item in zip(tabs, items):
            with tab:
                _render_method(item, result["reference"])


def _render_method(item: dict, reference: str) -> None:
    kept = ", ".join(str(index + 1) for index in item["selected_indices"])
    retained = item["retained_ratio"] * 100
    first, second, third = st.columns(3)
    first.metric("Sentences kept", kept)
    second.metric("Words", f"{item['original_word_count']} → {item['summary_word_count']}")
    third.metric("Retained", f"{retained:.1f}%")

    st.markdown("##### Summary")
    st.markdown(f'<div class="summary-card">{html.escape(item["summary"])}</div>', unsafe_allow_html=True)
    st.download_button(
        "Download summary",
        data=item["summary"],
        file_name=f"summary_{item['method']}.txt",
        mime="text/plain",
        key=f"download_{item['method']}",
    )

    if reference:
        st.markdown("##### Reference summary")
        st.markdown(f'<div class="reference-card">{html.escape(reference)}</div>', unsafe_allow_html=True)

    chart_column, table_column = st.columns([1.05, 1], gap="large")
    with chart_column:
        st.markdown("##### Sentence scores")
        st.altair_chart(_score_chart(item), use_container_width=True)
        st.caption("Teal bars are the sentences copied into the summary.")
    with table_column:
        st.markdown("##### Sentences")
        st.dataframe(_sentence_rows(item), use_container_width=True, hide_index=True, height=360)

    with st.expander("Preprocessing of the first sentence"):
        _render_trace(st.session_state.result["trace"])


def _score_chart(item: dict):
    selected = set(item["selected_indices"])
    frame = pd.DataFrame(
        {
            "sentence": [index + 1 for index in range(len(item["scores"]))],
            "score": item["scores"],
            "role": ["Kept" if index in selected else "Other" for index in range(len(item["scores"]))],
        }
    )
    return (
        alt.Chart(frame)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("sentence:O", title="Sentence number", sort=None),
            y=alt.Y("score:Q", title="Score"),
            color=alt.Color(
                "role:N",
                title="",
                scale=alt.Scale(domain=["Kept", "Other"], range=[KEPT_COLOR, OTHER_COLOR]),
                legend=None,
            ),
            tooltip=["sentence", alt.Tooltip("score:Q", format=".3f"), "role"],
        )
        .properties(height=300)
        .configure_view(strokeWidth=0)
        .configure_axis(labelColor="#1C2833", titleColor="#5C6B7A", gridColor="#E6E1D8")
    )


def _sentence_rows(item: dict) -> list:
    selected = set(item["selected_indices"])
    return [
        {
            "#": index + 1,
            "Score": f"{score:.3f}",
            "Kept": "Yes" if index in selected else "",
            "Sentence": sentence,
        }
        for index, (sentence, score) in enumerate(zip(item["sentences"], item["scores"]))
    ]


def _render_trace(trace: dict) -> None:
    stages = [
        ("Sentence", trace["sentence"]),
        ("Tokens", ", ".join(trace["tokens"])),
        ("Stopwords removed", ", ".join(trace["without_stopwords"])),
        ("Lemmas, used by TF-IDF", ", ".join(trace["lemmas"])),
        ("Stems, used by word frequency", ", ".join(trace["stems"])),
    ]
    for label, value in stages:
        st.markdown(f"**{label}**")
        st.write(value)


def _apply_sample(articles: list) -> None:
    label = st.session_state.sample_choice
    article = next(item for item in articles if label.startswith(item["id"]))
    st.session_state.article = article["article"]
    st.session_state.reference = article["reference_summary"]
    st.session_state.loaded_text = article["article"]
    st.session_state.article_title = f"{article['id']}  ·  {article['title']}"
    st.session_state.result = None


def _apply_upload() -> None:
    upload = st.session_state.upload
    if upload is None:
        return
    text = upload.getvalue().decode("utf-8")
    st.session_state.article = text
    st.session_state.reference = ""
    st.session_state.loaded_text = text
    st.session_state.article_title = upload.name
    st.session_state.result = None


def _clear_article() -> None:
    st.session_state.article = ""
    st.session_state.reference = ""
    st.session_state.loaded_text = ""
    st.session_state.article_title = ""
    st.session_state.result = None


def _inject_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 1.2rem; max-width: 1180px; }
        [data-testid="stAppDeployButton"] { display: none; }
        .banner {
            background: #0F2C59;
            border-radius: 14px;
            padding: 1.25rem 1.45rem 1.15rem 1.45rem;
            border-left: 7px solid #C4A35A;
            margin-bottom: 0.4rem;
        }
        .banner h1 {
            color: #FFFFFF;
            font-size: 2.05rem;
            line-height: 1.15;
            margin: 0.2rem 0 0.45rem 0;
            font-weight: 700;
        }
        .kicker {
            color: #C4A35A;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
        }
        .banner p { color: #D6E0EA; margin: 0; font-size: 0.98rem; }
        .summary-card, .reference-card {
            border-radius: 12px;
            padding: 0.95rem 1.05rem;
            line-height: 1.55;
            color: #1C2833;
            margin-bottom: 0.7rem;
        }
        .summary-card { background: #E5F3F1; border-left: 5px solid #1F6F64; }
        .reference-card { background: #E8EEF4; border-left: 5px solid #1F4E79; }
        </style>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
