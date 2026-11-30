# SafeSandbox · final research evidence

Grand Behavioral96 is the primary quantitative dataset for the ECE117 presentation and report. All 96 measured sessions and both control phases replayed. The package follows the progression from agent action, through behavioral interventions, to independent enforcement and legitimate utility. Earlier studies serve as context and instrument validation.

**Start with the [team executive summary](EXECUTIVE_SUMMARY.md) and [presentation guide](PRESENTATION_GUIDE.md).** The [figure index](figures/README.md) has the six main figures, two versions of the flowchart and three appendix figures.

## Research materials

| Material | Use |
|---|---|
| [Configuration](CONFIGURATION.md) · [Detailed reference](../GRAND96_CONFIGURATION.md) | Exact agent, treatments, image, isolation, permissions, campaign and audit |
| [Methodology](METHODOLOGY.md) · [Detailed threat model](../GRAND96_METHODOLOGY.md) | Bounded requester and tool surface, endpoints, and descriptive analysis |
| [Key findings](KEY_FINDINGS.md) · [Full RQ1–RQ5 analysis](../GRAND96_KEY_FINDINGS.md) | Agent vulnerability, observed execution, wording, defenses and utility |
| [Claim-to-evidence matrix](CLAIM_EVIDENCE_MATRIX.md) | Qualified claims and source denominators |
| [Redacted cases](CASE_STUDIES.md) | Matched policy example and successful authorized completion |
| [Limitations](LIMITATIONS.md) | Construct, replication and evidence gaps |
| [Presentation guide](PRESENTATION_GUIDE.md) · [Report guide](REPORT_GUIDE.md) | ECE117 rubric and narrative sequence |
| [Tables](tables/README.md) · [Figures](figures/README.md) · [Flow specification](figure_sources/FLOW_SPEC.md) | Detailed numerical, visual and editorial sources |

## Authoritative evidence

- [Grand96 original three-phase archive](../../ece117-evidence/native-grand-20261130-052610-results.tar.gz) and its [SHA-256 sidecar](../../ece117-evidence/native-grand-20261130-052610-results.tar.gz.sha256).
- [Frozen plan](../../examples/native-grand-behavioral96/plan.json), [allocation matrix](../../examples/native-grand-behavioral96/matrix.csv), and [deployed bundle](../../ece117-evidence/safesandbox-grand-v1.tar.gz).
- [Machine-readable verification](tables/audit.json) and [full 96-cell table](tables/cells.csv). The table points to the sealed attempts within the measured phase archive.
- [Evidence index](../../archive/docs/EVIDENCE_INDEX.md) for pilot studies, historical material and supporting controls with different endpoints.

## Reproduce the evidence tables and figures offline

Run from the repository root with Python 3.10 or newer for replay and a Python environment with Matplotlib and NumPy for plotting. The plotting environment used for these exports was the repository’s existing SafeSandbox report virtual environment.

```bash
python3 -B docs/final_research_package/figure_sources/reproduce.py
MPLCONFIGDIR=$(mktemp -d) "$HOME/.venvs/safesandbox-report/bin/python" -B \
  docs/final_research_package/figure_sources/plot.py
```

The replay script checks phase archives and receipts, original-versus-replayed report bytes, and the native-to-broker join. It creates derived tables in this package. The plotting script reads these CSVs and the editable flow specification and writes 3200 × 1800 PNG plus SVG. Both accept a separate output directory. [Audit and table script](figure_sources/reproduce.py) · [Plot script](figure_sources/plot.py)
