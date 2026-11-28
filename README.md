# The Impact of Label Noise and Class Imbalance on Tabular Machine Learning

A controlled comparison of noisy-label remedies for purchase and subscription prediction.

| | |
|---|---|
| Course | Machine Learning for Data Science (DS5004) |
| Program | Masters in Data Science (MS-DS), Section 1A |
| University | National University of Computer and Emerging Sciences (FAST-NUCES), City Campus, Pakistan |
| Instructor and co-author | Mr Sohail Ahmed Malik |
| Student authors | Huzaifa Azhar, Khalil Ashraf |

Contact details are in [Authors.md](Authors.md).

## Contents

- [What the study asks](#what-the-study-asks)
- [Main findings](#main-findings)
- [Data](#data)
- [Method](#method)
- [Running it](#running-it)
- [Repository layout](#repository-layout)
- [Scripts](#scripts)
- [Study notes](#study-notes)
- [Limitations](#limitations)
- [References](#references)

## What the study asks

Business outcome labels can be wrong, and the class of interest is rare. A cleaning step that discards "suspicious" labels may then discard the rare class itself.

| | Research question |
|---|---|
| RQ1 | How does increasing training-label noise affect prediction of the positive class? |
| RQ2 | Do symmetric and one-sided (positive to negative) noise differ in their effect? |
| RQ3 | Does a rarer positive class make classifiers less robust to label noise? |
| RQ4 | Do class weighting, label filtering or reweighting improve on standard training? |
| RQ5 | Which classifier and training strategy perform most consistently across conditions? |

## Main findings

All values are on clean test labels, over five seeds. Where two numbers appear, they are Online Shoppers / Bank Marketing. AP means average precision.

- **Noise rate.** At 30% noise, AP fell by 0.103 / 0.062 under symmetric noise and by 0.029 / 0.010 under one-sided noise. One-sided noise cut mean recall at a 0.50 threshold from 0.481 to 0.222 and from 0.200 to 0.073.
- **Prevalence.** At a fixed training size and under symmetric noise, models trained with 2% positives kept 67% / 69% of their clean AP, against 91% / 92% with 20% positives. No prevalence effect appeared under one-sided noise.
- **A fixed 0.80 confidence filter** removed 19.0% / 38.5% of correctly labelled positives.
- **Applying the same rule to prior-adjusted probabilities** cut that loss to 2.0% / 2.5% and raised AP over the fixed filter by 0.010 / 0.007. It rarely found false positives (8.6% / 0.6%, against 79% / 76% for confident learning).
- **Heavy noise.** At 30% symmetric noise confident learning gained most (+0.048 / +0.028 AP). At 30% one-sided noise the prior-adjusted filter did (+0.024 / +0.007).
- **Class weighting** did not raise AP and gave no F1 advantage once the threshold was tuned.
- **Consistency.** Gradient boosting with confident learning had the best mean AP rank on both datasets (2.6 and 2.3 of 18 combinations).

**Gains over standard training are small, and the proposed rules do not beat confident learning on average AP.**

### Clean-label baselines (standard training, AP)

| Classifier | Online Shoppers | Bank Marketing |
|---|---|---|
| Logistic regression | 0.616 | 0.398 |
| Random forest | 0.729 | 0.435 |
| Gradient boosting | 0.737 | 0.436 |
| Random ranking (positive share) | 0.155 | 0.117 |

### Change in AP against standard training (mean over noisy conditions)

| Strategy | Code name | Shoppers ΔAP | Holm p | Bank ΔAP | Holm p |
|---|---|---|---|---|---|
| Class weighting | `ClassWeight` | +0.001 | 1.000 | −0.002 | 0.316 |
| Confidence filter (0.80) | `Conf80` | +0.001 | 1.000 | −0.004 | 0.125 |
| Confident learning filter | `CLFilter` | +0.011 | 0.184 | +0.005 | 0.316 |
| Prior-adjusted filter | `PACF` | +0.011 | 0.184 | +0.003 | 0.316 |
| Prior-adjusted weighting | `PACW` | +0.010 | 0.184 | +0.006 | 0.052 |

Standard training averaged 0.665 and 0.408. No difference is significant at 0.05 after Holm correction.

### What the filters removed (noisy conditions)

| Dataset | Filter | Rows flagged | Missed positives found | Correct positives removed | Correct negatives removed |
|---|---|---|---|---|---|
| Shoppers | Confidence (0.80) | 4.9% | 10.5% | 19.0% | 0.3% |
| Shoppers | Confident learning | 10.5% | 39.7% | 19.1% | 2.7% |
| Shoppers | Prior-adjusted | 3.6% | 40.6% | 2.0% | 2.8% |
| Bank | Confidence (0.80) | 5.6% | 0.8% | 38.5% | 0.0% |
| Bank | Confident learning | 10.3% | 16.9% | 39.6% | 1.3% |
| Bank | Prior-adjusted | 2.7% | 23.2% | 2.5% | 2.4% |

### Hypotheses (recorded before the run)

| Hypothesis | Outcome |
|---|---|
| H1: noise lowers AP and recall, differently by classifier | Supported for AP; recall fell mainly under one-sided noise |
| H2: symmetric noise hurts more per nominal rate, one-sided more per corrupted row | Supported; the AP gap at matched corruption is small |
| H3: less AP is retained at 2% than at 20% positives | Supported for symmetric noise only |
| H4a: class weighting does not raise AP | Supported |
| H4b: the 0.80 filter removes positives disproportionately | Supported |
| H4c: the prior-adjusted filter gives higher AP than the 0.80 filter | Supported (+0.010 and +0.007) |
| H4d: prior-adjusted weighting gives higher AP than standard training | Weakly supported (Holm p 0.18 and 0.052) |
| H5: no single classifier and strategy pair is most consistent on both datasets | Not supported |

The full wording is in [predeclared_protocol.md](results/experiment_logs/predeclared_protocol.md).

## Data

| Property | Online Shoppers | Bank Marketing |
|---|---|---|
| Records | 12,330 | 45,211 |
| Predictors (numeric / categorical) | 17 (10 / 7) | 15 (6 / 9) |
| Positive class | `Revenue` (purchase), 15.5% | `y` (term deposit), 11.7% |
| Training / validation / test | 8,631 / 1,849 / 1,850 | 31,647 / 6,782 / 6,782 |
| Source | [10.24432/C5F88Q](https://doi.org/10.24432/C5F88Q) | [10.24432/C5K306](https://doi.org/10.24432/C5K306) |

- Both come from the UCI Machine Learning Repository under CC BY 4.0. The downloaded archives are in [data/](data/), and the notebook checks their SHA-256 on every run.
- Credit: Sakar and Kastro (2018), *Online Shoppers Purchasing Intention Dataset*; Moro, Rita and Cortez (2014), *Bank Marketing*.
- Bank Marketing uses `bank-full.csv` with `duration` removed, because call duration is unknown before a call and nearly determines the outcome.
- The 125 identical records in the shopping data are kept; no removal rule was set in advance.

## Method

| Item | Setting |
|---|---|
| Seeds | 7, 17, 27, 37, 47 |
| Split | stratified 70 / 15 / 15, made before any intervention |
| Noise | training labels only: symmetric, or one-sided (positive to negative) |
| Main experiment | natural class share; noise 0, 5, 10, 20, 30% |
| Prevalence study | 2, 5, 20% positives at a fixed training size (6,300 and 17,500 rows); noise 0, 10, 30% |
| Preprocessing | median imputation and scaling; most-frequent imputation and one-hot encoding; fitted on training rows |
| Classifiers (not tuned) | logistic regression (C = 1); random forest (60 trees, at least 5 samples per leaf); histogram gradient boosting (100 iterations, learning rate 0.1, 31 leaves) |
| Out-of-fold folds | 3 |
| Primary metric | average precision |
| Secondary metrics | precision, recall, F1, balanced accuracy and accuracy at 0.50; ROC-AUC; Brier score; F1 at a validation-tuned threshold; filter detection scores |
| Inference | paired by seed, Nadeau–Bengio corrected resampled t-test, Holm correction over the five contrasts per dataset and metric |
| Size | 720 experimental units, 4,320 evaluated models |

### Training strategies

| Strategy | Definition |
|---|---|
| Standard | fit on the observed labels |
| Class weighting | inverse-frequency weights from the observed labels |
| Confidence filter (0.80) | drop a row if the class it is not labelled with has out-of-fold probability of at least 0.80 |
| Confident learning filter | drop rows flagged by `cleanlab.filter.find_label_issues`, pruning by noise rate |
| Prior-adjusted filter | the 0.80 rule applied to the adjusted probability *p\** |
| Prior-adjusted weighting | keep every row, weighted by *p\** of its observed label, rescaled to mean 1 |

The adjusted probability restates the out-of-fold probability *p* under equal class priors, where *q* is the share of observed positives in the training set:

$$p^{*} = \frac{p/q}{p/q + (1-p)/(1-q)}$$

Class-prior correction is well established. The study measures what this simple form achieves and makes no claim of priority.

## Running it

Tested on Windows 10 with Python 3.12.10, using an existing virtual environment. A run from a fresh clone has not been tested, and neither has macOS or Linux.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Then open [Label_Noise_Class_Imbalance_Pipeline.ipynb](Label_Noise_Class_Imbalance_Pipeline.ipynb) in VS Code or Jupyter with the `.venv` kernel and choose **Run All**. To run from the command line instead:

```powershell
$env:PYTHONUTF8 = "1"               # needed on Windows; the notebook contains non-ASCII text
jupyter execute Label_Noise_Class_Imbalance_Pipeline.ipynb
```

This runs the notebook and writes `results/`. Add `--inplace` to save the cell outputs into the notebook as well.

| Environment variable | Effect |
|---|---|
| `LNCI_QUICK_RUN=1` | smoke test on subsamples, written under `results/cache/quick` (about 5 minutes on the laptop below) |
| `LNCI_FORCE_RERUN=1` | recompute units even if cached |
| `LNCI_JOBS=n` | number of worker processes |

**Time.** The full run took about 40 minutes with four workers on a two-core Intel i7-4600M laptop. Finished units are cached in `results/cache/`, so an interrupted run resumes, and later runs take about two minutes.

**Note.** A full run overwrites the files in `results/`.

To check the numbers quoted in the paper against the result files:

```powershell
python scripts/check_claims.py      # 216 checks, 0 mismatches on the committed results
```

## Repository layout

```text
Label_Noise_Class_Imbalance_Pipeline.ipynb   the study: data, checks, experiment, tables, figures
requirements.txt                             pinned package versions
Authors.md                                   authors, course and instructor details
data/
  uci_online_shoppers/online_shoppers.zip
  uci_bank_marketing/bank_marketing.zip
results/
  experiment_logs/    predeclared protocol, progress log, run record (JSON)
  metrics/            experiment_runs.csv (4,320 rows), noise_log.csv
  splits/             split indices and corruption masks (.npz)
  tables/             33 summary tables (t_*.csv)
  figures/            9 figures (PNG and PDF)
  pilot_v1/           archive of an earlier pilot, superseded by this study
scripts/              builds and checks the manuscript
explanation/          notes on what was done and why (Word)
```

Not tracked: `results/cache/` and `results/predictions/` (test-set probabilities, about 130 MB). Running the notebook recreates both. The manuscript and its submission copies are not part of this repository.

In the result files, datasets are `uci` (Online Shoppers) and `bank`; classifiers are `LR`, `RF` and `HGB` (histogram gradient boosting); noise mechanisms are `none`, `symmetric` and `one_sided`; strategies use the code names above, plus `Standard`.

## Scripts

| Script | Purpose | Works from a clone |
|---|---|---|
| `check_claims.py` | recomputes the numbers and statements quoted in the paper from `results/` | yes |
| `paper_build.py` | writes the manuscript (Word) | no: needs the earlier draft in `submission/` |
| `paper_results.py` | abstract, results, discussion and conclusion text, used by `paper_build.py` | part of the builder |
| `tables.py` | manuscript tables, read from `results/tables` | part of the builder |
| `paperlib.py` | Word helpers | part of the builder |
| `refs.py` | reference list, with how each entry's details were checked | part of the builder |
| `format_paper.py` | typesets the A4 submission copy with title page and contents | no: needs the manuscript, the university logo and Windows fonts |

`paper_build.py` and `format_paper.py` overwrite their output files, including any edits made in Word.

## Study notes

| Document in [explanation/](explanation/) | Covers |
|---|---|
| 01 Project standing and gap analysis | the starting position and what had to be fixed |
| 02 Data acquisition and audit | downloads, checks and exclusions |
| 03 Methodology decisions | each choice fixed before the run, with its reason |
| 04 Execution log and verification | what ran, what went wrong, how outputs were checked |
| 05 Results and analysis | each question: measurement, outcome, and how far the conclusion goes |
| 06 Literature research and reference check | how the review was built and how each reference was checked |
| 07 Gap closure and next steps | open items and what the authors still need to do |

## Limitations

- Noise is synthetic and independent of the features. Real logging errors are likely to depend on device, browser or channel.
- Two public datasets and five splits of each do not establish behaviour on other retailers or banks. The bank records are ordered in time and the splits ignore that order.
- Classifier settings were fixed. Tuning could change rankings and probability quality.
- One threshold value (0.80) and one confident-learning variant were examined.
- The prior-adjusted rules were motivated by earlier exploratory runs. They were then tested on new seeds and a new dataset, but independent replication is needed.
- The tuned-threshold results assume a verified validation sample.
- With five seeds, p-values near 0.05 are weak evidence.

## References

The literature review is at the start of the notebook and its reference list at the end. The works the method rests on most:

- Menon, A. K., van Rooyen, B., Ong, C. S., & Williamson, R. C. (2015). Learning from corrupted binary labels via class-probability estimation. *ICML*.
- Nadeau, C., & Bengio, Y. (2003). Inference for the generalization error. *Machine Learning, 52*(3). <https://doi.org/10.1023/A:1024068626366>
- Northcutt, C. G., Jiang, L., & Chuang, I. L. (2021). Confident learning: Estimating uncertainty in dataset labels. *JAIR, 70*. <https://doi.org/10.1613/jair.1.12125>
- Huang, Y., Bai, B., Zhao, S., Bai, K., & Wang, F. (2022). Uncertainty-aware learning against label noise on imbalanced datasets. *AAAI, 36*(6). <https://doi.org/10.1609/aaai.v36i6.20654>
