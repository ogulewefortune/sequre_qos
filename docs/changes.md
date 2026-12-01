# Update — more seeds, class results kept

Date: 1 December 2026  
Course: ESOF 4310 / ESOF 5333

This note is the change log for the simulator we presented in class. The model is the same. The sample of random seeds is larger, and the class numbers are still on disk.

## What changed

`run_experiments.py` now uses seeds **1 through 10** unless you pass `--seeds`.

The class run used seeds 1, 2, and 3 (93 simulations). Ten seeds is 310 simulations: the same four studies, each repeated ten times.

The 95% confidence interval was already a t interval with n−1 degrees of freedom. That formula did not need a code change. What changes is the critical value and the sample size:

| Sample | Degrees of freedom | t for a 95% interval |
|---|---|---|
| 3 seeds (class) | 2 | 4.303 |
| 10 seeds (new default) | 9 | 2.262 |

If the run-to-run scatter stays about the same, the intervals should be roughly **3.5 times narrower**. The means should move very little. The cells worth checking are the wide ones from the class tables: video and data delay at ρ = 0.9 and ρ = 1.1, and the E2 row at K = 200.

Nothing else in the experiment was retuned. Same link, same mixes, same buffer split (20/50/30), same DRR quanta (1000/2000/1500), same WFQ weights (2:4:3), same HMAC check, same 300 s duration and 10 s warm-up.

## What was not overwritten

`results/` is still the class run (seeds 1, 2, 3), including `tables.md`, the summary CSVs, and `fig_e1` through `fig_e4`.

A new run must use another output folder. The default `--out` is still `results`, and that would replace the class tables.

```bash
source .venv/bin/activate
python run_experiments.py --out results_10seeds
```

About 25–40 minutes. The first line of the log should read `seeds [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]`.

To reproduce the class run exactly:

```bash
python run_experiments.py --seeds 1 2 3 --out results
```

## How to compare tonight

Open `results/tables.md` next to `results_10seeds/tables.md` after the run finishes.

- Means for voice, video, and data delay and loss should stay close to the class numbers.
- The `±` term should shrink. That is the sampling change doing its job.
- Scheduler order should be unchanged: FIFO ties the classes together once the link is busy, SPQ protects voice and drops data, DRR and WFQ stay together on loss and fairness.

If a mean moves by more than the old confidence interval, treat that as a real shift and check the seed log before editing the report.

## Report and slides

Drafts, still based on the **3-seed** class numbers:

- `docs/secure_qos_ieee.tex` — IEEE conference paper. Compile on Overleaf with the five figures in `results/`.
- `docs/slides.html` — 12 slides. Open in a browser; arrow keys move.

Do not paste 10-seed intervals into the paper until `results_10seeds/` exists. The recommendation in those drafts is unchanged: DRR, K = 100, HMAC on.

## Environment

`.venv` was rebuilt with Python 3.11. The old environment pointed at a Homebrew Python 3.14 that is no longer installed. Activate it from the repo root before the run above. Dependencies are the same: numpy, pandas, scipy, matplotlib.
