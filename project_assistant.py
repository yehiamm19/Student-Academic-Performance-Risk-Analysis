"""Local project Q&A over verified results from the student performance notebooks."""

from argparse import ArgumentParser
from dataclasses import dataclass
from difflib import SequenceMatcher
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DATA_UNDERSTANDING = "01-data-understanding.ipynb"
EDA = "02-exploratory-data-analysis.ipynb"
PREPROCESSING = "03-preprocessing-and-feature-engineering.ipynb"
CLASSIFICATION = "04-classification-models.ipynb"
REGRESSION = "05-regression-models.ipynb"
CLUSTERING = "06-student-behavior-clustering.ipynb"
INSIGHTS_NOTEBOOK = "07-ai-assistant-and-insights.ipynb"


@dataclass(frozen=True)
class ProjectNote:
    key: str
    title: str
    search_text: str
    evidence: str
    sources: tuple[tuple[str, str], ...]
    action: str = ""

    def markdown(self):
        """Format the evidence, optional action, and links for a notebook or app."""
        parts = [f"**{self.title}**", self.evidence]
        if self.action:
            parts.append(f"**Action.** {self.action}")
        links = ", ".join(f"[{label}]({path})" for label, path in self.sources)
        parts.append(f"**Project sources.** {links}")
        return "\n\n".join(parts)


INSIGHTS = (
    ProjectNote(
        key="high-risk-recall",
        title="Measure whether alerts catch below-pass cases",
        search_text=(
            "high risk recall alert flagged missed detection catch false negative precision "
            "confusion matrix classifier caught holdout 1 of 20 5 percent 25 percent four "
            "predictions missed 19 how many cases sensitivity"
        ),
        evidence=(
            "The selected logistic regression model flagged 1 of 20 actual high-risk cases on "
            "the 130-record holdout. It predicted high risk four times, so high-risk precision "
            "was 25% and recall was 5%. It missed 19 cases."
        ),
        sources=(("Classification test results and confusion matrix", CLASSIFICATION),),
        action=(
            "Set a recall target and a minimum acceptable precision with the team. Choose any "
            "alert threshold using out-of-fold training predictions, then verify both measures "
            "on a fresh cohort before using alerts to prioritize support."
        ),
    ),
    ProjectNote(
        key="past-failures",
        title="Review prior course difficulties during intake",
        search_text=(
            "prior past previous class failures failure fail failed fails failing code 0 1 2 3 "
            "history repeats academic history intake outreach below pass rate 9.3 45.7 review"
        ),
        evidence=(
            "A final grade below 10 occurred in 51 of 549 records with past-failure code 0 "
            "(9.3%) and 32 of 70 records with code 1 (45.7%). Codes 2 and 3 had only 16 and 14 "
            "records, so their rates have greater uncertainty."
        ),
        sources=(("EDA chart on past failure codes", EDA),),
        action=(
            "Review documented prior course difficulties during a supportive intake conversation. "
            "Use the student's current circumstances to decide whether to offer tutoring."
        ),
    ),
    ProjectNote(
        key="home-area",
        title="Audit support access and model errors by home area",
        search_text=(
            "rural urban home area address school demographic disparity fairness fair subgroup "
            "accessibility access audit below pass model 22.3 12.4 44 197 56 452"
        ),
        evidence=(
            "44 of 197 rural records (22.3%) and 56 of 452 urban records (12.4%) were below the "
            "pass mark. Home area is an audit field. School composition and other differences "
            "may contribute to the observed gap."
        ),
        sources=(("EDA chart on home area", EDA), ("Classification error audit", CLASSIFICATION)),
        action=(
            "Compare access to academic support and check missed-alert rates by home area and "
            "school. Report each denominator and use a larger cohort for subgroup comparisons."
        ),
    ),
    ProjectNote(
        key="grade-error",
        title="Report grade-estimate error for the lowest grade band",
        search_text=(
            "ridge regression numerical grade score prediction mae absolute error rmse r2 "
            "median baseline overpredict underpredict error bias lowest below grade how accurate "
            "2.29 2.36 5.28"
        ),
        evidence=(
            "Held-out mean absolute error was 2.29 grade points for ridge regression and 2.36 "
            "for the training-median baseline. For the 20 records with actual grades below 10, "
            "ridge overpredicted by 5.28 points on average."
        ),
        sources=(("Regression metrics and errors by actual grade band", REGRESSION),),
        action=(
            "Include below-pass error and signed bias alongside overall MAE in the report. "
            "Validate prediction intervals on new data before displaying a grade estimate "
            "as early-support information."
        ),
    ),
    ProjectNote(
        key="behavior-groups",
        title="Use behavior groups to plan cohort-level exploration",
        search_text=(
            "clustering clusters cluster group groups kmeans k-means means behavior silhouette "
            "score ari pca sizes patterns alcohol social attendance selected formed how many "
            "two 455 194 0.221 1.000 12.09 23.20 below pass share"
        ),
        evidence=(
            "K-means produced two groups of 455 and 194 students. The silhouette was 0.221. "
            "After memberships were fixed, the below-pass shares were 12.09% and 23.20%. "
            "The group profiles differed most on reported weekday and weekend alcohol codes."
        ),
        sources=(("Clustering profiles, PCA chart, and grade context", CLUSTERING),),
        action=(
            "Use the profiles to frame a cohort-level discussion about voluntary study and "
            "support options. Check whether similar groups recur in another cohort before "
            "planning services around them."
        ),
    ),
)


NOTES = (
    ProjectNote(
        key="dataset",
        title="The Portuguese-course dataset",
        search_text=(
            "dataset data source uci student performance csv sample rows columns fields license "
            "portuguese course secondary schools gabriel pereira mousinho silveira how many "
            "students in the dataset records 649 students 33 size doi 10.24432 kaggle where from"
        ),
        evidence=(
            "The Portuguese-course CSV has 649 records and 33 columns from two secondary schools. "
            "G3 is the final Portuguese grade on a 0–20 scale. The data are from the UCI Student "
            "Performance dataset, DOI 10.24432/C5TG7T, licensed CC BY 4.0."
        ),
        sources=(("Data understanding and column dictionary", DATA_UNDERSTANDING),),
    ),
    ProjectNote(
        key="target",
        title="Prediction target: the final grade G3",
        search_text=(
            "target variable label outcome predict prediction predicting model models final "
            "grade g3 score scale 0 20 regression numeric number classification three bands "
            "risk category pass mark 10 what are you predicting g1 g2"
        ),
        evidence=(
            "Both supervised tasks use G3, the final Portuguese grade on a 0–20 scale. G1 and G2 "
            "are the first- and second-period grades. Regression estimates the number; "
            "classification estimates the band: High risk 0–9, Near pass threshold 10–11, "
            "Lower risk 12–20. The pass mark is 10 and 10–11 is the lowest passing band."
        ),
        sources=(
            ("Data understanding and target definition", DATA_UNDERSTANDING),
            ("Grade bands and rationale", EDA),
            ("Outcome columns", PREPROCESSING),
        ),
    ),
    ProjectNote(
        key="grade-bands",
        title="How the three risk categories are defined",
        search_text=(
            "grade bands band risk categories labels boundaries cutoffs passing threshold pass "
            "mark 10 high risk near pass threshold lower risk risks counts 100 201 348 share "
            "percentage students student 15.4 31.0 53.6 below pass passed failed fail fails "
            "failing which grades how many students failed a student"
        ),
        evidence=(
            "Final grades of 0–9 map to High risk (100 records), 10–11 to Near pass threshold "
            "(201), and 12–20 to Lower risk (348): 15.4%, 31.0% and 53.6% of the 649 records. "
            "That leaves 549 of 649 records (84.6%) at or above the pass mark. The original "
            "study's pass mark and lowest passing band informed the thresholds."
        ),
        sources=(("EDA risk-band definitions and counts", EDA),),
    ),
    ProjectNote(
        key="features",
        title="The seven intake inputs and two engineered features",
        search_text=(
            "features feature inputs input fields variables columns seven intake age failures "
            "traveltime travel time commute medu fedu mother father education nursery reason "
            "engineered parent_education_max long_commute_with_past_failure audit school sex "
            "address what features used model models"
        ),
        evidence=(
            "The supervised models use seven intake candidates: age, past failures, travel time, "
            "mother's and father's education, nursery attendance, and reason for choosing the "
            "school. The engineered variant adds parent_education_max (the higher "
            "parent-education code) and long_commute_with_past_failure (a commute of 30 minutes "
            "or more combined with a past failure). School, recorded sex, and home area are "
            "audit fields only."
        ),
        sources=(("Intake allowlist and engineered features", PREPROCESSING),),
    ),
    ProjectNote(
        key="leakage",
        title="Prediction timing and leakage controls",
        search_text=(
            "leakage prevent leakage why excluded g1 g2 first second period grades absences "
            "absence total cutoff early warning timing future information intake prediction time "
            "split train test 519 130 folds preprocessing"
        ),
        evidence=(
            "The prototype estimates risk before the first-period grade is available. It uses "
            "seven intake candidates and excludes G1, G2, the final grade G3, and the recorded "
            "absence total. The shared split has 519 training and 130 test records. Preprocessing "
            "and optional feature selection are fitted inside the training folds."
        ),
        sources=(
            ("Preprocessing and prediction cutoff", PREPROCESSING),
            ("Classification training diagram", CLASSIFICATION),
        ),
    ),
    ProjectNote(
        key="data-quality",
        title="Data quality checks",
        search_text=(
            "data quality missing values null nan blank cells duplicates duplicate rows outliers "
            "extreme iqr fences range domain invalid checks clean cleaning reviewed kept "
            "how handle missing cleaned"
        ),
        evidence=(
            "The CSV has no missing cells, no blank text, and no duplicate rows; all 33 fields "
            "fall inside their documented ranges. IQR fences flagged extreme values in absences "
            "(maximum 32) and G3 (15 zero grades), and all 649 records were kept because the "
            "values are plausible. For incomplete future inputs, the pipeline median-imputes age "
            "and most-frequent-imputes categories."
        ),
        sources=(
            ("Data quality checks and IQR review", DATA_UNDERSTANDING),
            ("Imputation inside the pipeline", PREPROCESSING),
        ),
    ),
    ProjectNote(
        key="preprocessing",
        title="How the data are prepared and split",
        search_text=(
            "preprocessing preprocess preprocessed prepare data split train test 519 130 "
            "stratified seed 42 imputation imputer median most frequent one hot encoding "
            "one-hot scale scaling standardscaler pipeline column transformer fit folds "
            "feature selection anova top 60 percent selectpercentile steps encoding"
        ),
        evidence=(
            "Rows were split once, stratified by grade band: 519 training and 130 held-out "
            "records (seed 42), shared by classification and regression. Age is median-imputed "
            "and scaled; coded and nominal fields are most-frequent imputed and one-hot encoded. "
            "All of this, plus the optional ANOVA top-60% feature selection, is fitted inside "
            "each training fold as a single pipeline."
        ),
        sources=(
            ("Shared split and pipelines", PREPROCESSING),
            ("Preprocessing inside the model search", CLASSIFICATION),
        ),
    ),
    ProjectNote(
        key="eda",
        title="What the exploratory charts show",
        search_text=(
            "eda exploratory analysis charts plots distribution median mean average final grade "
            "grades 12 most frequent grade 10 11 study time failures absences zero school "
            "differences correlation spearman strong relationship g1 g2 0.88 0.94 -0.45 0.28 "
            "higher education plans alcohol weekend average grade"
        ),
        evidence=(
            "The median final grade is 12; grades 10 and 11 are the most frequent (97 and 104 "
            "records). Spearman rank correlations with G3 are 0.94 for G2 and 0.88 for G1, then "
            "−0.45 for past failures and 0.28 for study time. Past-failure code 0 ends below 10 "
            "in 9.3% of cases versus 45.7% for code 1. Recorded absences have median 2 and "
            "maximum 32."
        ),
        sources=(("Ten interpreted EDA charts", EDA),),
    ),
    ProjectNote(
        key="classifier-comparison",
        title="Why logistic regression was selected",
        search_text=(
            "classification classifier model models compare comparison won winner best why "
            "selected logistic regression decision tree random forest dummy majority baseline "
            "macro f1 score compute calculated high accuracy accurate evaluate evaluation tree "
            "cv cross validation 0.505 0.504 0.484 0.333 0.233 53.8 36.25 63.8"
        ),
        evidence=(
            "Logistic regression led the training cross-validation comparison with macro F1 "
            "of 0.505, close to the random forest at 0.504. Its held-out macro F1 was 0.333 "
            "versus 0.233 for the majority-class baseline. Both had 53.8% accuracy. The tuned "
            "forest had higher cross-validation high-risk recall (63.8% versus 36.25%) but a "
            "slightly lower mean macro F1 (0.504 versus 0.505)."
        ),
        sources=(("Classification model comparison and held-out results", CLASSIFICATION),),
    ),
    ProjectNote(
        key="app",
        title="What the Streamlit app does",
        search_text=(
            "app application website web streamlit tabs prediction what-if analysis scenario "
            "behavior groups ask the data how does it work how to use change one field baseline "
            "scenario probability band estimated grade sensitivity causal deployed link url"
        ),
        evidence=(
            "The live app has four tabs. Prediction takes seven intake fields and shows a grade "
            "estimate, the most likely band, and all three band probabilities. What-If compares "
            "the last submitted profile with a one-field change (baseline versus scenario); the "
            "difference is the model's sensitivity to an input, not a causal effect. Behavior "
            "groups filters the cohort charts, and Ask the data answers questions from reviewed "
            "notes. Live at https://student-academic-performance-risk-analysis-project-3.streamlit.app/"
        ),
        sources=(
            ("The Streamlit interface", "streamlit_app.py"),
            ("Fitted models and cohort summaries", "app_models.py"),
        ),
    ),
    ProjectNote(
        key="assistant",
        title="How this assistant works",
        search_text=(
            "assistant chatbot ai how does the assistant work tf-idf tfidf cosine similarity "
            "retrieval notes curated local no api llm language model chatgpt gemini openai "
            "fallback threshold 0.20 sources evidence individual prediction refuses"
        ),
        evidence=(
            "The assistant is a local retrieval system, not a language model or external API: "
            "it compares your question with reviewed project notes using TF-IDF and cosine "
            "similarity, returns the closest note with its source notebook, and falls back when "
            "the match is weak. It refuses requests for an individual student's grade and never "
            "generates numbers beyond the stored notes."
        ),
        sources=(
            ("Local assistant code", "project_assistant.py"),
            ("Assistant checks and flowchart", INSIGHTS_NOTEBOOK),
        ),
    ),
    ProjectNote(
        key="project-status",
        title="Project setup and delivery status",
        search_text=(
            "project status progress run notebooks setup installation python dependencies readme "
            "documentation deployment public app link url where is the app deployed website web "
            "github report demo presentation"
        ),
        evidence=(
            "The local notebooks cover data understanding, EDA, preprocessing, classification, "
            "regression, clustering, and project insights. Follow the README to run the notebooks "
            "and local app. The report is available. The public app is deployed at "
            "https://student-academic-performance-risk-analysis-project-3.streamlit.app/. "
            "The presentation and recorded demo are pending."
        ),
        sources=(("Project README and notebook map", "README.md"),),
    ),
    ProjectNote(
        key="limitations",
        title="Limits of the project evidence",
        search_text=(
            "limitations caveats future work validity generalization cohort validation sample "
            "measurement assumptions cutoff external schools two schools 20 cases timestamped "
            "weak signal why performance low"
        ),
        evidence=(
            "The historical sample comes from two schools. The CSV lacks a verified intake "
            "timestamp for every candidate field. The test set has 20 below-pass cases, and "
            "the clustering is descriptive. A later cohort with timestamped intake features "
            "would support a stronger validation."
        ),
        sources=(("Limitations and prioritized improvements", INSIGHTS_NOTEBOOK),),
    ),
    ProjectNote(
        key="insights-summary",
        title="The five evidence-based actions",
        search_text=(
            "five insights findings actions recommendations recommendation what do you recommend "
            "next steps advice summary list what should we improve five actions takeaways"
        ),
        evidence=(
            "The five actions are: 1) measure whether alerts catch students below the pass mark "
            "and tune an alert threshold; 2) review prior course difficulties during intake; "
            "3) audit access to support and model errors by home area and school; 4) report "
            "grade-estimate error for the lowest grade band; 5) use behavior groups to plan "
            "cohort-level exploration."
        ),
        sources=(("Five insights with evidence links", INSIGHTS_NOTEBOOK),),
    ),
    *INSIGHTS,
)

EXAMPLE_QUESTIONS = (
    "Where does the dataset come from?",
    "Why are G1 and G2 excluded to prevent leakage?",
    "How many high-risk cases did the classifier catch?",
    "What was the numerical grade regression error?",
    "How many behavior clusters were selected?",
)
FALLBACK = (
    "I don’t have a verified project note for that question. Try asking about the dataset, "
    "risk bands, preprocessing, classifier errors, grade predictions, or behavior groups."
)
MIN_SIMILARITY = 0.20
MIN_OVERLAP = 0.60
INDIVIDUAL_REQUEST = re.compile(r"\b(?:my (?:son|daughter|child|student)|this student|a student with)\b", re.IGNORECASE)
INDIVIDUAL_RESPONSE = (
    "This assistant summarizes cohort results. Ask about the regression or classification "
    "evaluation for evidence on grade or risk estimates."
)
_WORD = re.compile(r"[a-z0-9]+")
AUXILIARY_WORDS = {
    "does", "did", "do", "doing", "is", "are", "was", "were", "be", "been",
    "explain", "tell", "give", "please", "about", "between", "using", "use",
    "used", "work", "works", "come", "comes", "coming", "tell", "show",
}


def _content_terms(text: str) -> set[str]:
    """Lowercase content words used for the term-overlap part of the score."""
    return {
        token for token in _WORD.findall(text.lower())
        if len(token) > 1 and token not in ENGLISH_STOP_WORDS and token not in AUXILIARY_WORDS
    }


class ProjectAssistant:
    """Match a question to a curated project note using TF-IDF, cosine similarity, and term overlap."""

    def __init__(self):
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        documents = [f"{note.title} {note.search_text}" for note in NOTES]
        self._index = self._vectorizer.fit_transform(documents)
        self._note_terms = [_content_terms(document) for document in documents]
        self._vocabulary = set().union(*self._note_terms)

    def _correct(self, token: str) -> str:
        """Correct a misspelled query word when a close vocabulary word exists."""
        if token in self._vocabulary or token.isdigit() or len(token) < 5:
            return token
        best, best_ratio = token, 0.0
        for word in self._vocabulary:
            if abs(len(word) - len(token)) > 2:
                continue
            ratio = SequenceMatcher(None, token, word).ratio()
            if ratio > best_ratio:
                best_ratio, best = ratio, word
        return best if best_ratio >= 0.75 else token

    def find(self, question: str):
        """Return the closest supported note or None when the question has little overlap."""
        tokens = [
            token for token in _WORD.findall(question.lower())
            if len(token) > 1 and token not in ENGLISH_STOP_WORDS and token not in AUXILIARY_WORDS
        ]
        if not question.strip() or not tokens:
            return None
        terms = [self._correct(token) for token in tokens]
        query_terms = set(terms)
        query = " ".join(terms)
        encoded = self._vectorizer.transform([query])
        cosine = cosine_similarity(encoded, self._index)[0]
        overlap = [len(query_terms & terms) / len(query_terms) for terms in self._note_terms]
        ranked = [c + 0.45 * o for c, o in zip(cosine, overlap, strict=True)]
        match = max(range(len(NOTES)), key=lambda index: ranked[index])
        if cosine[match] >= MIN_SIMILARITY or overlap[match] >= MIN_OVERLAP:
            return NOTES[match]
        return None

    def answer(self, question: str):
        if INDIVIDUAL_REQUEST.search(question):
            return INDIVIDUAL_RESPONSE
        note = self.find(question)
        return note.markdown() if note else FALLBACK


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("question", nargs="*", help="A question about the project evidence")
    args = parser.parse_args()
    if not args.question:
        parser.print_help()
        print("\nExample questions:")
        for question in EXAMPLE_QUESTIONS:
            print(f"- {question}")
        return
    print(ProjectAssistant().answer(" ".join(args.question)))


if __name__ == "__main__":
    main()
