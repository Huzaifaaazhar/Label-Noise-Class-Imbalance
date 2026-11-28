"""Every table of the manuscript, built straight from results/tables so no number is retyped."""
import numpy as np
import pandas as pd

from paperlib import RES, T

D = {"uci": "Online Shoppers", "bank": "Bank Marketing"}
SHORT = {"uci": "Shoppers", "bank": "Bank"}
CLF = {"LR": "Logistic regression", "RF": "Random forest", "HGB": "Gradient boosting"}
S = {"Standard": "Standard", "ClassWeight": "Class weighting", "Conf80": "Confidence filter (0.80)",
     "CLFilter": "Confident learning", "PACF": "Prior-adjusted filter", "PACW": "Prior-adjusted weighting"}
M = {"symmetric": "Symmetric", "one_sided": "One-sided"}


def fp(p):
    if pd.isna(p):
        return "–"
    return "<0.001" if p < 0.001 else f"{p:.3f}"


def signed(v, digits=3):
    return "–" if pd.isna(v) else f"{v:+.{digits}f}".replace("-", "−")


def ci(row, digits=3):
    if pd.isna(row.ci_low):
        return signed(row["mean"], digits)
    return f"{signed(row['mean'], digits)} [{signed(row.ci_low, digits)}, {signed(row.ci_high, digits)}]"


def fixed_sizes():
    npz = np.load(RES / "splits" / "split_indices.npz")
    return {d: len(npz[next(k for k in npz.files if k.startswith(f"prevalence|{d}|") and k.endswith("training_subset"))])
            for d in D}


def baseline():
    t = T("t_clean_baseline")
    rows = [["Dataset", "Classifier", "AP", "ROC-AUC", "Precision", "Recall", "F1", "Brier"]]
    t = t.set_index(["dataset", "classifier"])
    for d in D:
        for c in CLF:
            row = t.loc[(d, c)]
            rows.append([SHORT[d], CLF[c], row.AP, row["ROC-AUC"], row.Precision, row.Recall, row.F1, row.Brier])
    return rows


def ap_by_rate():
    t = T("t_rq1_ap_by_rate")
    rates = [c for c in t.columns if c.replace(".", "").isdigit()]
    rows = [["Dataset", "Noise", "Classifier", *(f"{float(c):.0%}" for c in rates), "Change at 30%"]]
    for _, r in t.iterrows():
        rows.append([SHORT[r.dataset], M[r.mechanism], r.classifier, *(r[c].split(" ±")[0] for c in rates),
                     signed(r["change at max rate (%)"], 1) + "%"])
    order = {"uci": 0, "bank": 1, "Shoppers": 0, "Bank": 1}
    return [rows[0]] + sorted(rows[1:], key=lambda r: (order[r[0]], r[1] != "Symmetric", ["LR", "RF", "HGB"].index(r[2])))


def mechanism():
    t = T("t_rq2_symmetric_minus_one_sided").set_index(["dataset", "metric", "comparison"])
    shares = T("t_rq2_realised_corruption").set_index(["dataset", "mechanism", "rate"])
    rows = [["Dataset", "Comparison", "Rows corrupted (sym. / one-sided)", "ΔAP (sym. − one-sided) [95% CI]", "p",
             "Δ recall [95% CI]", "p"]]
    for d in D:
        for comp, a, b in (("equal rate 10%", 0.10, 0.10), ("equal rate 30%", 0.30, 0.30), ("matched corruption", 0.05, 0.30)):
            ap, rec = t.loc[(d, "ap", comp)], t.loc[(d, "recall", comp)]
            label = {"equal rate 10%": "both 10%", "equal rate 30%": "both 30%", "matched corruption": "sym. 5% vs one-sided 30%"}[comp]
            share = f"{shares.loc[(d, 'symmetric', a), 'corrupted_row_share']:.1%} / {shares.loc[(d, 'one_sided', b), 'corrupted_row_share']:.1%}"
            rows.append([SHORT[d], label, share, ci(ap), fp(ap.p), ci(rec), fp(rec.p)])
    return rows


def prevalence():
    kept = T("t_rq3_retention")
    clean = T("t_rq3_clean_ap").set_index("dataset")
    prev = [c for c in kept.columns if c.endswith("%")]
    rows = [["Dataset", "Noise", "Rate", *(f"{p} positives" for p in prev), "Lowest − highest [95% CI]", "p"]]
    test = T("t_rq3_low_minus_high_prevalence", dtype={"rate": str}).set_index(["dataset", "mechanism", "rate", "classifier"])
    for d in D:
        rows.append([SHORT[d], "None (clean AP)", "0%", *(f"{clean.loc[d, p]:.3f}" for p in prev), "–", "–"])
        for _, r in kept[kept.dataset == d].sort_values(["mechanism", "rate"], ascending=[False, True]).iterrows():
            key = next(i for i in test.index if i[0] == d and i[1] == r.mechanism and i[3] == "all" and i[2] != "all"
                       and abs(float(i[2]) - r.rate) < 1e-9)
            row = test.loc[key]
            rows.append([SHORT[d], M[r.mechanism], f"{r.rate:.0%}", *(f"{r[p]:.3f}" for p in prev), ci(row), fp(row.p)])
    return rows


def strategies():
    t = T("t_rq4_strategy_vs_standard").set_index(["dataset", "metric", "strategy"])
    rows = [["Strategy", "ΔAP [95% CI]", "p (Holm)", "W/T/L", "ΔF1 at 0.50", "ΔRecall", "ΔPrecision", "ΔF1 tuned", "Brier"]]
    for d in D:
        std = t.loc[(d, "ap", "ClassWeight")]
        rows.append([f"**{D[d]}** (Standard: AP {std.standard:.3f}, F1 {t.loc[(d, 'f1', 'ClassWeight')].standard:.3f}, "
                     f"Brier {t.loc[(d, 'brier', 'ClassWeight')].standard:.3f})", "", "", "", "", "", "", "", ""])
        for s in list(S)[1:]:
            ap = t.loc[(d, "ap", s)]
            rows.append([S[s], ci(ap), fp(ap.p_holm), f"{ap.wins}/{ap.ties}/{ap.losses}", signed(t.loc[(d, "f1", s)]["mean"]),
                         signed(t.loc[(d, "recall", s)]["mean"]), signed(t.loc[(d, "precision", s)]["mean"]),
                         signed(t.loc[(d, "f1_valthr", s)]["mean"]), f"{t.loc[(d, 'brier', s)].level:.3f}"])
    return rows


def detection():
    t = T("t_detection_overall").set_index(["dataset", "strategy"])
    clean = T("t_detection_clean_data").set_index(["dataset", "strategy"])
    rows = [["Dataset", "Filter", "Rows flagged", "Detection precision", "Detection recall", "Missed positives found",
             "Correct positives removed", "Correct negatives removed", "Correct positives removed, clean data"]]
    for d in D:
        for s in ("Conf80", "CLFilter", "PACF"):
            r = t.loc[(d, s)]
            pct = lambda v: "–" if pd.isna(v) else f"{v:.1%}"
            rows.append([SHORT[d], S[s], pct(r.flagged_share), pct(r.det_precision), pct(r.det_recall), pct(r.flipped_pos_flag_rate),
                         pct(r.correct_pos_flag_rate), pct(r.correct_neg_flag_rate), pct(clean.loc[(d, s)].correct_pos_flag_rate)])
    return rows


def consistency(top=4):
    t = T("t_rq5_consistency")
    rows = [["Dataset", "Classifier", "Strategy", "Mean AP", "Mean AP rank (of 18)", "Worst AP rank", "Worst AP shortfall"]]
    for d in D:
        for r in t[t.dataset == d].nsmallest(top, "mean_AP_rank").itertuples():
            rows.append([SHORT[d], CLF[r.classifier], S[r.strategy], f"{r.mean_AP:.3f}", f"{r.mean_AP_rank:.1f}",
                         f"{r.worst_AP_rank:.0f}", f"{r.worst_AP_gap:.3f}"])
    return rows
