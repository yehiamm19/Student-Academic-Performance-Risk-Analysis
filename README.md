# Student Academic Performance & Risk Analysis

An early-warning study on student outcomes: estimate a final grade, place it in a risk band, and describe behavior groups, all from information a school has before the first period ends.

[![Live app](https://img.shields.io/badge/live%20app-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://student-academic-performance-risk-analysis-project-3.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-F7931E?logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Dataset](https://img.shields.io/badge/dataset-CC%20BY%204.0-8F6A14)](https://creativecommons.org/licenses/by/4.0/)

Built with Python, pandas, scikit-learn, Altair, and Streamlit.

**[Open the live app →](https://student-academic-performance-risk-analysis-project-3.streamlit.app/)**

![The Prediction tab of the Streamlit app](docs/screenshots/prediction.jpeg)

## The question

A school knows a lot about a student at enrollment: age, past failures, commute, parent education, nursery, why they chose the school. It does not know this year's grades yet.

So: **how much can you say about a student's final Portuguese grade (G3, 0–20) before the first period ends?** We estimate the number, classify it into three bands, and separately group students by behavior. When the early signal is weak, we say so.

## The dataset

**Student Performance** from the UCI Machine Learning Repository, Portuguese language course file (`student-por.csv`).

| | |
| --- | --- |
| Records | **649** |
| Attributes | **33** (plus no identifier column) |
| Schools | **2**: Gabriel Pereira (`GP`) and Mousinho da Silveira (`MS`) |
| Subject | Portuguese language, secondary school |
| Target | **`G3`**, final grade, **0–20** |
| Source | UCI Machine Learning Repository, dataset 320 |
|  dataset | [Student Performance Data Set]([https://www.kaggle.com/datasets/larsen0966/student-performance-data-set](https://archive.ics.uci.edu/dataset/320/student+performance)) |
| DOI | [10.24432/C5TG7T](https://doi.org/10.24432/C5TG7T) |
| License | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Citation | Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. |

The data were collected from school reports and questionnaires. Each row is one student in the Portuguese course. The file has no missing cells, no blank text, and no exact duplicate rows. Because there is no student ID, duplicate checks compare complete rows.

### What the 33 attributes contain

| Group | Fields | Types |
| --- | --- | --- |
| School and student | `school`, `sex`, `age`, `address`, `famsize`, `Pstatus` | Nominal, binary, discrete numeric |
| Family and background | `Medu`, `Fedu`, `Mjob`, `Fjob`, `guardian`, `famrel`, `famsup`, `paid`, `nursery`, `higher`, `internet` | Ordinal, nominal, binary |
| School life | `reason`, `traveltime`, `studytime`, `failures`, `schoolsup`, `activities` | Nominal, ordinal, coded counts |
| Lifestyle and attendance | `romantic`, `freetime`, `goout`, `Dalc`, `Walc`, `health`, `absences` | Binary, ordinal 1–5, count |
| Grades | `G1`, `G2`, `G3` | Numeric 0–20 |

Some integers are ordered codes, not measurements: `studytime` = 1 is under 2 hours a week, 4 is over 10 hours. We treat them as categories in the model and as roughly ordered levels only in the descriptive analysis. The full field-by-field dictionary is in Notebook 01.

### Target and bands

`G3` is the observed final grade. Regression predicts the number. Classification predicts one of three bands, using the pass mark of 10 and the lowest passing band (10–11) from the original study:

| Band | Final grade | Records |
| --- | ---: | ---: |
| High risk | 0–9 | 100 |
| Near pass threshold | 10–11 | 201 |
| Lower risk | 12–20 | 348 |

`G1` and `G2` (first- and second-period grades) are strongly related to `G3`, which is exactly why they are excluded from the inputs of an early prediction. They are used only as evidence in the exploratory analysis.

## Results at a glance

| Task | What we measured | Result |
| --- | --- | --- |
| Classification | Holdout macro F1, 130 students | **0.333** vs **0.233** for the majority baseline |
| High-risk detection | Of 20 students below the pass mark | **1 caught**, 19 missed |
| Regression | Holdout MAE | **2.29** grade points vs **2.36** for the median baseline |
| Regression bias | Mean signed error below 10 | **+5.28** points, it overestimates weak students |
| Clustering | K-means on seven behavior fields | **2 groups** (455 / 194), silhouette **0.221**, seed agreement **1.000** ARI |

We report the bad numbers next to the good ones on purpose. A classifier that catches one of twenty below-pass students is not an alert system yet, and this README says that before anyone else does.

## The app

Four tabs, all running the real fitted models:

| What-If | Behavior groups | Ask the data |
| --- | --- | --- |
| ![What-If](docs/screenshots/what-if.jpeg) | ![Behavior groups](docs/screenshots/behavior-groups.jpeg) | ![Ask the data](docs/screenshots/ask-the-data.jpeg) |
| Change one field from the last submitted profile, then compare baseline and scenario probabilities. | Group sizes, below-pass share, and a behavior profile against the cohort. | A local assistant that answers from reviewed notes and links the source notebook. |

The assistant is retrieval, not a language model: TF-IDF over curated notes, cosine similarity, and an honest fallback when nothing matches. It cannot invent a result because it only returns notes written from the notebooks.

## Methods

Everything below is implemented in the notebooks, in `student_preprocessing.py`, or in the app.

**Knowledge discovery workflow.** Selection, cleaning, transformation, mining, evaluation, and deployment. Each notebook is one stage, and the Streamlit app is the last one.

**Data understanding and quality.**
- Attribute typing: nominal, binary, ordinal, numeric, count.
- Descriptive statistics: mean, median, quartiles, IQR fences, boxplots.
- Quality checks: missing cells, blank text, exact duplicates, domain violations.
- Outlier review with 1.5 × IQR fences on `absences` and `G3`, keeping all records because the extremes are plausible.
- Association and correlation: Spearman rank correlation for the ordinal and grade fields.

**Preprocessing and transformation.**
- Median imputation for `age`, most-frequent imputation for categories, fitted on training rows only.
- One-hot encoding of coded and nominal fields.
- Z-score standardization of `age` and of every clustering input.
- Discretization of `G3` into three ordered bands.
- Row-wise feature construction: `parent_education_max` and `long_commute_with_past_failure`.
- Stratified sampling for the shared 519/130 split and for every cross-validation fold.
- Dimensionality reduction: PCA for the two-dimensional clustering view; ANOVA F-test feature subset selection (top 60% of encoded columns) compared against using all columns.

**Classification.**
- Majority-class baseline, logistic regression, decision tree, random forest.
- Five-fold stratified cross-validation, grid search over hyperparameters, both preprocessing variants, and class weighting on/off.
- Evaluation with macro F1, per-class precision and recall, accuracy, and a confusion matrix.
- Error analysis by school, sex, and home area, and permutation importance for input reliance.
- The tuned decision tree is also read as a set of IF-THEN rules.

**Regression.**
- Training-median baseline, ridge regression, random forest.
- The same folds and preprocessing, tuned by MAE.
- Evaluation with MAE, RMSE, R², a predicted-vs-actual plot, and signed errors per actual grade band.

**Clustering.**
- Seven behavior fields, `log1p` on absences, Euclidean distance after standardization.
- K-means for k = 2…6, choosing k by silhouette score, a 5% minimum group size, and stability across random seeds (adjusted Rand index).
- Profile heatmap, PCA projection, and grade summaries joined only after the groups are fixed.

**Evaluation discipline.** One holdout scored once, after the model is frozen. Every preprocessing step and the feature selection sit inside the training fold of a pipeline.

## The seven notebooks

| Notebook | What it does |
| --- | --- |
| [01 Data Understanding](01-data-understanding.ipynb) | Dataset source, all 33 fields, `G3` as target, quality checks |
| [02 Exploratory Data Analysis](02-exploratory-data-analysis.ipynb) | Ten interpreted charts and the reasoning behind the grade bands |
| [03 Preprocessing and Feature Engineering](03-preprocessing-and-feature-engineering.ipynb) | The prediction cutoff, the shared split, two engineered features, leakage checks |
| [04 Classification Models](04-classification-models.ipynb) | Baseline and three classifiers, tuning, feature selection, confusion matrix, subgroup errors, permutation importance |
| [05 Regression Models](05-regression-models.ipynb) | Median baseline, ridge, random forest, and errors by grade band |
| [06 Student Behavior Clustering](06-student-behavior-clustering.ipynb) | K-means, stability across seeds, profiles, PCA view, grades joined afterwards |
| [07 Assistant and Insights](07-ai-assistant-and-insights.ipynb) | Retrieval checks, five actionable findings, limitations, three prioritized improvements |

`PROJECT_OVERVIEW.ipynb` is the reading guide if you only open one file.

## How the pieces fit

```
student-por.csv
      │
      ▼
01 data understanding ──► 02 exploratory analysis
      │
      ▼
03 preprocessing ── intake allowlist · shared split · pipelines
      │
      ├──► 04 classification ── baseline · logistic regression · tree · forest
      ├──► 05 regression ────── median baseline · ridge · forest
      └──► 06 clustering ────── k-means · silhouette · seed stability
      │
      ▼
07 insights & assistant ──► Streamlit app
```

**One cutoff, declared first.** Predict before first-period grades exist. `G1`, `G2`, total absences, and questionnaire fields with unclear timing are out of the supervised inputs.

**Audit fields stay out of the model.** School, recorded sex, and home area are used only to check error rates across groups.

**Everything that learns is inside the pipeline.** Imputation, encoding, scaling, feature engineering, and feature selection are fitted on training folds only, and the holdout is scored once after the choice is made.

## Run it

```powershell
py -3.14 -m venv .venv314
.\.venv314\Scripts\python.exe -m pip install -r requirements.txt
```

On macOS or Linux:

```bash
python3.14 -m venv .venv314
./.venv314/bin/python -m pip install -r requirements.txt
```

Open the notebooks with that environment as the Jupyter kernel and run them from the top.

For the app:

```powershell
.\.venv314\Scripts\python.exe -m streamlit run .\streamlit_app.py
```

The app fits the notebook-selected pipelines at startup and caches them. It needs `student-por.csv` beside `streamlit_app.py`.

## Repository layout

```
.
├── 01-data-understanding.ipynb ... 07-ai-assistant-and-insights.ipynb
├── PROJECT_OVERVIEW.ipynb        # reading guide
├── student-por.csv               # original UCI data, unchanged
├── student_preprocessing.py      # shared fields, bands, split, pipelines
├── app_models.py                 # fits the selected models, cohort summaries
├── project_assistant.py          # TF-IDF retrieval over reviewed notes
├── streamlit_app.py              # the app
├── requirements.txt
├── .streamlit/config.toml         # app theme
├── docs/screenshots/             # app screenshots used above
├── Student_Academic_Performance_Final_Report.pdf
├── DISCUSSION_GUIDE.md           # the numbers and the questions to expect
└── DEPLOYMENT.md                 # publishing checklist
```

## Where this could go next

1. **Timestamped data from a new cohort.** Confirm each input is really known at intake, and test at a school that is not in the sample. Metric: MAE, macro F1, high-risk recall with confidence intervals.
2. **An alert threshold chosen for the support workflow.** Use out-of-fold probabilities, agree a precision target and alert volume with staff, freeze it, then validate. Metric: recall, precision, alerts per 100 students.
3. **Calibrated grade intervals.** The +5.28 bias below the pass mark is the main failure. Use a calibration subset and absolute residuals, then measure coverage and width by band.

Each one has a why, a how, and a test in Notebook 07.

## Honest limits

Two schools, one course, no field-level timestamps. The holdout has only 20 grades below 10. Clustering is descriptive and depends on scaling. The assistant only knows the notes we wrote. A prediction here is a classroom estimate, not a judgment about a student.

## Team

| Name | Student ID |
| --- | --- |
| Sohaib Ahmed Yahya | 23101408 |
| Ekram wael | 23101865 |
| Rober Samy Thabet | 22100807 |
| Sherif kilani | 22100371 |
| Abdelrahman Mohamed Ibrahim | 23101417 |
| yehia mohamed gaber | 23101609 |

AIE323 Data Mining - Project 3 - Team 21

## Credit

Data: Cortez, P. (2008). *Student Performance* [Dataset]. UCI Machine Learning Repository. [Documentation](https://archive.ics.uci.edu/dataset/320/student%2Bperformance) · [DOI 10.24432/C5TG7T](https://doi.org/10.24432/C5TG7T) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

The CSV in this repository is the unmodified Portuguese-course file. It is also mirrored on Kaggle: [Student Performance Data Set](https://www.kaggle.com/datasets/larsen0966/student-performance-data-set).
