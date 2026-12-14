# Curriculum map

How AIE323 concepts appear in this project, and what to say when asked. Based on the lecture PDFs in `Downloads/Documents/data mining/lec` (Lectures 1-4, 6, 7, Classification II, Clustering).

## Lecture by lecture

| Course topic | Concept taught | Where it appears in the project | What to say |
| --- | --- | --- | --- |
| L1 Introduction | KDD process | The seven notebooks follow selection, cleaning, transformation, mining, evaluation, presentation. | "Our notebooks are the KDD stages: 01-03 prepare, 04-06 mine, 07 evaluates and presents, and the app is the deployment step." |
| L1 Introduction | Mining functions | Classification, regression, clustering, light outlier review. | "We implemented three of the functions: classification, regression, and clustering, plus an IQR outlier review in Notebook 01." |
| L1 Introduction | Descriptive vs predictive | Clustering is descriptive; classification and regression are predictive. | "The behavior groups are descriptive. Their grades were joined after clustering, so they never influenced the groups." |
| L2 Preprocessing I | Attribute types | The 33-field dictionary separates nominal, binary, ordinal, and numeric fields. | "We treated coded fields as categories, not as evenly spaced numbers, and one-hot encoded them." |
| L2 Preprocessing I | Central tendency, dispersion, boxplots, IQR | Notebooks 01 and 02: medians, quartiles, IQR fences, boxplots per group. | "Outlier review used the 1.5 x IQR rule from the lecture. Fences flag values for inspection; we kept all records because they were plausible." |
| L2 Preprocessing I | Missing, noisy, duplicate data | Notebook 01 checks missing cells, blank text, duplicates, and domain violations. Notebook 03 imputes inside the pipeline. | "No cleaning changed the records here: the data were complete. Imputation still exists for new inputs: median for age, most frequent for categories." |
| L2 Preprocessing I | Correlation analysis | Spearman rank heatmap in Notebook 02; permutation importance in Notebook 04. | "We used Spearman because many fields are ordinal. It is Pearson on ranks, so it reads monotonic association without assuming linearity." |
| L3 Preprocessing II | Normalization (z-score) | `StandardScaler` for age and for all clustering inputs. | "Z-score is the lecture's normalization formula: subtract the mean, divide by the standard deviation." |
| L3 Preprocessing II | PCA | Dimensionality reduction in Notebook 06 for the two-dimensional view. | "PCA is visualization only here. The groups are fitted on all seven scaled features, then projected." |
| L3 Preprocessing II | Attribute subset selection | ANOVA top 60% of encoded features in Notebook 04, compared with all columns. | "Feature selection is fitted inside each training fold, so validation rows never influence which columns are kept." |
| L3 Preprocessing II | Sampling, stratified sampling | The 519/130 split is stratified by grade band, and the folds are stratified too. | "Stratified sampling keeps the three grade bands represented in every split and fold, which matters with a 100-record high-risk band." |
| L3 Preprocessing II | Discretization | The final grade is cut into three bands with `pd.cut`. | "The risk bands are a discretization of G3. The boundaries come from the pass mark of 10 and the lowest passing band 10-11." |
| L4 Data warehousing | OLAP, data cubes, star schema | Not used. | "Project 3 works on one flat CSV, so there is no warehouse component. The app's group filter is the only slice-and-dice view." |
| L6 Association rules II | FP-Tree, FP-Growth, ECLAT | Not used. | "Association mining is not part of Project 3's guided tasks. It would be a natural extension if we wanted to mine combinations of risk factors." |
| L7 Classification I | Supervised vs unsupervised | Both are implemented: classifiers and regressors are supervised, K-means is unsupervised. | "Supervised learning has labels; we also did an unsupervised part, which is the clustering." |
| L7 Classification I | Classification vs regression | Both targets from the same column G3. | "Classification predicts the band, regression predicts the number. Same input, same split, different target shape." |
| L7 Classification I | Two-step process, independent test set | The shared holdout is scored once, after selection. | "Model construction uses the 519 training rows; the 130 test rows are only touched after the model is frozen." |
| L7 Classification I | Decision tree induction, impurity | Decision tree in the comparison, plotted to three levels with readable IF-THEN splits. | "The tree is the interpretable model: each path is a rule like 'if past failures > 0 then ...' sklearn uses Gini by default." |
| L7 Classification I | Overfitting and pruning | Tree depth and minimum leaf size are tuned; the plot is limited to three levels. | "We control overfitting with max depth and minimum samples per leaf instead of pruning the tree afterwards." |
| L7 Classification I | Bayes classifier | Not used. | "We chose three classifiers that cover linear, rule-based, and ensemble models. Naive Bayes would be easy to add for comparison." |
| L8 Classification II | Rule-based classification | The tree is presented as rules; the model comparison includes it. | "A decision tree is an indirect rule generator: one rule per root-to-leaf path. We read the splits as IF-THEN conditions in Notebook 04." |
| L9 Clustering | Similarity, intra vs inter | K-means on standardized behavior fields. | "K-means minimizes the within-cluster sum of squares, exactly the objective in the lecture." |
| L9 Clustering | Distance measures | Euclidean distance after scaling; k-means default. | "Distances only make sense after scaling, otherwise absences would dominate study-time codes." |
| L9 Clustering | K-means method and weaknesses | k from 2 to 6 compared; outliers dampened with log1p and scaling. | "The lecture's weaknesses are exactly what we handle: k is chosen with evidence, and skewed absences are log-transformed before scaling." |
| L9 Clustering | K-medoids, hierarchical clustering | Not used. | "K-means is the guided project's expectation. Comparing with AGNES or PAM would be a good extension, and the dendrogram would be a nice figure." |
| L9 Clustering | Evaluation of clustering | Silhouette, seed stability with ARI, minimum group size. | "Silhouette measures separation. ARI checks that different random seeds give the same groups. We require every group to hold at least 5% of records." |
| Model evaluation (course content, week 11) | Hold-out, cross-validation, F-measure | 5-fold stratified CV for selection, one holdout for the final score, macro F1, precision, recall, confusion matrix. | "We used hold-out plus 5-fold CV and report the F1 family. ROC-AUC is the one evaluation tool we did not add." |
| Outlier analysis (course content, week 14) | Outlier detection | IQR review in Notebook 01. | "We inspected absences and G3 with IQR fences instead of deleting records." |

## Beyond the slides

These are standard extensions. One sentence each is enough.

| Method | Simple explanation |
| --- | --- |
| Logistic regression | A linear classifier that outputs class probabilities through the softmax function. |
| Random forest | Many decision trees on random subsets, averaged, which reduces the variance of one tree. |
| Silhouette score | For each point, compare its distance to its own group with the nearest other group. Average it over all points. Range -1 to 1. |
| Adjusted Rand index (ARI) | Agreement between two groupings, corrected for chance. 1 means identical. |
| Macro F1 | Compute F1 per class, then average unweighted, so every band counts the same. |
| Permutation importance | Shuffle one input, measure the drop in test score. A bigger drop means the model depended on it more. |
| TF-IDF and cosine similarity | Weight words by how distinctive they are in a note, then compare the question vector with each note vector. |
| ANOVA F-test (`f_classif`) | Ranks each encoded column by how different its values are between classes. |

## The three answers that carry the discussion

1. **Why this is data mining and not just ML:** we follow the KDD stages, mine several kinds of patterns (predictive and descriptive), evaluate them, and deploy the result.
2. **Why the honest numbers matter:** every score comes from data the model did not see during selection, and the weak points (1 of 20 high-risk cases, 5.28-point overprediction) are reported instead of hidden.
3. **What would come next:** timestamped data from a new cohort, an alert threshold chosen for the support workflow, and calibrated prediction intervals. Each has a metric and a test plan.
