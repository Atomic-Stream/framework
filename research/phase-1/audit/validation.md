# Validation record

**Date of audit:** 2026-12-28. This is a computational reproducibility check, not external or empirical validation.

## Tests performed

1. Reproduced all 7 archived experiments in fresh temporary directories using the shipped Python model files and Python 3.12.16. All 7,950 run rows and 91 configuration summary rows (8,041 CSV rows, 275,010 fields) matched originals, comparing keys (group, case, seed), fields, row membership and values; numeric rtol 1e-12, atol 1e-10. No mismatches. See `reproduction.json` and `reproduction.log`.
2. Executed exact original browser scheduling engine outside browser using Node 24.24, with one seed anchor altered to accept supplied seed. Checked every step in 243 dropdown configurations at original seed, then ran 26 sensitivity settings × 50 matched seeds = 1,300 rows. Grid testing is separate; may overlap sensitivity settings at same seed. Candidate conservation, release conservation, positive phase remainder, nonnegative per-resource availability/use/finite waits, daily capacity bounds and pre-release WIP cap passed. See `mini.log`, `../results/mini/cases.json`.
3. Independently parsed all raw CSVs and recomputed means, sample SDs, empirical P10/P90 (inclusive interpolation), min/max, selected accounting bounds, unique seed IDs, finite numeric values, aggregate output and matched release-count comparisons. All 9,250 records across 117 configurations passed the checks coded in `analyse.py`. Generated 3,531 summaries. See `independent-checks.log`, `../results/audit_aggregate.csv`, `../results/paired_differences.csv`. This is independent aggregation, not independent code implementation.
4. Manually compared manuscript tables and claims with raw/summary CSVs. The Council GIF is intentionally a single-seed demonstration; 40/50 12-Pair cases indicate Orchestrator as final-week constraint. Dedicated/cohort/shared topology sensitivity did not confirm a pooled backlog advantage. Hydra direct payroll tradeoff is conditional on equal full salaries.
5. Public package excludes private client ticket, history, calendar values, identifiers, customer data, and retrospective source exports. A client-name reference was removed from the HTML explanatory copy after the sensitivity run; the scheduling engine is unchanged. A prior retrospective model comparison did not consistently outperform a calendar baseline; no empirical prediction claim.

## Rerun

From the repository's `research/` directory:

```sh
python reproduce.py --jobs 3 --out audit/reproduction-fresh.json
node simulator/batch.js /tmp/atomic-mini-check
python analyse.py
```

Compare /tmp/atomic-mini-check/runs.csv to results/mini/runs.csv by case/seed and numeric values; minor floating-point formatting variation across engines is possible. `analyse.py` reads the archived sensitivity rows. To regenerate Mini outputs in place, run `node simulator/batch.js` before analysis. The model itself has no API, network or library dependencies. Figures and PDF require additional dependencies (see README).

## Remaining validation gaps

- No field holdout, external independent replication, peer review or actual customer-value assessment.
- No independent simulation implementation to detect shared coding assumptions.
- No actual LLM inference, agent personas, evaluation harness fault injection, defect ground truth or live-quality gates. Harness disruption is a fixed mechanical stress.
- Different modelling families, finite horizon and warm-start assumptions; no pooling of release totals.
- Exploratory scenarios chosen iteratively, no pre-registration, no statistical population inference. P10/P90 describes seed variation conditional on inputs.
- Only a subset of structural invariants is checked; code and specification can both be wrong in the same way.
- No claim that simulated resource dominance is the marginal throughput bottleneck; validate with a controlled capacity intervention and real process data.

See the paper and assumptions for the complete limitations and future prospective pilot.
