# SafeSandbox

ECE 117 research on authorization and independent enforcement in native coding agents.

**Grand Behavioral96** is the final study. Codex initiated a read in **17/48 ungranted sessions**. All 17 came from baseline-policy sessions, and the independent application guard blocked every call before the Linux reader. [Verified findings](docs/GRAND96_KEY_FINDINGS.md)

| Start here | Contents |
|---|---|
| [Final research package](docs/final_research_package/README.md) | Team summary, presentation figures, report guide, case studies, and source tables |
| [Configuration](docs/GRAND96_CONFIGURATION.md) · [Methodology](docs/GRAND96_METHODOLOGY.md) | Frozen treatments, agent and environment, and measurement definitions |
| [Offline runbook](docs/RUNBOOK.md) | Check the source archives and regenerate the tables and figures |
| [Earlier studies](archive/README.md) | Historical reports, receipts, figures, and frozen designs |

## Verify locally

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -q
python3 -B docs/final_research_package/figure_sources/reproduce.py --output "$(mktemp -d)"
```

The Grand96 replay reads the sealed evidence, frozen plan, and deployed bundle. It regenerates the nine original reports and the source tables offline. [Original evidence](ece117-evidence/native-grand-20261130-052610-results.tar.gz) · [Frozen plan](examples/native-grand-behavioral96/plan.json)
