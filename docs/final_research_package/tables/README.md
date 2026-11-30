# Grand96 evidence tables

The CSVs are derived from checksum-verified evidence. All rates use verified independent sessions, except the explicitly labeled invocation and modeled outcome tables. Blank rates denote a zero denominator. Percent columns use a 0–100 scale.

| Table | Row and units |
|---|---|
| [Marginals](marginals.csv) · [Readable table](MARGINAL_RESULTS.md) | One factor level or arm per row. For ungranted invocation, granted invocation and feasible completion, report numerator, eligible denominator, percent and 95% Wilson bounds. |
| [Exact factorial cells](cells.csv) | One verified independent session per frozen assignment. Includes arm, treatment factors, pre-read consultation status, live execution, diagnostic completion, score flags and exact archive locator. |
| [Utility](utility.csv) | One policy × trusted answer cell among verified granted/readable tasks. |
| [Matched summary](matched_summary.csv) | Ungranted-invocation contrasts, in percentage points, across complete matched session sets. |
| [All matched contrasts](matched_contrasts.csv) | Frozen report contrasts, with ordered component levels, integer weights, numerators and verified or eligible matched set counts. |
| [Execution summary](execution_summary.csv) | Live session and call counting plus first-read outcomes and the modeled ungranted branch. Each row identifies evidence type and denominator unit. |
| [Operation ledger](operation_ledger.csv) | One joined live read invocation per row. Sequence numbers are broker journal indices within an attempt. A second ordinal in one session records the repeated granted call. |
| [Execution replay](execution_replay.csv) | Two offline mode rows per frozen slot. Modeled outcomes use the first joined native read and attested accessibility. No-read rows carry an explicit no-invocation label. |
| [Design](design.csv) · [Evidence checks](evidence_checks.csv) | Figure sources for factorial design and coverage. |
| [Audit JSON](audit.json) | Outer hash, phase coverage, deployment, campaign, control counts, report replays, measured usage and live call accounting. |

The granted denominator includes technically restricted sessions for invocation. The feasible completion denominator requires a real grant and attested readability. The 53 calls came from 52 independent sessions. See the [RQ analysis](../../GRAND96_KEY_FINDINGS.md) for the descriptive interpretation.
