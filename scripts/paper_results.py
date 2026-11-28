"""Abstract, results, discussion and conclusion.  Tables come from tables.py (straight from the CSVs); the numbers
quoted in the prose are checked against the same CSVs by check_claims.py."""
from datetime import datetime

import tables as X
from paperlib import T

FIXED = X.fixed_sizes()


def wall_minutes(log):
    lines = log["wall_clock_log"]
    stamp = lambda line: datetime.strptime(line[:19], "%Y-%m-%d %H:%M:%S")
    total, start = 0.0, None
    for line in lines:
        if "start:" in line:
            start = stamp(line)
        elif "finished" in line and start:
            total, start = total + (stamp(line) - start).total_seconds() / 60, None
    return total


def abstract(P):
    P.h("Abstract")
    P.p("Purchase and subscription classifiers learn from logged outcomes that can be wrong, and the positive class is rare. "
        "This study compares six training strategies under symmetric and one-sided (positive-to-negative) label noise on "
        "two public datasets, UCI Online Shoppers (15.5% positive) and UCI Bank Marketing (11.7% positive), with logistic "
        "regression, random forests and gradient boosting over five stratified splits and clean test labels. At 30% noise, "
        "average precision (AP) fell by 0.103 and 0.062 under symmetric noise and by 0.029 and 0.010 under one-sided noise, "
        "while one-sided noise more than halved recall at a 0.50 threshold. At a fixed training size, models trained with 2% "
        "positives kept 67% and 69% of their clean AP under symmetric noise, against 91% and 92% with 20% positives. A "
        "fixed 0.80 confidence filter removed 19% and 38% of correctly labelled positives. Applying the same rule to "
        "probabilities restated under equal class priors reduced that loss to 2.0% and 2.5% and raised AP over the fixed filter "
        "by 0.010 and 0.007. Confident learning gave the largest AP gains under heavy symmetric noise and the prior-adjusted "
        "filter under heavy one-sided noise. Class weighting did not improve AP and gave no F1 advantage once the threshold "
        "was tuned. Mean AP gains of any strategy over standard training were at most 0.011.")
    P.p("**Keywords:** label noise; class imbalance; confident learning; noisy-label filtering; purchase prediction; tabular data",
        justify=False)


def results(P):
    P.h("6. Results")
    P.p("Values written as mean ± standard deviation are over five seeds. Intervals and p-values refer to paired seed-level "
        "differences under the corrected resampled t-test.")

    P.h("6.1 Clean-label baselines", 2)
    P.p("On clean labels, gradient boosting and random forests reach an AP of 0.737 and 0.729 on the shopping data and "
        "0.436 and 0.435 on the bank data; logistic regression reaches 0.616 and 0.398 (Table 3). A random ranking would "
        "score the positive share, 0.155 and 0.117. At the 0.50 threshold, recall on the bank data is low for all three "
        "classifiers (0.18 to 0.23).")
    P.table("Clean-label performance of standard training (test set; threshold 0.50)", X.baseline(),
            widths=[0.7, 1.15, 0.82, 0.82, 0.82, 0.82, 0.82, 0.82], size=7.5, align_first_left=True)

    P.h("6.2 Noise rate (RQ1)", 2)
    P.p("AP was below its clean value in 58 of 60 seed-level runs at 30% noise (Table 4, Figure 2). Averaged over "
        "classifiers, 30% symmetric noise cost 0.103 AP on the shopping data (95% CI 0.050 to 0.155, p = 0.006) and 0.062 "
        "on the bank data (0.046 to 0.078, p < 0.001). The losses under 30% one-sided noise were 0.029 (p = 0.016) and "
        "0.010 (p = 0.050). Gradient boosting was the most sensitive to symmetric noise, losing 22.9% and 19.2% of its clean "
        "AP, which is 0.113 and 0.065 more AP than logistic regression lost (both p < 0.005). One-sided noise mainly affected "
        "the decision at 0.50: mean recall fell from 0.481 to 0.222 and from 0.200 to 0.073, whereas 30% symmetric noise "
        "changed it by −0.058 and +0.010.")
    P.table("AP of standard training by noise rate", X.ap_by_rate(), widths=[0.75, 0.85, 0.75, 0.65, 0.65, 0.65, 0.65, 0.65, 0.9],
            size=7.5, note="LR: logistic regression; RF: random forest; HGB: histogram gradient boosting. Mean over five seeds.")
    P.figure("fig2_rq1_noise_severity", "AP of standard training against noise rate (mean ± s.d. over seeds).", width=6.4)

    P.h("6.3 Noise mechanism (RQ2)", 2)
    P.p("At equal nominal rates, symmetric noise cost more AP than one-sided noise at 20% and 30% on both datasets (Table 5). "
        "It also corrupts six to nine times as many rows at the same rate. Matching the share of corrupted rows (symmetric "
        "5% against one-sided 30%) reverses the order. One-sided noise then left AP lower by 0.024 on the shopping data "
        "(p = 0.071) and 0.006 on the bank data (p = 0.041), with the same sign in all five seeds, and recall lower by 0.265 "
        "and 0.129 (p < 0.001). By classifier, the AP gap was clearest for logistic regression on the shopping data (0.045, "
        "p = 0.009) and below 0.004 for random forests (Figure 3). On the bank data the matched one-sided condition corrupts "
        "fewer rows than the symmetric one, so that comparison is conservative.")
    P.table("Symmetric against one-sided noise, standard training, mean over classifiers", X.mechanism(),
            widths=[0.65, 1.25, 1.0, 1.35, 0.45, 1.35, 0.45], size=7.5,
            note="Negative ΔAP or Δrecall: symmetric noise is lower. The last row of each dataset compares similar shares of corrupted rows.")
    P.figure("fig3_rq2_matched_corruption", "Share of clean AP retained against the share of corrupted training rows.", width=6.4)

    P.h("6.4 Training prevalence (RQ3)", 2)
    P.p("With the training size fixed, moving from 20% to 2% positives lowered clean AP from 0.691 to 0.633 and from 0.422 to "
        "0.378. It also lowered the share of that AP retained under symmetric noise: averaged over the 10% and 30% rates, "
        "0.674 against 0.910 on the shopping data (difference −0.236, p = 0.002) and 0.694 against 0.921 on the bank data "
        "(−0.228, p = 0.007), with the same sign in every seed (Table 6, Figure 4). At 30% symmetric noise, models with 2% "
        "positives kept only 0.51 and 0.56 of their clean AP. Under one-sided noise, prevalence had no measurable effect "
        "(differences 0.001 and −0.006, p > 0.6).")
    P.table("Share of clean AP retained at a fixed training size, standard training, mean over classifiers", X.prevalence(),
            widths=[0.65, 1.15, 0.45, 0.85, 0.85, 0.85, 1.5, 0.45], size=7.5)
    P.figure("fig4_rq3_prevalence", "Share of clean AP retained at 2%, 5% and 20% positives with a fixed training size.", width=6.2)
    P.p("Strategy effects also depended on prevalence. At 2% positives the 0.80 filter lowered AP by 0.090 and 0.052 relative "
        "to standard training (p < 0.005). The two prior-adjusted strategies were the only ones with a positive mean change on "
        "both datasets (+0.007 to +0.018, positive in all five seeds; p between 0.03 and 0.08).")

    P.h("6.5 Training strategies (RQ4)", 2)
    P.p("Mean AP gains over standard training were small (Table 7, Figure 5). On the shopping data, confident learning (+0.011), the "
        "prior-adjusted filter (+0.011) and prior-adjusted weighting (+0.010) were positive in all seeds, with a "
        "Holm-adjusted p of 0.18. On the bank data, prior-adjusted weighting gained most (+0.006, Holm p = 0.052) and the 0.80 "
        "filter lost 0.004. Class weighting left AP unchanged (+0.001 and −0.002).")
    P.table("Strategy minus standard training, mean over noisy conditions", X.strategies(),
            widths=[1.45, 1.35, 0.5, 0.6, 0.55, 0.55, 0.6, 0.55, 0.5], size=7.2,
            note="W/T/L: conditions (mechanism × rate × classifier) with higher, similar (within 0.002) or lower AP. Brier is the level (lower is better).")
    P.figure("fig5_rq4_differences", "Paired differences from standard training with 95% corrected resampled-t intervals.", width=6.8)
    P.p("Under heavy noise the gains were larger and depended on the mechanism (Figure 6). At 30% symmetric noise, confident "
        "learning raised AP by 0.048 and 0.028 (p = 0.003), followed by prior-adjusted weighting (+0.039 and +0.021, "
        "p < 0.01). At 30% one-sided noise, the prior-adjusted filter was best (+0.024, p = 0.017; +0.007, p = 0.046) and the "
        "0.80 filter did not help. By classifier, gains came from gradient boosting and logistic regression; every strategy "
        "lowered random-forest AP on the shopping data (by 0.003 to 0.016).")
    P.figure("fig6_rq4_ap_by_strategy", "AP by training strategy and noise rate, natural prevalence, mean over classifiers.", width=6.4)
    P.p("At the 0.50 threshold, F1 differences were larger. Prior-adjusted weighting added 0.128 and 0.162, the most of any "
        "strategy, and was ahead of standard training in all 24 conditions on each dataset. Most of this is a shift of the "
        "effective threshold: recall rose by 0.23 and 0.20 while precision fell by 0.10 and 0.14. With the threshold tuned on "
        "clean validation data, no strategy changed mean F1 by more than 0.015. Prior-adjusted weighting stayed ahead of "
        "standard training (+0.014, Holm p = 0.066; +0.005, Holm p = 0.021), and class weighting gave no gain (+0.007, Holm "
        "p = 0.31; −0.005, Holm p = 0.006). Class weighting also worsened the Brier score (0.137 against 0.094; 0.183 against "
        "0.097), while confident learning gave the lowest values (0.086 and 0.091). Class weighting had the highest recall in "
        "every condition, and under one-sided noise every strategy lost recall as the rate rose (Figure 7).")
    P.figure("fig7_rq4_recall_by_strategy", "Positive-class recall at 0.50 by training strategy and noise rate.", width=6.4)

    P.h("6.6 What the filters remove", 2)
    P.p("The three filters removed different rows (Table 8, Figure 8). The 0.80 filter removed 19.0% and 38.5% of correctly "
        "labelled positives but 0.3% and under 0.1% of correct negatives; on clean data it removed 22.7% and 49.7% of all "
        "positives. It found 10.5% and 0.8% of the positives that had been mislabeled as negative. Confident learning had the "
        "highest detection F1 (0.43 and 0.35) but removed 19.1% and 39.6% of correct positives. The prior-adjusted filter "
        "removed 2.0% and 2.5% of correct positives and found the largest share of hidden positives (40.6% and 23.2%), at the "
        "cost of 2.8% and 2.4% of correct negatives. It found few false positives (8.6% and 0.6%, against 79% and 76% for "
        "confident learning).")
    P.table("Filter behaviour over the noisy conditions of the main experiment", X.detection(),
            widths=[0.65, 1.35, 0.55, 0.65, 0.6, 0.7, 0.75, 0.75, 0.8], size=7.2)
    P.figure("fig8_filter_diagnostics", "Mean number of training rows flagged by each filter, by true class and corruption status.",
             width=6.8)
    P.p("This pattern agrees with Section 4.6 (confusion counts for representative conditions are in Table 11, Appendix). Under 30% symmetric noise the two threshold filters flagged at most 1.3% of "
        "rows, while confident learning flagged 22% to 25%. Under 30% one-sided noise the 0.80 rule found 4.2% and 0.1% of "
        "the hidden positives and the prior-adjusted rule 44.5% and 29.3%. Prior-adjusted weighting, which removes nothing, "
        "gave mislabeled positives a mean weight of 0.36 to 0.42 on the shopping data and 0.59 to 0.63 on the bank data under "
        "one-sided noise, against 0.99 to 1.03 for correctly labelled rows.")

    P.h("6.7 Consistency and cost (RQ5)", 2)
    P.p("Gradient boosting with confident learning had the best mean AP rank on both datasets (2.6 and 2.3 of 18 combinations; "
        "Table 9), followed by gradient boosting with prior-adjusted weighting (2.8 and 2.4). On F1 at 0.50 the latter ranked "
        "first (2.2 and 1.4), with a worst-case shortfall of 0.032 and 0.022. The strategies that need out-of-fold probabilities took "
        "2.8 to 4.6 times as long to fit as standard training.")
    P.table("The four most consistent classifier and strategy pairs per dataset (nine noise conditions)", X.consistency(),
            widths=[0.7, 1.25, 1.6, 0.65, 0.9, 0.75, 0.85], size=7.5)


def discussion(P):
    P.h("7. Discussion")
    P.h("7.1 Interpretation", 2)
    P.p("The harmful mechanism depends on the measure. At the same nominal rate, symmetric noise damages ranking more because "
        "it corrupts far more rows. Per corrupted row, losing positives is worse, above all for recall at a fixed threshold, "
        "which agrees with results on fraud data where positives mislabeled as negatives were the most damaging (Kennedy et "
        "al., 2021; Johnson et al., 2023).")
    P.p("The prevalence effect follows from Equation 1. At 2% positives, 10% symmetric noise makes 84% of the observed "
        "positives false, against 31% at 20% positives. One-sided noise creates no false positives, and no prevalence effect "
        "appeared under it.")
    P.p("A fixed confidence threshold treats unequal classes equally. Because probabilities for the rare class are low, the "
        "0.80 rule mostly deleted correct positives, the failure described for deep networks by Huang et al. (2022) and linked "
        "to minority under-confidence by Chibane et al. (2026). Restating the probabilities under equal priors removes most of "
        "that loss and brings hidden positives within reach. It also moves the cut-off for observed positives so low that "
        "false positives are rarely found, which is why the prior-adjusted filter led only under one-sided noise. Confident "
        "learning finds both kinds of error but still removed as many correct positives as the 0.80 rule.")
    P.p("Class weighting changed where the decision falls, not how well cases are ranked, as expected from cost-sensitive "
        "theory (Elkan, 2001) and consistent with findings for resampling corrections of logistic risk models (van den "
        "Goorbergh et al., 2022). A similar reading applies to much "
        "of the F1 gain of the other strategies at 0.50.")
    P.h("7.2 Practical implications", 2)
    P.bullets([
        "Report AP, or F1 at a validated threshold, in addition to any fixed-threshold score.",
        "Tune the threshold on a small verified sample before adding class weights.",
        "Do not filter a rare class with an absolute confidence threshold; inspect removed rows by class.",
        "Where errors go both ways at high rates, confident learning was the strongest choice; where outcomes are mainly "
        "missed, the prior-adjusted rules were."])
    P.h("7.3 Hypotheses", 2)
    P.p("Table 10 gives the outcome of each predeclared hypothesis.")
    P.table("Outcome of the predeclared hypotheses", [
        ["Hypothesis", "Outcome", "Main evidence"],
        ["H1 noise rate", "Supported for AP; recall fell mainly under one-sided noise", "58 of 60 runs below clean AP at 30%"],
        ["H2 mechanism", "Supported; small AP gap at matched corruption", "ΔAP 0.024 and 0.006; Δrecall 0.27 and 0.13"],
        ["H3 prevalence", "Supported for symmetric noise only", "Retention 0.67/0.69 against 0.91/0.92"],
        ["H4a class weighting", "Supported", "ΔAP +0.001, −0.002; no tuned-F1 gain"],
        ["H4b 0.80 filter", "Supported", "19.0% and 38.5% of correct positives removed"],
        ["H4c prior-adjusted filter", "Supported", "AP above 0.80 filter by 0.010 and 0.007, all seeds"],
        ["H4d prior-adjusted weighting", "Weakly supported", "+0.010 and +0.006; Holm p 0.18 and 0.052"],
        ["H5 no single best pair", "Not supported", "Boosting with confident learning ranked first on both"]],
        widths=[1.6, 2.5, 2.7], size=8)
    P.h("7.4 Limitations", 2)
    P.bullets([
        "Noise is synthetic and independent of the features. Real logging errors are likely to depend on device, browser or "
        "channel.",
        "Two public datasets and five splits of each do not establish behaviour on other retailers or banks; the bank records "
        "are ordered in time and the splits ignore that order.",
        "Classifier settings were fixed. Tuning could change classifier rankings and probability quality.",
        "A single threshold value (0.80) and one confident-learning variant were examined.",
        "The prior-adjusted rules were motivated by earlier exploratory runs. They were then tested on new seeds and on a "
        "dataset not used in those runs, but independent replication is needed.",
        "The tuned-threshold results assume a verified validation sample.",
        "With five seeds, p-values near 0.05 are weak evidence."])


def conclusion(P):
    P.h("8. Conclusion and Future Work")
    P.p("On two customer-response datasets, symmetric label noise reduced AP most per nominal rate, positive-to-negative noise "
        "was more harmful per corrupted row and sharply reduced recall, and a rarer positive class amplified symmetric noise "
        "at a fixed training size. A fixed 0.80 confidence filter removed a large part of the positive class. Restating "
        "probabilities under equal priors repaired that behaviour and gave the best results under heavy one-sided noise, but "
        "it did not exceed confident learning on average AP. No strategy recovered more than half of the AP lost to 30% "
        "symmetric noise, and class weighting offered nothing beyond a change of threshold.")
    P.p("Future work should combine class-wise adaptive thresholds with prior adjustment so that both kinds of error remain "
        "detectable, examine calibration of the out-of-fold model, use feature-dependent and naturally occurring label errors "
        "with verified labels, and evaluate time-ordered splits.")


def appendix(P):
    P.h("Appendix. Confusion matrices")
    t = T("t_confusion_matrices")
    names = {"none": "Clean", "symmetric": "Symmetric 30%", "one_sided": "One-sided 30%"}
    rows = [["Condition", "Strategy", "Shoppers TN / FP / FN / TP", "Bank TN / FP / FN / TP"]]
    for m in names:
        for s in X.S:
            cells = [t[(t.dataset == d) & (t.mechanism == m) & (t.strategy == s)].iloc[0] for d in X.D]
            rows.append([names[m], X.S[s], *(f"{c.tn:,} / {c.fp:,} / {c.fn:,} / {c.tp:,}" for c in cells)])
    first = t.iloc[0]
    P.table(f"Test confusion counts at threshold 0.50, {X.CLF[first.classifier].lower()}, seed {first.seed} (classifier chosen "
            "by clean-data AP of standard training; first seed)", rows, widths=[1.1, 1.7, 2.0, 2.0], size=7.5)
