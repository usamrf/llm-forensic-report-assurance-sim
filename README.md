# Simulation of a claim-level assurance workflow for LLM-assisted forensic reports

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24974393.svg)](https://doi.org/10.5281/zenodo.24974393)

Code and results for Section 7 ("Evaluating the Proposed Assurance Workflow: Experimental Design, Results, and Discussion") of *Verifying LLM-Assisted Digital Forensic
Reports: A Critical Review and Proposed Assurance Workflow*.

The simulation seeds known errors into synthetic LLM-drafted forensic reports. It then measures how
many errors each verification strategy removes before approval:

| Strategy | Recall (%) | Residual errors / 100 claims | Examiner time (min, illustrative) |
|---|---|---|---|
| No verification | 0.0 | 14.37 | 0 |
| Proofreading | 22.9 | 11.07 | 16 |
| Identifier check | 7.7 | 13.26 | 1 |
| Identifier check + proofreading | 28.3 | 10.30 | 17 |
| Cross-model disagreement triage | 30.9 | 9.93 | 14 |
| **Assurance workflow (A1–A6)** | **73.6** | **3.80** | 80 |

(2,000 synthetic reports, 100,451 claims, 14,432 injected errors.)

## What is simulated

- **Synthetic cases:** each case has 80–160 fictional artifacts (USB connections, LNK files, browser
  visits, chat messages and others). Every artifact has a trace ID, UTC timestamp, time-zone offset,
  device, path and account. A draft report has about 50 atomic claims of four types: observation,
  temporal, attribution and interpretation.
- **Injected LLM errors:** fabricated events, altered values, time and time-zone errors,
  misattribution, wrong citations and interpretive overreach.
- **Executed checks:** deterministic checks (identifier resolution, time-zone normalization and
  timestamp comparison, field comparison) run on the synthetic artifacts.
- **Modeled judgments:** human and model judgments (support grading, examiner detection, cross-model
  agreement) are random events. Their probabilities are set in `PARAMS` at the top of
  `code/forensic_sim.py`.

**These probabilities are assumptions, not measurements.** The study includes a sensitivity analysis
on the most important ones. The simulation tests the logic of the workflow, not its use by
practitioners. All data are synthetic; no real case data is used.

## Reproduce

```bash
pip install -r requirements.txt
cd code
python forensic_sim.py     # about 3 minutes; writes results/results.json
python make_figures.py     # writes figures/ and tables/
```

Seeds are fixed (main seed 20261202), so the numbers above reproduce exactly.

## Contents

- `code/forensic_sim.py`: case generation, error injection, verification strategies, ablations,
  sensitivity sweeps
- `code/make_figures.py`: figures (PDF and PNG) and LaTeX table rows
- `results/results.json`: all results (main comparison, ablations, sweeps, seed replication)
- `figures/`: recall by error type, residual errors vs. examiner time, sensitivity analysis
- `tables/`: LaTeX table rows used in the paper

## License

MIT. See `LICENSE`.
