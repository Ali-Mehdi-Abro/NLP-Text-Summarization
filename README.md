**Text Summarization**  
Natural Language Processing course project.  
| | |  
|-|-|  
|   |   |   
| Course | Natural Language Processing |   
| Instructor | Ma'am Mahnoor |   
| Topic | Text Summarization |   
| Group | Ali Mehdi (134), Abdullah Iqbal (216) |   
| Submission deadline | 30 December 2026 |   
| Date on the slides | 5 December 2026 |   
   
The program reads an English news article and returns a short extractive summary. It keeps the original sentences that best represent the article. It does not write new sentences.  
**What is included**  
- Python program with input handling, preprocessing, sentence ranking, and printed output  
- Streamlit page for the live demo  
- 10 news articles, each with a two-sentence reference summary  
- ROUGE-1, ROUGE-2, and ROUGE-L scores for TF-IDF and a word-frequency baseline  
- Charts and a saved terminal report in outputs/  
- Course presentation: Text_Summarization_Ali_Mehdi_Abdullah_Iqbal.pptx  
**Still required before submission**  
The instructor also asks for a **source code link**. That link is not created yet. Upload this folder to GitHub or Google Colab, then submit:  
1. Text_Summarization_Ali_Mehdi_Abdullah_Iqbal.pptx  
2. The GitHub repository link or the Google Colab notebook link  
Deadline: **25 December 2026**. Late work is not accepted.  
If the slides are submitted on a later day, change SUBMISSION_DATE in summarizer/__init__.py and run python build_presentation.py. Both members should be able to explain the preprocessing steps and why a sentence was selected.  
**Setup**  
Python 3.11 or newer.  
cd "Text_Summarization"  
 pip install -r requirements.txt  
   
The first run downloads NLTK data: the sentence tokenizer, stopwords, WordNet, and the part-of-speech tagger. An internet connection is needed for that download only.  
**Run the demo**  
From this folder:  
python main.py  
   
This summarizes all 10 articles with both methods, prints the scores, and saves:  
- outputs/demo_output.txt  
- outputs/results.json  
- outputs/figures/sentence_scores.png  
- outputs/figures/rouge_comparison.png  
- outputs/figures/rouge_by_article.png  
**One article**  
python main.py --id A01  
 python main.py --file data/custom_article.txt --sentences 2 --method tfidf  
 python main.py --text "Paste a full article here." --method both  
 python main.py --interactive  
 python main.py --evaluate  
   
--interactive reads lines from the keyboard and stops on a blank line. --sentences is how many sentences to keep. The default is 2. --method is tfidf, frequency, or both. --dataset can point at another JSON or CSV file.  
**Streamlit page**  
streamlit run app.py  
   
Open the local URL that Streamlit prints, usually http://localhost:8501.  
On the page you can:  
- choose a sample article, paste text, or open a .txt file  
- pick TF-IDF, word frequency, or a comparison of both  
- set how many sentences to keep  
- read the summary, the reference summary, the sentence scores, and the preprocessing of the first sentence  
- download the summary as a text file  
**How a summary is built**  
1. **Input.** The article comes from the dataset, a text file, typed text, or the Streamlit page.  
2. **Sentences.** NLTK splits the article into sentences.  
3. **Words.** Each sentence is tokenized. Punctuation is dropped and the words are lowercased.  
4. **Stopwords.** Common English words such as *the*,  *of*, and  *to* are removed.  
5. **Base form.** The remaining words are lemmatized for TF-IDF and stemmed with the Porter stemmer for the frequency baseline.  
6. **Ranking.** Each sentence gets a score.  
7. **Output.** The top sentences are printed in their original order, with the word reduction and the scores.  
**TF-IDF method**  
Each sentence becomes a TF-IDF vector of its lemmas. The centroid is the average of those vectors, so it represents the topic of the whole article. A sentence scores higher when it is closer to that centroid. A small position bonus favors earlier sentences, because a news article usually states the main fact near the start.  
score = (0.85 x cosine similarity to the centroid) + (0.15 x position)  
   
Position is 1.0 for the first sentence and 0.0 for the last sentence.  
**Word-frequency baseline**  
Each stem is counted across the article and divided by the count of the most frequent stem. The sentence score is the average of those values. Dividing by the number of stems stops a long sentence from winning only because it contains more words.  
**Dataset**  
data/articles.json has 10 English news articles written for this project. Each record has:  
| | |  
|-|-|  
| **Field** | **Meaning** |   
| id | Article id, A01 to A10 |   
| title | Headline |   
| category | Environment, Education, Health, Transport, Agriculture, or Community |   
| article | Full text, about 160 to 187 words and 9 or 10 sentences |   
| reference_summary | Two-sentence summary used for ROUGE |   
   
data/custom_article.txt is a separate article for testing file input. It is not part of the scored set.  
A CSV can replace the JSON. Use the columns id, title, category, article, and reference_summary. The names text and summary are also accepted.  
python main.py --dataset path/to/articles.csv  
   
**Results**  
Summaries are 2 sentences. Scores below are F1 overlap with the reference summary. A higher score means more shared wording.  
| | | | | | | |  
|-|-|-|-|-|-|-|  
| **Article** | **TF-IDF R-1** | **TF-IDF R-2** | **TF-IDF R-L** | **Frequency R-1** | **Frequency R-2** | **Frequency R-L** |   
| A01 | 0.530 | 0.272 | 0.361 | 0.530 | 0.272 | 0.361 |   
| A02 | 0.325 | 0.205 | 0.300 | 0.260 | 0.080 | 0.156 |   
| A03 | 0.434 | 0.173 | 0.241 | 0.434 | 0.173 | 0.241 |   
| A04 | 0.338 | 0.080 | 0.208 | 0.338 | 0.080 | 0.208 |   
| A05 | 0.474 | 0.162 | 0.316 | 0.474 | 0.162 | 0.316 |   
| A06 | 0.292 | 0.023 | 0.225 | 0.409 | 0.046 | 0.227 |   
| A07 | 0.378 | 0.139 | 0.297 | 0.301 | 0.113 | 0.192 |   
| A08 | 0.405 | 0.167 | 0.270 | 0.405 | 0.167 | 0.270 |   
| A09 | 0.370 | 0.101 | 0.296 | 0.250 | 0.000 | 0.175 |   
| A10 | 0.342 | 0.175 | 0.220 | 0.317 | 0.150 | 0.220 |   
| **Average** | **0.389** | **0.150** | **0.273** | **0.372** | **0.124** | **0.237** |   
   
TF-IDF is slightly ahead on every average. On A01 it keeps sentences 1 and 3, reducing 160 words to 41 words (25.6 percent). On A06 the frequency baseline scores higher. ROUGE stays moderate because the reference is written in new wording while the system copies original sentences.  
The same numbers are in outputs/demo_output.txt.  
**Presentation**  
Text_Summarization_Ali_Mehdi_Abdullah_Iqbal.pptx has 17 slides:  
1. Title page  
2. Contents  
3. Introduction  
4. Problem statement  
5. Objectives  
6. Dataset  
7. Methodology, the six steps  
8. Methodology, the two scores  
9. Implementation  
10. Preprocessing example  
11. Result for article A01  
12. Result for article A03  
13. Average ROUGE scores  
14. Sentence-score chart  
15. Score for every article  
16. How to read the results  
17. References  
Rebuild the slides after a new demo run:  
python main.py  
 python build_presentation.py  
   
**Project files**  
app.py                         Streamlit page  
 main.py                        command-line program  
 build_presentation.py          builds the PowerPoint from outputs/results.json  
 requirements.txt               Python libraries  
 summarizer/preprocess.py       tokenization, stopwords, lemmas, stems  
 summarizer/extractive.py       TF-IDF and frequency ranking  
 summarizer/evaluate.py         ROUGE-1, ROUGE-2, and ROUGE-L  
 summarizer/dataset.py          JSON and CSV loading  
 summarizer/visualize.py        saves the result charts  
 summarizer/__init__.py         project title, team, and score weights  
 data/articles.json             10 articles and reference summaries  
 data/custom_article.txt        extra article for file input  
 outputs/demo_output.txt        saved terminal report  
 outputs/results.json           full scores used by the slides  
 outputs/figures/               chart images  
 .streamlit/config.toml         page colors  
 Text_Summarization_Ali_Mehdi_Abdullah_Iqbal.pptx  
   
**Libraries**  
| | |  
|-|-|  
| **Library** | **Use** |   
| NLTK | Sentence and word tokenization, stopwords, part-of-speech tags, WordNet lemmas, Porter stemming |   
| scikit-learn | TF-IDF vectors and cosine similarity |   
| matplotlib | Charts saved for the slides |   
| Streamlit | Demo page |   
| python-pptx | Builds the presentation |   
   
**Libraries in requirements.txt**  
nltk  
 scikit-learn  
 numpy  
 matplotlib  
 python-pptx  
 streamlit==1.39.0  
   
streamlit is pinned to 1.39.0 so installation does not upgrade NumPy past the version used with this scikit-learn install.  
