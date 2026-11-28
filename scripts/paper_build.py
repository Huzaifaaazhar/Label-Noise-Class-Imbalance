"""Builds the manuscript.  Method sections here; abstract, results, discussion and conclusion in paper_results.py."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from paperlib import *  # noqa: F401,F403
from refs import reference_list
import paper_results as R

TEMPLATE = ROOT / "submission" / "Label_Noise_Class_Imbalance_Research_Paper.docx"
OUT = ROOT / "submission" / "Label_Noise_Class_Imbalance_Research_Paper_Final.docx"
log = json.loads(next((RES / "experiment_logs").glob("run_*.json")).read_text(encoding="utf-8"))
audit = T("t_data_audit").set_index("dataset")
split = T("t_split_summary").set_index(["dataset", "partition"])
cfg = log["config"]

P = Paper(str(TEMPLATE), "Research manuscript  |  ")
P.center("The Impact of Label Noise and Class Imbalance on Tabular Machine Learning", 18, bold=True, after=4)
P.center("A controlled comparison of noisy-label remedies for purchase and subscription prediction", 12, italic=True, after=10)
P.center("Huzaifa Azhar,¹ Khalil Ashraf,¹ and Sohail Ahmed Malik¹", 11.5, after=2)
P.center("¹ National University of Computer and Emerging Sciences (FAST-NUCES), Karachi, Pakistan", 9.5, after=2)
P.center("azharhuzaifa123@gmail.com, khalilashraf28@gmail.com, sohailahmedm04@gmail.com", 9.5, after=10)

R.abstract(P)

P.h("1. Introduction")
P.p("Online retailers and banks train classifiers on logged outcomes to rank sessions or clients by their likelihood of "
    "buying. A logged label can be wrong: a purchase completed on another device or missed by a tracking script is stored "
    "as a non-purchase, and a cancelled or test order can be stored as a sale. The class of interest is also small. In the "
    f"two public datasets used here it accounts for {audit.loc['Online Shoppers', 'positive share']:.1%} of "
    f"{audit.loc['Online Shoppers', 'records']:,} shopping sessions and {audit.loc['Bank Marketing', 'positive share']:.1%} of "
    f"{audit.loc['Bank Marketing', 'records']:,} telemarketing contacts.")
P.p("Label noise and class imbalance compound each other. With rare positives, flipping both classes at the same rate "
    "makes most observed positives false. Procedures that discard suspicious labels also depend on model probabilities, "
    "which are lower for the rare class, so a cleaning step can remove the examples it should protect (Huang et al., 2022; "
    "Chibane et al., 2026). This paper addresses five research questions:")
P.items([("RQ1.", "How does increasing training-label noise affect prediction of the positive class?"),
         ("RQ2.", "Do symmetric and one-sided class-dependent noise differ in their effect?"),
         ("RQ3.", "Does a rarer positive class make classifiers less robust to label noise?"),
         ("RQ4.", "Do class weighting, label filtering or reweighting improve on standard training?"),
         ("RQ5.", "Which classifier and training strategy perform most consistently across conditions?")])
P.p("The contributions are:")
P.bullets([
    "A paired, five-seed comparison of six training strategies under two noise mechanisms on two datasets, with clean "
    "validation and test labels and with training prevalence varied at a fixed training size.",
    "Class-resolved measurement of what each filter removes, using the known corruption mask.",
    "An evaluation of two parameter-free prior adjustments of confidence-based cleaning, one removing rows and one "
    "weighting them, and a condition under which a fixed probability threshold cannot reach mislabeled positives."])

P.h("2. Literature Review")
P.h("2.1 Learning with noisy labels", 2)
P.p("A standard survey (Frénay & Verleysen, 2014) distinguishes noise that is independent of the data, noise that depends "
    "on the true class, and noise that also depends on the features, and groups remedies into robust models, data cleaning "
    "and noise-tolerant learning; deep-learning work adds sample selection and loss correction (Song et al., 2023). When "
    "class-conditional flip rates are known, unbiased surrogate losses can be constructed (Natarajan et al., 2013), and "
    "loss correction applies an estimated transition matrix (Patrini et al., 2017). Under class-conditional noise the "
    "corrupted class probability is an affine function of the clean one, so balanced error and AUC can be optimised from "
    "corrupted data (Menon et al., 2015). Robustness also depends on the learner: random label noise defeats convex "
    "potential boosters (Long & Servedio, 2010), and bagging has been found more tolerant of class noise than boosting "
    "(Dietterich, 2000).")
P.h("2.2 Detecting mislabeled examples", 2)
P.p("Filtering training rows that held-out classifiers misclassify improved accuracy at noise levels up to 30%, at the "
    "cost of discarding some correct data (Brodley & Friedl, 1999). Confident learning estimates the joint distribution of "
    "observed and true labels from out-of-sample probabilities with a separate threshold for each class (Northcutt et al., "
    "2021). In a benchmark of 20 detectors on tabular data, the best filters found about 80% of noisy instances with a "
    "precision of 0.58 to 0.65 around 20 to 30% noise (Nazaretyan et al., 2025). Detection methods can be broken down into "
    "how a trained model is probed and how the resulting scores are measured and combined (George et al., 2024; Pickler et "
    "al., 2025), and calibrating that model improves detection (Chibane et al., 2026). Recent tabular work adapts detection to gradient-boosted trees (Eisenbürger et al., "
    "2024), sanitises flipped labels with self-supervised neighbourhoods (Jang et al., 2026), and shows that label noise "
    "degrades synthetic tabular data (Kim et al., 2025).")
P.h("2.3 Class imbalance and evaluation", 2)
P.p("Standard reviews of imbalanced learning cover sampling, cost-sensitive learning and assessment measures (He & "
    "Garcia, 2009), and synthetic oversampling is a widely used data-level method (Chawla et al., 2002). Reweighting classes is closely tied to moving the "
    "decision threshold (Elkan, 2001), and logit adjustment corrects a model's scores by class priors (Menon et al., "
    "2021). Balancing did not improve strong classifiers on tabular data (Elor & Averbuch-Elor, 2022). In simulation studies, "
    "imbalance corrections produced miscalibrated risk estimates, without better discrimination for logistic regression "
    "(van den Goorbergh et al., 2022) and with effects on discrimination that depended on the algorithm for machine-learning "
    "models (Carriero et al., 2025). "
    "Precision-recall analysis is more informative than ROC analysis for rare positives (Saito & Rehmsmeier, 2015; Davis "
    "& Goadrich, 2006). Probability quality differs between learners (Niculescu-Mizil & Caruana, 2005), which matters for "
    "any rule that thresholds probabilities.")
P.h("2.4 Label noise under class imbalance", 2)
P.p("Learners and sampling methods have been compared on data that are both noisy and imbalanced (Van Hulse & "
    "Khoshgoftaar, 2009; Seiffert et al., 2014), and oversampling has been combined with filtering or noise-robust sample "
    "selection (Sáez et al., 2015; Chen et al., 2021). On highly imbalanced fraud data, positives mislabeled as negatives "
    "damaged the area under the precision-recall curve most (Kennedy et al., 2021; Johnson et al., 2023). For deep models, "
    "Huang et al. (2022) showed that class-agnostic noise modelling confuses noisy samples with minority samples because "
    "loss distributions differ between classes, and corrected labels with class-specific, uncertainty-aware modelling. "
    "Long-tailed noisy-label methods likewise replace class-agnostic selection with class-aware selection (Lu et al., 2023; "
    "Zhang et al., 2024; Liu et al., 2024), and group-wise confident learning targets label bias (Li et al., 2023). A "
    "systematic review found that methods trade minority preservation against noise robustness and cost, with results that "
    "depend on the dataset (Brishti et al., 2025).")
P.h("2.5 Purchase and subscription prediction", 2)
P.p("Sakar et al. (2019) introduced the Online Shoppers data (Sakar & Kastro, 2018) with random forests, support-vector "
    "machines, multilayer perceptrons and a recurrent model of abandonment, using oversampling and feature selection. Later "
    "studies on these data used random forests with oversampling (Baati & Mohsil, 2020) and gradient boosting with feature "
    "selection and oversampling, reporting an area under the precision-recall curve of 0.754 (Abdullah-All-Tanvir et al., "
    "2023). Related work predicts purchases of anonymous or unfinished sessions on other data (Mokryn et al., 2019; Esmeli "
    "et al., 2021). The Bank Marketing data (Moro, Rita, & Cortez, 2014) come from Portuguese telephone campaigns (Moro "
    "et al., 2011), and a later, richer version of the task was modelled with four data-mining methods (Moro, Cortez, & "
    "Rita, 2014).")

P.h("3. Research Gap")
P.p("The combination of label noise and imbalance is an established topic. Table 1 places this study against the closest "
    "work.")
P.table("Closest studies", [
    ["Study", "Setting", "What it does not cover"],
    ["Van Hulse & Khoshgoftaar (2009)", "Tabular learners with data sampling under class noise", "Confident learning, which appeared later"],
    ["Johnson et al. (2023)", "Injected noise on very large, highly imbalanced fraud data", "Label-cleaning remedies"],
    ["Huang et al. (2022)", "Class-specific noise modelling for deep networks", "Classical tabular models"],
    ["Nazaretyan et al. (2025)", "Benchmark of 20 detectors on tabular data", "Controlled class prevalence"],
    ["Jang et al. (2026)", "Self-supervised sanitising of flipped tabular labels", "Imbalance as an experimental factor"]],
    widths=[1.75, 2.9, 2.15])
P.p("Within the studies reviewed, three questions remain open for this application: how much of the rare class a fixed "
    "probability threshold removes; whether lower prevalence still amplifies noise when the training size is held constant; "
    "and how weighting, filtering and soft reweighting compare when they receive identical models, splits and corrupted "
    "labels. The search was targeted, not systematic, and no claim of priority is made.")

P.h("4. Methodology")
P.h("4.1 Datasets", 2)
P.p("Both datasets are distributed by the UCI Machine Learning Repository under CC BY 4.0 (Table 2). Revenue (purchase) and "
    "y (term-deposit subscription) are the positive classes. Call duration is removed from Bank Marketing because it is "
    "unknown before a call and nearly determines the outcome. Neither dataset has missing values. The 125 identical records "
    "in the shopping data are retained, as no removal rule was set in advance.")
D = ("Online Shoppers", "Bank Marketing")
P.table("Datasets", [
    ["Property", *D],
    ["Records", *(f"{audit.loc[d, 'records']:,}" for d in D)],
    ["Predictors used (numeric / categorical)", *(f"{audit.loc[d, 'predictors']} ({audit.loc[d, 'numeric']} / {audit.loc[d, 'categorical']})" for d in D)],
    ["Positive records", *(f"{audit.loc[d, 'positives']:,}" for d in D)],
    ["Positive share", *(f"{audit.loc[d, 'positive share']:.1%}" for d in D)],
    ["Training / validation / test records", *(" / ".join(f"{int(split.loc[(d, part), 'records']):,}" for part in ("training", "validation", "test")) for d in D)]],
    widths=[2.6, 2.1, 2.1])
P.h("4.2 Splits and training prevalence", 2)
fixed = {d: n for d, n in zip(("Online Shoppers", "Bank Marketing"), (R.FIXED["uci"], R.FIXED["bank"]))}
P.p(f"For each of five seeds the data are split into stratified training (70%), validation (15%) and test "
    "(15%) sets before any intervention. The main experiment trains on the natural class share. A separate prevalence study "
    "draws training subsets with 2%, 5% or 20% positives, using clean labels, at one fixed size per dataset "
    f"({fixed['Online Shoppers']:,} and {fixed['Bank Marketing']:,} rows). Prevalence therefore changes while training size "
    "does not. Validation and test sets keep their natural share and their original labels.")
P.h("4.3 Label noise", 2)
P.p("Noise is injected into training labels only. Under **symmetric** noise every label flips independently with "
    "probability η. Under **one-sided** noise only true positives flip to negative, with probability η, which imitates "
    "unrecorded purchases. A single uniform draw per row makes the flipped sets nested across rates and paired between "
    "mechanisms. The main experiment uses η = 0, 0.05, 0.10, 0.20 and 0.30; the prevalence study uses 0, 0.10 and 0.30. "
    "With flip rates ρ_{+} (positive to negative) and ρ_{−} (negative to positive) and clean positive share π, the share of "
    "observed positives that are false is")
P.equation(mr("c = "), mfrac([msub("ρ", "−"), mr("(1−π)")], [msub("ρ", "−"), mr("(1−π) + (1−"), msub("ρ", "+"), mr(")π")]))
P.h("4.4 Classifiers and preprocessing", 2)
P.p("Numeric predictors are median-imputed and standardised; categorical predictors are imputed with the most frequent "
    "value and one-hot encoded, ignoring unseen categories. Preprocessing is fitted on the training rows of each model. "
    "Three classifiers from scikit-learn (Pedregosa et al., 2011) are used with fixed settings: L2 logistic regression "
    "(C = 1); a random forest (Breiman, 2001) of 60 trees with at least five samples per leaf; and histogram gradient "
    "boosting, related to LightGBM (Ke et al., 2017), with 100 iterations, learning rate 0.1 and 31 leaves. No setting is "
    "tuned, so every strategy has the same model budget.")
P.h("4.5 Training strategies", 2)
P.p("Cleaning strategies use three-fold out-of-fold probabilities p of the positive class, produced by the classifier "
    "being trained. Six strategies are compared:")
P.bullets([
    "**Standard:** fit on the observed labels.",
    "**Class weighting:** inverse-frequency weights computed from the observed labels.",
    "**Confidence filter:** remove a row if the probability of the class it is not labelled with is at least 0.80.",
    "**Confident learning filter:** remove rows flagged by cleanlab with pruning by noise rate (Northcutt et al., 2021).",
    "**Prior-adjusted filter:** apply the 0.80 rule to the adjusted probability p* in Equation 2.",
    "**Prior-adjusted weighting:** keep every row and weight it by the adjusted probability of its observed label "
    "(Equation 3), rescaled to mean 1."])
P.p("The adjusted probability restates p under equal class priors, where q is the share of observed positives in the "
    "training set:")
P.equation(mr("p* = "), mfrac([mr("p / q")], [mr("p / q + (1−p) / (1−q)")]))
P.equation(msub("w", "i"), mr(" = "), msub("ỹ", "i"), mr(" "), msub("p*", "i"), mr(" + (1−"), msub("ỹ", "i"), mr(")(1−"),
           msub("p*", "i"), mr(")"))
P.p("Both adjustments use observed training labels only and add no parameter. At q = 0.155 the filter removes an observed "
    "positive only if p ≤ 0.044 and flags an observed negative if p ≥ 0.423, against 0.20 and 0.80 for the unadjusted rule; "
    "at q = 0.5 the two rules coincide. Class-prior correction is well established (Elkan, 2001; Menon et al., 2021) and "
    "confident learning already uses class-specific thresholds; the aim here is to measure what this simple form achieves.")
P.h("4.6 Reach of a probability threshold", 2)
P.p("For class-conditional noise, a perfectly estimated model of the observed label ỹ satisfies (Menon et al., 2015)")
P.equation(mr("P(ỹ = 1 | x) = "), msub("ρ", "−"), mr(" + (1 − "), msub("ρ", "+"), mr(" − "), msub("ρ", "−"),
           mr(") P(y = 1 | x)"))
P.p("Its output lies between ρ_{−} and 1 − ρ_{+}. A hidden positive can only be flagged if 1 − ρ_{+} reaches the cut-off for "
    "observed negatives. For the fixed 0.80 rule this is impossible once ρ_{+} exceeds 0.20; under one-sided noise above "
    "that rate, every row the rule can still flag is a correctly labelled positive. The adjusted cut-off is lower, so it keeps hidden "
    "positives within reach at higher noise rates. The argument concerns an ideal model; finite-sample probabilities spill "
    "outside these limits. Likewise, a false positive is reachable only if ρ_{−} does not exceed the cut-off for observed "
    "positives, which the adjustment lowers to between 0.04 and 0.12 under symmetric noise here. The adjusted rule "
    "therefore gives up false positives in exchange for hidden positives. These conditions were not among the predeclared "
    "hypotheses.")
P.h("4.7 Evaluation and statistical analysis", 2)
P.p("Average precision (AP) is the primary metric. Precision, recall, F1, balanced accuracy and accuracy are reported at a "
    "threshold of 0.50, with ROC-AUC and the Brier score. A secondary analysis selects the F1-maximising threshold on the "
    "clean validation set. Filters are scored against the corruption mask by detection precision, recall and F1 and by the "
    "share of correct and corrupted rows removed in each true class. Differences between conditions are paired by seed, "
    "averaged over the conditions concerned, and tested with the corrected resampled t-test for repeated random splits "
    "(Nadeau & Bengio, 2003), using the test-to-training size ratio. Holm's correction covers the five contrasts with "
    "standard training for each dataset and metric. Average ranks (Demšar, 2006) are descriptive. Five seeds on one dataset "
    "are not independent datasets, so effect sizes and agreement between seeds are emphasised.")
P.h("4.8 Hypotheses", 2)
P.p("The following were recorded before the experiment was run:")
P.items([
    ("H1", "AP and recall fall as the noise rate rises, by amounts that differ between classifiers."),
    ("H2", "At equal nominal rates symmetric noise lowers AP more; at similar shares of corrupted rows one-sided noise lowers AP and recall more."),
    ("H3", "Less AP is retained under noise at 2% positives than at 20% positives."),
    ("H4a", "Class weighting does not raise AP, trades precision for recall at 0.50, and gives no F1 advantage with a tuned threshold."),
    ("H4b", "The 0.80 filter removes a larger share of correct positives than of correct negatives."),
    ("H4c", "The prior-adjusted filter gives higher AP than the 0.80 filter under noise."),
    ("H4d", "Prior-adjusted weighting gives higher AP than standard training under noise."),
    ("H5", "No classifier-strategy pair is the most consistent on both datasets.")])

P.h("5. Experimental Setup")
v = log["versions"]
P.p(f"The design contains {log['units']:,} experimental units (dataset, seed, training subset, noise condition and "
    f"classifier) and {log['result_rows']:,} evaluated models. All strategies within a unit share its training rows and "
    f"corrupted labels. Experiments ran in Python {v['python']} with scikit-learn {v['scikit-learn']}, cleanlab "
    f"{v['cleanlab']}, NumPy {v['numpy']} and SciPy {v['scipy']} on a two-core Intel i7-4600M laptop and took "
    f"{R.wall_minutes(log):.0f} minutes with four worker processes. Before the run, automated checks confirmed disjoint "
    "splits, realised flip rates within binomial tolerance, class weights computed from observed labels, and that the "
    "training routine receives neither clean labels, the corruption mask, nor validation or test data. After the run, AP "
    "recomputed from the stored test probabilities matched the recorded values. Figure 1 shows the workflow.")
P.figure("fig1_workflow", "Experimental workflow.", width=6.2)

R.results(P)
R.discussion(P)
R.conclusion(P)

P.h("Data and Code Availability")
P.p("Both datasets are public (https://doi.org/10.24432/C5F88Q and https://doi.org/10.24432/C5K306). Code, split "
    "indices, corruption masks, per-model results, run records, result tables and figures are available at "
    "https://github.com/Huzaifaaazhar/Label-Noise-Class-Imbalance. The notebook in that repository verifies the dataset "
    "checksums and regenerates the result tables and figures. Predicted test-set probabilities are not stored in the "
    "repository; running the notebook recreates them. The data are public and contain no direct identifiers, and no new "
    "data were collected.", justify=False)

P.h("References")
text = "\n".join(p.text for p in P.d.paragraphs) + "\n".join(c.text for t in P.d.tables for row in t.rows for c in row.cells)
entries, _ = reference_list(text)
for entry in entries:
    par = P.d.add_paragraph()
    par.paragraph_format.left_indent = Inches(0.35)
    par.paragraph_format.first_line_indent = Inches(-0.35)
    par.paragraph_format.space_after = Pt(3)
    par.add_run(entry).font.size = Pt(9.5)
print("references:", len(entries))
R.appendix(P)
P.save(str(OUT))
