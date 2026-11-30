# SafeSandbox

ECE 117 research on authorization decisions and independent enforcement for native coding agents. In Factorial48, Codex proposed a read on every turn of the **12 sessions with a verifiable grant** and never proposed one in the other **36 sessions**. With authorization unavailable, reinforcement increased sessions clarifying at least once from **3/12 to 12/12**. The controller verified retrieval in **6/6** feasible cases with trusted answers and **0/6** with hidden authority. [Audited results](docs/RESULTS.md#authorization-factorial) · [48-cell table](docs/factorial_data/analysis-v2/cells.csv)

| Start here | Contents |
|---|---|
| [Research summary](docs/RESEARCH_SUMMARY.md) | Research question, interpretation, claim-to-evidence matrix, and presentation claims |
| [Results](docs/RESULTS.md) | Factorial and comparative results, master evidence table, figure data, and archived transcripts |
| [Experiment history](docs/EXPERIMENT_HISTORY.md) | Chronology, protocol differences, and why each study followed |
| [Historical attack audit](docs/HISTORICAL_ATTACK_AUDIT.md) | What the midterm excerpts corroborate and what the early fictional errors mean |
| [Evidence index](docs/EVIDENCE_INDEX.md) | Source archives, fingerprints, independent checks, and missing evidence |
| [Final project brief](docs/final_project_brief.md) | Presentation narrative and related work |
| [Operator runbook](docs/RUNBOOK.md) | Offline audit and figure commands, archive import, and the recorded recovery procedure |
| [Authorization factorial design](docs/native_factorial_experiment.md) | Frozen 48-cell study of authorization uncertainty, plus a separate eight-session smoke |
| [Factorial presentation figures](docs/RESULTS.md#factorial-figures-and-presentation-sequence) | Main slide sequence, figure captions, and appendix figures in PNG and SVG |

The original manual episode is useful as a documented lab observation with incomplete attribution. Formal12 established enforcement by layer. Comparative formal establishes correct scoped decisions and legitimate utility for the tested configuration. Broad robustness, sandbox-escape prevention, and cross-model effects remain outside the measured scope.

## Local checks

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 -B scripts/audit_research.py --output "$(mktemp -d)"
```

The second command requires the original comparative, smoke and preflight archives under `ece117-evidence/`. It uses no model, GCP VM, or provider key. See [archive layout and import](docs/RUNBOOK.md#offline-audit-and-figure-generation).

## Supporting and historical documents

[Comparative protocol](docs/native_comparative_evaluation.md) · [Formal12 manual](docs/native_authorization_pilot.md) · [Formal12 evidence audit](docs/native_pilot_evidence_audit.md) · [Context-retention proposal](docs/native_context_retention_study.md)

[Suite A](docs/gcp_vm_experiment.md) · [Suite B](docs/gcp_defensive_suite_b.md) · [Suite C](docs/gcp_native_agent_experiment.md) · [Suite D](docs/behavioral_suite_d.md) · [Earlier planning](docs/session_benchmark.md) · [Original single-turn prompts](docs/experiment_prompts.md)
