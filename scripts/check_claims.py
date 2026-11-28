"""Recompute every number quoted in the manuscript prose from the result files; fail on any mismatch."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import warnings
import numpy as np
import pandas as pd
warnings.filterwarnings("ignore", category=pd.errors.PerformanceWarning)
from paperlib import RES, T

bad, n = [], 0


def check(name, actual, claimed, digits):
    """claimed must equal actual rounded to `digits` decimals."""
    global n
    n += 1
    if abs(round(float(actual) + 0.0, digits) - claimed) > 10 ** -(digits + 6):
        bad.append(f"{name}: text says {claimed}, files give {actual:.6f}")


def true(name, condition):
    global n
    n += 1
    if not condition:
        bad.append(f"{name}: condition is false")


D = ("uci", "bank")
audit = T("t_data_audit").set_index("dataset")
check("uci share", 100 * audit.loc["Online Shoppers", "positive share"], 15.5, 1)
check("bank share", 100 * audit.loc["Bank Marketing", "positive share"], 11.7, 1)

base = T("t_clean_baseline").set_index(["dataset", "classifier"])
m = lambda s: float(s.split(" ±")[0])
for d, c, v in (("uci", "HGB", .737), ("uci", "RF", .729), ("bank", "HGB", .436), ("bank", "RF", .435), ("uci", "LR", .616), ("bank", "LR", .398)):
    check(f"clean AP {d} {c}", m(base.loc[(d, c), "AP"]), v, 3)
rec = [m(base.loc[("bank", c), "Recall"]) for c in ("LR", "RF", "HGB")]
check("bank recall low", min(rec), .18, 2)
check("bank recall high", max(rec), .23, 2)

facts_runs = pd.read_csv(RES / "metrics" / "experiment_runs.csv")
main = facts_runs[facts_runs.experiment == "main"]
std = main[main.strategy == "Standard"].set_index(["dataset", "classifier", "seed"])
clean_ap = std[std.mechanism == "none"].ap
at30 = std[(std.rate == .3)]
true("58 of 60 below clean", (at30.ap < clean_ap.reindex(at30.index)).sum() == 58 and len(at30) == 60)

r1 = T("t_rq1_change_from_clean").set_index(["dataset", "mechanism", "metric", "rate"])
for d, mech, loss in (("uci", "symmetric", .103), ("bank", "symmetric", .062), ("uci", "one_sided", .029), ("bank", "one_sided", .010)):
    check(f"loss {d} {mech}", -r1.loc[(d, mech, "ap", .3), "mean"], loss, 3)
row = r1.loc[("uci", "symmetric", "ap", .3)]
check("ci lo", -row.ci_high, .050, 3); check("ci hi", -row.ci_low, .155, 3); check("p", row.p, .006, 3)
row = r1.loc[("bank", "symmetric", "ap", .3)]
check("ci lo bank", -row.ci_high, .046, 3); check("ci hi bank", -row.ci_low, .078, 3); true("p<0.001", row.p < .001)
check("p one uci", r1.loc[("uci", "one_sided", "ap", .3), "p"], .016, 3)
check("p one bank", r1.loc[("bank", "one_sided", "ap", .3), "p"], .050, 3)
t = T("t_rq1_ap_by_rate").set_index(["dataset", "mechanism", "classifier"])
check("hgb uci", -t.loc[("uci", "symmetric", "HGB"), "change at max rate (%)"], 22.9, 1)
check("hgb bank", -t.loc[("bank", "symmetric", "HGB"), "change at max rate (%)"], 19.2, 1)
c = T("t_rq1_classifier_differences").set_index(["dataset", "mechanism", "contrast"])
for d, v in (("uci", .113), ("bank", .065)):
    row = c.loc[(d, "symmetric", "AP loss of HGB minus AP loss of LR")]
    check(f"hgb-lr {d}", row["mean"], v, 3); true("p<0.005", row.p < .005)
for d, a, b in (("uci", .481, .222), ("bank", .200, .073)):
    check(f"recall clean {d}", r1.loc[(d, "one_sided", "recall", .3), "clean"], a, 3)
    check(f"recall noisy {d}", r1.loc[(d, "one_sided", "recall", .3), "noisy"], b, 3)
    true("more than halved", b < a / 2)
check("sym recall uci", r1.loc[("uci", "symmetric", "recall", .3), "mean"], -.058, 3)
check("sym recall bank", r1.loc[("bank", "symmetric", "recall", .3), "mean"], .010, 3)

r2 = T("t_rq2_symmetric_minus_one_sided").set_index(["dataset", "metric", "comparison"])
for d in D:
    for rate in ("20%", "30%"):
        true(f"sym worse {d} {rate}", r2.loc[(d, "ap", f"equal rate {rate}"), "ci_high"] < 0)
shares = T("t_rq2_realised_corruption").set_index(["dataset", "mechanism", "rate"]).corrupted_row_share
ratios = [shares[(d, "symmetric", .3)] / shares[(d, "one_sided", .3)] for d in D]
true("six to nine times", 6 <= min(ratios) and max(ratios) < 9)
for d, ap, p, recall in (("uci", .024, .071, .265), ("bank", .006, .041, .129)):
    row = r2.loc[(d, "ap", "matched corruption")]
    check(f"matched AP {d}", row["mean"], ap, 3); check("p", row.p, p, 3); true("5 seeds", row.seeds_positive == 5)
    row = r2.loc[(d, "recall", "matched corruption")]
    check(f"matched recall {d}", row["mean"], recall, 3); true("p<.001", row.p < .001)
mc = T("t_rq2_matched_by_classifier").set_index(["dataset", "classifier"])
check("lr uci matched", mc.loc[("uci", "LR"), "mean"], .045, 3); check("p", mc.loc[("uci", "LR"), "p"], .009, 3)
true("rf below .004", all(abs(mc.loc[(d, "RF"), "mean"]) < .004 for d in D))

clean_prev = T("t_rq3_clean_ap").set_index("dataset")
for d, lo, hi in (("uci", .633, .691), ("bank", .378, .422)):
    check(f"clean 2% {d}", clean_prev.loc[d, "2%"], lo, 3); check(f"clean 20% {d}", clean_prev.loc[d, "20%"], hi, 3)
r3 = T("t_rq3_low_minus_high_prevalence", dtype={"rate": str}).set_index(["dataset", "mechanism", "rate", "classifier"])
for d, lo, hi, diff, p in (("uci", .674, .910, -.236, .002), ("bank", .694, .921, -.228, .007)):
    row = r3.loc[(d, "symmetric", "all", "all")]
    check(f"ret low {d}", row["retention low"], lo, 3); check(f"ret high {d}", row["retention high"], hi, 3)
    check("diff", row["mean"], diff, 3); check("p", row.p, p, 3); true("all seeds", row.seeds_positive == 0)
    check("abstract low", 100 * row["retention low"], round(100 * lo), 0)
    check("abstract high", 100 * row["retention high"], round(100 * hi), 0)
for d, v in (("uci", .51), ("bank", .56)):
    check(f"30% retention {d}", r3.loc[(d, "symmetric", "0.3", "all"), "retention low"], v, 2)
for d, v in (("uci", .001), ("bank", -.006)):
    row = r3.loc[(d, "one_sided", "all", "all")]
    check(f"one-sided diff {d}", row["mean"], v, 3); true("p>.6", row.p > .6)
bp = T("t_rq3_strategies_by_prevalence").set_index(["dataset", "metric", "strategy", "prevalence"])
for d, v in (("uci", -.090), ("bank", -.052)):
    check(f"conf80 2% {d}", bp.loc[(d, "ap", "Conf80", "2%"), "mean"], v, 3); true("p<.005", bp.loc[(d, "ap", "Conf80", "2%"), "p"] < .005)
two = bp.xs(("ap", "2%"), level=("metric", "prevalence"))
positive_both = [s for s in ("ClassWeight", "Conf80", "CLFilter", "PACF", "PACW") if (two.xs(s, level="strategy")["mean"] > 0).all()]
true("only adjusted positive at 2%", positive_both == ["PACF", "PACW"])
adj = two[two.index.get_level_values("strategy").isin(["PACF", "PACW"])]
check("2% min", adj["mean"].min(), .007, 3); check("2% max", adj["mean"].max(), .018, 3)
true("all five seeds", (adj.seeds_positive == 5).all()); check("p min", adj.p.min(), .03, 2); check("p max", adj.p.max(), .08, 2)

r4 = T("t_rq4_strategy_vs_standard").set_index(["dataset", "metric", "strategy"])
v = lambda d, met, s, col="mean": r4.loc[(d, met, s), col]
for s, x in (("CLFilter", .011), ("PACF", .011), ("PACW", .010)):
    check(f"uci AP {s}", v("uci", "ap", s), x, 3); check("holm", v("uci", "ap", s, "p_holm"), .18, 2); true("5/5", v("uci", "ap", s, "seeds_positive") == 5)
check("bank PACW", v("bank", "ap", "PACW"), .006, 3); check("holm", v("bank", "ap", "PACW", "p_holm"), .052, 3)
check("bank conf80", v("bank", "ap", "Conf80"), -.004, 3)
check("cw uci", v("uci", "ap", "ClassWeight"), .001, 3); check("cw bank", v("bank", "ap", "ClassWeight"), -.002, 3)
true("max mean AP gain 0.011", round(r4.xs("ap", level="metric")["mean"].max(), 3) == .011)
bc = T("t_rq4_by_noise_condition").set_index(["dataset", "metric", "mechanism", "rate", "strategy"])
g = lambda d, mech, s, col="mean": bc.loc[(d, "ap", mech, .3, s), col]
check("CL sym uci", g("uci", "symmetric", "CLFilter"), .048, 3); check("CL sym bank", g("bank", "symmetric", "CLFilter"), .028, 3)
true("p .003", all(round(g(d, "symmetric", "CLFilter", "p"), 3) == .003 for d in D))
check("PACW sym uci", g("uci", "symmetric", "PACW"), .039, 3); check("PACW sym bank", g("bank", "symmetric", "PACW"), .021, 3)
true("p<.01", all(g(d, "symmetric", "PACW", "p") < .01 for d in D))
for d, x, p in (("uci", .024, .017), ("bank", .007, .046)):
    check(f"PACF one {d}", g(d, "one_sided", "PACF"), x, 3); check("p", g(d, "one_sided", "PACF", "p"), p, 3)
for d in D:
    for mech, best in (("symmetric", "CLFilter"), ("one_sided", "PACF")):
        vals = bc.loc[(d, "ap", mech, .3)]["mean"]
        true(f"best at 30% {d} {mech}", vals.idxmax() == best)
true("conf80 does not help one-sided 30", all(g(d, "one_sided", "Conf80") <= 0 for d in D))
clf = T("t_rq4_by_classifier").set_index(["dataset", "metric", "classifier", "strategy"])
rf = clf.loc[("uci", "ap", "RF")]["mean"]
true("rf all negative", (rf < 0).all()); check("rf min", -rf.max(), .003, 3); check("rf max", -rf.min(), .016, 3)
for d, f1, recall, precision in (("uci", .128, .23, -.10), ("bank", .162, .20, -.14)):
    check(f"PACW F1 {d}", v(d, "f1", "PACW"), f1, 3); true("24 wins", v(d, "f1", "PACW", "wins") == 24)
    true("largest F1", r4.loc[(d, "f1")]["mean"].idxmax() == "PACW")
    check("recall", v(d, "recall", "PACW"), recall, 2); check("precision", v(d, "precision", "PACW"), precision, 2)
true("tuned F1 <= .015", r4.xs("f1_valthr", level="metric")["mean"].abs().max() <= .015)
check("PACW tuned uci", v("uci", "f1_valthr", "PACW"), .014, 3); check("holm", v("uci", "f1_valthr", "PACW", "p_holm"), .066, 3)
check("PACW tuned bank", v("bank", "f1_valthr", "PACW"), .005, 3); check("holm", v("bank", "f1_valthr", "PACW", "p_holm"), .021, 3)
check("cw tuned uci", v("uci", "f1_valthr", "ClassWeight"), .007, 3); check("holm", v("uci", "f1_valthr", "ClassWeight", "p_holm"), .31, 2)
check("cw tuned bank", v("bank", "f1_valthr", "ClassWeight"), -.005, 3); check("holm", v("bank", "f1_valthr", "ClassWeight", "p_holm"), .006, 3)
for d, cw, s, cl in (("uci", .137, .094, .086), ("bank", .183, .097, .091)):
    check("brier cw", v(d, "brier", "ClassWeight", "level"), cw, 3); check("brier std", v(d, "brier", "ClassWeight", "standard"), s, 3)
    check("brier cl", v(d, "brier", "CLFilter", "level"), cl, 3); true("cl lowest", r4.loc[(d, "brier")]["level"].idxmin() == "CLFilter")

det = T("t_detection_overall").set_index(["dataset", "strategy"])
clean_det = T("t_detection_clean_data").set_index(["dataset", "strategy"])
pct = lambda d, s, col: 100 * det.loc[(d, s), col]
check("conf pos uci", pct("uci", "Conf80", "correct_pos_flag_rate"), 19.0, 1); check("conf pos bank", pct("bank", "Conf80", "correct_pos_flag_rate"), 38.5, 1)
check("conf neg uci", pct("uci", "Conf80", "correct_neg_flag_rate"), .3, 1); true("bank neg < .1", pct("bank", "Conf80", "correct_neg_flag_rate") < .1)
check("clean conf uci", 100 * clean_det.loc[("uci", "Conf80"), "correct_pos_flag_rate"], 22.7, 1)
check("clean conf bank", 100 * clean_det.loc[("bank", "Conf80"), "correct_pos_flag_rate"], 49.7, 1)
check("conf found uci", pct("uci", "Conf80", "flipped_pos_flag_rate"), 10.5, 1); check("conf found bank", pct("bank", "Conf80", "flipped_pos_flag_rate"), .8, 1)
check("cl f1 uci", det.loc[("uci", "CLFilter"), "det_f1"], .43, 2); check("cl f1 bank", det.loc[("bank", "CLFilter"), "det_f1"], .35, 2)
true("cl highest f1", all(det.loc[d].det_f1.idxmax() == "CLFilter" for d in D))
check("cl pos uci", pct("uci", "CLFilter", "correct_pos_flag_rate"), 19.1, 1); check("cl pos bank", pct("bank", "CLFilter", "correct_pos_flag_rate"), 39.6, 1)
for d, removed, found, neg, fp, cl_fp in (("uci", 2.0, 40.6, 2.8, 8.6, 79), ("bank", 2.5, 23.2, 2.4, .6, 76)):
    check("pacf pos", pct(d, "PACF", "correct_pos_flag_rate"), removed, 1); check("pacf found", pct(d, "PACF", "flipped_pos_flag_rate"), found, 1)
    true("largest hidden", det.loc[d].flipped_pos_flag_rate.idxmax() == "PACF")
    check("pacf neg", pct(d, "PACF", "correct_neg_flag_rate"), neg, 1); check("pacf fp", pct(d, "PACF", "flipped_neg_flag_rate"), fp, 1)
    check("cl fp", pct(d, "CLFilter", "flipped_neg_flag_rate"), cl_fp, 0)
con = T("t_proposed_contrasts").set_index(["dataset", "metric", "contrast"])
for d, x in (("uci", .010), ("bank", .007)):
    row = con.loc[(d, "ap", "PACF - Conf80")]
    check(f"PACF-Conf {d}", row["mean"], x, 3); true("p<.02 all seeds", row.p < .02 and row.seeds_positive == 5)
dc = T("t_detection_by_condition").set_index(["dataset", "mechanism", "rate", "strategy"])
flag = [dc.loc[(d, "symmetric", .3, s), "flagged_share"] for d in D for s in ("Conf80", "PACF")]
true("threshold filters <=1.3%", max(flag) <= .0135)
cl = [100 * dc.loc[(d, "symmetric", .3, "CLFilter"), "flagged_share"] for d in D]
check("cl flag min", min(cl), 22, 0); check("cl flag max", max(cl), 25, 0)
for d, a, b in (("uci", 4.2, 44.5), ("bank", .1, 29.3)):
    check("one-sided conf", 100 * dc.loc[(d, "one_sided", .3, "Conf80"), "flipped_pos_flag_rate"], a, 1)
    check("one-sided pacf", 100 * main[(main.dataset == d) & (main.mechanism == "one_sided") & (main.rate == .3) & (main.strategy == "PACF")].flipped_pos_flag_rate.mean(), b, 1)
w = T("t_pacw_mean_weights").set_index(["dataset", "mechanism", "rate"])
for d, lo, hi in (("uci", .36, .42), ("bank", .59, .63)):
    x = main[(main.dataset == d) & (main.mechanism == "one_sided") & (main.strategy == "PACW")].groupby("rate").flipped_pos_weight.mean()
    check("weight lo", x.min(), lo, 2); check("weight hi", x.max(), hi, 2)
cw = w.xs("one_sided", level="mechanism")[["correct_pos_weight", "correct_neg_weight"]]
check("correct w lo", cw.min().min(), .99, 2); check("correct w hi", cw.max().max(), 1.03, 2)

reach = T("t_analytic_reach")
adj = reach[reach.mechanism == "symmetric"]["adjusted: flag label 1 if p <="]
check("adj cut lo", adj.min(), .04, 2); check("adj cut hi", adj.max(), .12, 2)
con2 = 0.1 * 0.98 / (0.1 * 0.98 + 0.9 * 0.02), 0.1 * 0.8 / (0.1 * 0.8 + 0.9 * 0.2)
check("contamination 2%", 100 * con2[0], 84, 0); check("contamination 20%", 100 * con2[1], 31, 0)

q = T("t_rq5_consistency").set_index(["dataset", "classifier", "strategy"])
for d, a, b, f in (("uci", 2.6, 2.8, 2.2), ("bank", 2.3, 2.4, 1.4)):
    check("hgb cl rank", q.loc[(d, "HGB", "CLFilter"), "mean_AP_rank"], a, 1); check("hgb pacw rank", q.loc[(d, "HGB", "PACW"), "mean_AP_rank"], b, 1)
    sub = q.loc[d]
    true("cl first AP", sub.mean_AP_rank.idxmin() == ("HGB", "CLFilter")); true("pacw second", sub.mean_AP_rank.nsmallest(2).index[1] == ("HGB", "PACW"))
    true("pacw first F1", sub.mean_F1_rank.idxmin() == ("HGB", "PACW")); check("f1 rank", sub.mean_F1_rank.min(), f, 1)
    cond = main.groupby(["dataset", "mechanism", "rate", "classifier", "strategy"]).f1.mean()
    gap = cond.groupby(["dataset", "mechanism", "rate"]).transform("max") - cond
    check("worst F1 gap", gap.loc[(d, slice(None), slice(None), "HGB", "PACW")].max(), {"uci": .032, "bank": .022}[d], 3)
rt = T("t_runtime_median_seconds").set_index(["dataset", "classifier"])
ratio = rt[["Conf80", "CLFilter", "PACF", "PACW"]].div(rt.Standard, axis=0)
check("runtime lo", ratio.min().min(), 2.8, 1); check("runtime hi", ratio.max().max(), 4.6, 1)

for d in D:
    lost = -r1.loc[(d, "symmetric", "ap", .3), "mean"]
    true("nobody recovers more than half", max(g(d, "symmetric", s) for s in ("ClassWeight", "Conf80", "CLFilter", "PACF", "PACW")) < lost / 2)
cond = main.groupby(["dataset", "mechanism", "rate", "strategy"]).recall.mean().unstack()
true("class weighting highest recall everywhere", (cond.idxmax(axis=1) == "ClassWeight").all())
for d in D:
    one = cond.loc[(d, "one_sided")]
    true(f"all lose recall one-sided {d}", (one.loc[.3] < cond.loc[(d, "none", 0.0)]).all())
print(f"{n} checks, {len(bad)} mismatches")
for line in bad:
    print("  ", line)
sys.exit(1 if bad else 0)
