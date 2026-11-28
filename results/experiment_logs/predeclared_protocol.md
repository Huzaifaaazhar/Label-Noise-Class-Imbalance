# Predeclared protocol (code version lnci-3.0)

Written before the run it governs; compare this file's time stamp with the start line in `progress_<run hash>.log`.

## Why it replaces the earlier plan

A first design (code version lnci-2.1: three hyperparameter candidates, 5-fold filtering, 1,410 units) needed more
than five hours on the available 2-core laptop. It was stopped after about 60 units. None of its metrics were read.

## What had been seen when this was written

- The archived pilot (`results/pilot_v1/`), which showed confident learning removing 15-20% of correctly labelled
  purchases. This motivated a prior-adjusted filter.
- Smoke tests of the earlier code on 3,000-row subsamples (seeds 101 and 202). They showed both probability-threshold
  filters flagging very few rows under 30% symmetric noise. This motivated adding a threshold-free variant
  (prior-adjusted weighting).
- The seeds below were not used in the pilot or in any development run. Bank Marketing was not in the pilot.

## Frozen settings

| Item | Value |
|---|---|
| Datasets | UCI Online Shoppers; UCI Bank Marketing (`bank-full.csv`, `duration` removed) |
| Seeds | 7, 17, 27, 37, 47 |
| Split | stratified 70/15/15 |
| Main experiment | natural prevalence; noise 0, 5, 10, 20, 30% |
| Prevalence study | 2%, 5%, 20% positives at one fixed training size per dataset; noise 0, 10, 30% |
| Noise | symmetric and one-sided (1 to 0), training labels only |
| Classifiers (no tuning) | LR C=1; RF 60 trees, min leaf 5; HistGradientBoosting 100 iterations, learning rate 0.1, 31 leaves |
| Strategies | Standard; balanced class weighting; 0.80 confidence filter; confident learning filter; prior-adjusted filter; prior-adjusted weighting |
| Out-of-fold folds | 3 |
| Primary metric | average precision on the clean test set |
| Secondary | precision, recall, F1, balanced accuracy, accuracy at 0.50; ROC-AUC; Brier; F1 at a validation-tuned threshold; detection precision, recall, F1 |
| Inference | per-seed paired differences, Nadeau-Bengio corrected resampled t-test; Holm correction over the five strategy-versus-Standard contrasts per dataset and metric |

## Hypotheses

- **H1.** Average precision and recall fall as the noise rate rises; the size of the fall differs between classifiers.
- **H2.** At an equal nominal rate, symmetric noise lowers average precision more than one-sided noise. At a similar
  share of corrupted rows (symmetric 5% against one-sided 30%), one-sided noise lowers average precision and recall more.
- **H3.** The share of average precision retained under noise is lower at 2% positives than at 20% positives at the
  same training size.
- **H4a.** Class weighting does not raise average precision over standard training; it raises recall and lowers
  precision at 0.50, and gives no F1 advantage once the threshold is tuned on validation data.
- **H4b.** The 0.80 filter removes a larger share of correct positives than of correct negatives.
- **H4c.** The prior-adjusted filter removes fewer correct positives and finds more flipped positives than the 0.80
  filter (both follow from its construction below a 50% observed positive share, so they are not evidence), and its
  average precision is higher than that of the 0.80 filter under noise.
- **H4d.** Prior-adjusted weighting gives higher average precision than standard training under noise.
- **H5.** No classifier-strategy combination is the most consistent on both datasets.

Contradicted hypotheses are reported as contradicted.
