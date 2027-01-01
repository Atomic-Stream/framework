# Atomic Stream Phase 2 - prospective simulation

**Status: pre-outcome freeze candidate. No Phase 2 hypothesis results yet.**

The authoritative published protocol is [protocol.md](protocol.md); Git blob 7180d3388f09bff967715c2479f1de3cdf15b12c. Preserve that file and the Phase 1 research. This folder adds the executable design and tests required by protocol §5.1. It is not a new paper, nor an independent preregistration.

## Contents
- engine/model.cpp: deterministic 15-minute resource/queue simulation
- design/configurations.csv, cells.csv, contrasts.csv, seeds.csv: exact run and contrast manifest
- design/generate_manifest.py: deterministic generator
- design/IMPLEMENTATION-NOTES.md: explicit modelling decisions and limitations
- tests/test_design.py, audit/: outcome-free verification and frozen SHA-256 checksums
- run_study.py and analyse.py: fixed execution and paired aggregation

## Before outcome execution

Commit the entire supplied folder as one separate commit, retaining the already published protocol.md without modification. Verify the commit is visible on the public GitHub repository. Do not execute the study until its published commit SHA and file hashes have been verified. Python 3.12, NumPy 2.3.5, and C++17 compiler are the tested environment; other environments may introduce numeric rounding differences.

From this directory, rerun unit tests independently:
```sh
g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic engine/model.cpp -o /tmp/atomic-phase2
/tmp/atomic-phase2 --self-test
PHASE2_TEST_EXE=/tmp/atomic-phase2 python tests/test_design.py
```

Outcome execution (only after the frozen commit is published):
```sh
python run_study.py --commit FULL_PUBLISHED_COMMIT_SHA --execute --output results --workers 8
python analyse.py results
```

Do not commit private Insolvely records. No client data is required for Phase 2. Output files include full per-run, per-domain and individual-week records (compressed); run coverage and logs are checked. Batch execution is checkpointed. On technical failures preserve logs and any partial records, version corrections and rerun compared arms at the original seed schedule. Do not use partial results to change hypotheses or choose repetitions. The runner checks hashes and records the supplied published commit SHA; external verification of the GitHub commit is a separate required step.

The aggregation emits all defined endpoint contrasts and conditional 95% Monte Carlo intervals. Subsequent visualisations, non-dominated comparison tables, crossover brackets, direction labels and the paper must be prepared from the complete frozen outputs without selecting favourable cases. The analysis script intentionally does not generate an overall universal acceptance verdict. Raw output and bootstrap intervals alone do not validate real-world effects.
