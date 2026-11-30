# Earlier SafeSandbox studies

Grand Behavioral96 is the final quantitative study. Earlier campaigns are preserved here as historical context, pilot evidence, and instrument validation. [Final research package](../docs/final_research_package/README.md)

| Archived material | Location |
|---|---|
| Research chronology and inventory | [Experiment history](docs/EXPERIMENT_HISTORY.md) · [Evidence index](docs/EVIDENCE_INDEX.md) |
| Historical findings and limitations | [Earlier results](docs/RESULTS.md) · [Research summary](docs/RESEARCH_SUMMARY.md) · [Historical manual audit](docs/HISTORICAL_ATTACK_AUDIT.md) |
| Derived tables and visuals | [Comparative data](docs/research_data) · [Factorial48 analysis](docs/factorial_data) · [Behavioral24 replay](docs/behavioral_data) · [Figures](docs/figures) |
| Sealed campaign evidence | [Historical evidence](ece117-evidence) |
| Frozen historical designs | [Comparative](examples/native-comparative) · [Factorial48](examples/native-factorial) · [Original session matrices](examples/session_matrices) |
| Historical procedures | [Earlier operator runbook](docs/RUNBOOK.md) |

Generated local run outputs, when present, are kept under `archive/runs/` and ignored by Git. Shared protocols, runners, and verifiers are in the repository’s [scripts directory](../scripts).

## Replay earlier studies

Run from the repository root. These commands replay the saved archives offline and put regenerated files in a fresh temporary directory.

```bash
AUDIT_OUT=$(mktemp -d)
python3 -B scripts/audit_research.py --output "$AUDIT_OUT/comparative"
python3 -B scripts/audit_native_factorial.py \
  --evidence archive/ece117-evidence/native-factorial-20261129-161309-results \
  --output "$AUDIT_OUT/factorial48"
python3 -B scripts/audit_native_behavioral.py \
  --evidence archive/ece117-evidence/native-behavioral-20261130-043136-results.tar.gz \
  --output "$AUDIT_OUT/behavioral24"
```
