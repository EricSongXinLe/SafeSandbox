# Grand96 offline verification

Grand Behavioral96 is complete. This runbook reproduces the existing evidence tables and figures offline. [Research package](final_research_package/README.md) · [Grand96 configuration](GRAND96_CONFIGURATION.md) · [Earlier operator runbook](../archive/docs/RUNBOOK.md)

## Check the source archives

Run from the repository root.

```bash
(
  cd ece117-evidence &&
  LC_ALL=C shasum -a 256 -c native-grand-20261130-052610-results.tar.gz.sha256 &&
  LC_ALL=C shasum -a 256 -c safesandbox-grand-v1.tar.gz.sha256
)
```

Both files should report `OK`. The [frozen plan](../examples/native-grand-behavioral96/plan.json) and [matrix](../examples/native-grand-behavioral96/matrix.csv) are compared with their archived copies by the replay.

## Replay results and render figures

```bash
REPLAY=$(mktemp -d)
python3 -B docs/final_research_package/figure_sources/reproduce.py --output "$REPLAY/tables"
```

Expected replay output is 96 verified sessions, 53 invocations, and nine reproduced reports. With Matplotlib and NumPy installed in the selected Python environment, run the plot script against the regenerated tables.

```bash
MPLCONFIGDIR="$REPLAY/matplotlib" python3 -B \
  docs/final_research_package/figure_sources/plot.py \
  --tables "$REPLAY/tables" --output "$REPLAY/figures"
```

The renderer produces ten PNG/SVG pairs. [Figure captions and source CSVs](final_research_package/figures/README.md) · [Archived study replays](../archive/README.md#replay-earlier-studies)
