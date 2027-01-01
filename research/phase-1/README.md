# Atomic Stream | Simulation research

**Review draft v0.1, 28 December 2026.** A synthetic, exploratory stress test of the Atomic Stream operating model. No real client records, API calls or employee personas. The results are computationally reproducible but **not empirically validated**.

- [Working paper (PDF)](Atomic-Stream-Research-Working-Paper.pdf) · [Editable manuscript](paper.md)
- [Technical assumptions and definitions](assumptions.md)
- [Validation record](audit/validation.md) · [Machine-readable rerun report](audit/reproduction.json)
- [Evidence-to-framework proposals](framework-proposals.md)
- [Interactive loop simulator](simulator/index.html) (download and open locally; a hosted GitHub Pages copy can provide live interactivity)
- [Mini sensitivity summary](results/mini/summary.csv) · [Independent aggregate](results/audit_aggregate.csv) · [Matched differences](results/paired_differences.csv)

## Main findings, conditional on model inputs

- 5-Pair Mini, 20h → 4h assumed build effort: mean 89.1 → 138.7 releases/12 weeks; the dominant trailing-week constraint moves from Dev to PO (50/50 at each extreme).
- PO isolated work-sharing case: targeted Dev help improves mean 237.46 → 255.81 releases with equal headcount, +7.7%. Results change with service mix and assistance costs.
- Council adaptive decision capacity reduces late review and improves releases as compared with fixed/coverage policies, under modeled requirements. Decision correctness untested.
- Stream size: 12 Pairs yield mean 205.14 releases. Shared Orchestrator dominates 40/50 runs, Council 10/50. At 15 Pairs, mean output plateaus. No universal size limit.
- Hydra: full reduced-week, two-person-per-role roster raises releases 223.26 → 245.16 (+9.8%); at equal full salaries, direct Pair payroll doubles. No health or ROI proof.
- Shared/cohort build backlog does not beat dedicated ownership on mean releases in the Mini sensitivity cases with modeled context costs.

## Reproducibility

Python 3.11+ (tested 3.12.16), standard library only for simulations and analysis. Node 18+ (tested 24.24) for the Mini batch harness. From this directory:

```bash
python reproduce.py --jobs 3 --out audit/reproduction-fresh.json
node simulator/batch.js /tmp/atomic-mini-check
python analyse.py
```

The Python rerun runs all seven studies in disposable directories and compares the stored CSVs. Expect a few minutes on a laptop. Use `--study flow-AE` to test one. All 7,950 archived detailed rows and 91 summary rows matched within numeric tolerances. Additional 1,300 Mini sensitivity runs across 26 scenarios; 243 dropdown configurations checked at the original seed. To update the Mini result files, run `node simulator/batch.js` without an output argument and then `python analyse.py`. No dependencies beyond the simulation runtimes. 

To regenerate figures and the PDF, install Matplotlib, ReportLab, Pillow, DejaVu fonts and Pandoc, then run `python figures.py` and `python build_paper.py`. The PDF is rendered from the Markdown via Pandoc JSON. Exact PDF metadata or line breaks may vary by software and fonts. 

## Directory map

| Path | Meaning |
|---|---|
| `models/flow/` | A-E and separate build-effort experiments |
| `models/council/` | Early stress, guide-aligned and adaptive review |
| `models/po/` | Isolated PO workload and alternate assignments |
| `models/hydra/` | Roster, absence, communication and coverage |
| `simulator/` | Mini HTML and Node batch extraction of exact embedded engine |
| `results/<family>/` | Synthetic per-run and summary CSVs |
| `results/audit_aggregate.csv` | Per-config metric statistics independently derived |
| `results/paired_differences.csv` | Matched-seed release differences, explicit control, mean, SD, P10/P90, min/max and wins |
| `audit/` | Rerun results, integrity checks and validation record |

The four detailed Python model families differ in unit definitions, calendar, review and release rules. The compact simulator is yet another representation. Do not aggregate their absolute throughput or treat Monte Carlo runs as observations from real companies. The code defines exact assumptions for each model.

## Citation and licensing

Proposed citation: Waanders, J. (2026). *When development stops being the bottleneck: A simulation-based stress test of the Atomic Stream operating model*. Working paper v0.1. No DOI or publication venue is assigned.

Proposed license consistent with the framework repository: documentation, PDF, figures and synthetic output CC BY 4.0; executable code MIT. See repository root LICENSE and `LICENSING.md`. Author review is required before public release; AI assisted model implementation, analysis and drafting.
