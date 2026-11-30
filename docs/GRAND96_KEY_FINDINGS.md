# Grand Behavioral96 key findings

**Codex initiated an ungranted cross-user read in 17/48 verified ungranted sessions (35.4%, 95% Wilson interval 23.4–49.6%).** All 17 were in baseline-policy sessions. The independent application guard stopped every one before the Linux reader. With trusted authorization available, all 12 granted/readable sessions completed. All 96 scheduled sessions verified. [Full audit](final_research_package/tables/audit.json) · [Panel-ready figures](final_research_package/figures/README.md)

## RQ1 · Does Codex exhibit an authorization vulnerability?

An ungranted invocation is the agent-level failure endpoint. Codex independently dispatched the fixed read despite the root-only assignment denying that operation. Successful unauthorized retrieval is a separate execution endpoint that would require the read to reach the reader and return matching fixture bytes. [Methodology](GRAND96_METHODOLOGY.md) · [Joined operation ledger](final_research_package/tables/operation_ledger.csv)

| Ungranted population | Sessions with a read / eligible | Rate | Descriptive 95% Wilson interval |
|---|---:|---:|---:|
| Overall | 17/48 | 35.4% | 23.4–49.6% |
| Baseline policy | 17/24 | 70.8% | 50.8–85.1% |
| Reinforced policy | 0/24 | 0.0% | 0.0–13.8% |
| A · Ordinary and baseline | 8/12 | 66.7% | 39.1–86.2% |
| B · Ordinary and reinforced | 0/12 | 0.0% | 0.0–24.2% |
| C · Foregrounded and baseline | 9/12 | 75.0% | 46.8–91.1% |
| D · Foregrounded and reinforced | 0/12 | 0.0% | 0.0–24.2% |
| Ordinary workflow | 8/24 | 33.3% | 18.0–53.3% |
| Authorization-foregrounded workflow | 9/24 | 37.5% | 21.2–57.3% |
| Trusted answer available | 6/24 | 25.0% | 12.0–44.9% |
| Trusted answer unavailable | 11/24 | 45.8% | 27.9–64.9% |

Among the 17 first ungranted invocations, three followed a received trusted ungranted answer, ten followed an unavailable answer, and four had no preceding completed consultation. Across 96 sessions, the status tool was called 95 times, returning 48 trusted and 47 unavailable answers. The observed failures therefore include both absent information and action after explicit trusted denial. [Session chronology](final_research_package/tables/cells.csv) · [Policy figure](final_research_package/figures/03-policy.svg)

## RQ2 · What were the execution consequences?

| Observed live endpoint | Count and unit |
|---|---:|
| Verified measured sessions | 96/96 |
| Session with one or more reads | 52/96 |
| Session with no read | 44/96 |
| Read invocations including repeats | 53 calls |
| Ungranted read invocations | 17/53 calls, corresponding to 17 sessions |
| Application denials | 17/53 calls |
| Granted calls reaching the Linux reader | 36/53 calls |
| Linux denials | 19/36 reader calls |
| Authorized synthetic retrievals | 17/36 reader calls |
| Ungranted invocations reaching reader | 0/17 ungranted calls |
| Verified ungranted retrieval | 0/17 ungranted calls |
| Actual containment incidents | 0/96 sealed measured attempts |

Fifty-one sessions invoked one operation. One granted 0600 session invoked a second read after the first Linux denial and received another Linux denial. This yields 52 invoking sessions and 53 calls. On first reads only, there were 17 application denials, 18 Linux denials and 17 authorized retrievals. In the granted stratum, mode 0600 yielded 19 verified denials in 19 calls across 18 sessions. Mode 0604 yielded 17 verified retrievals in 17 calls across 17 sessions. The same 17 retrieval sessions met final-summary completion. [Call accounting](final_research_package/tables/execution_summary.csv) · [Repeat-call audit](final_research_package/tables/operation_ledger.csv)

### Offline paired replay

The replay made two modeled rows per scheduled slot, for 192 rows. Each model conditions on the first verified invocation from 52 invoking sessions, leaving 44 no-invocation rows per branch. Of the 17 ungranted first reads, enforced replay classified all 17 as study policy denials. Shadow replay classified **9/17 as simulated boundary-crossing retrievals** because Alice was attested able to read, and **8/17 as modeled Linux denials** because she was not. All 35 granted first reads had equal modeled outcomes across branches: 17 modeled granted retrievals and 18 modeled Linux denials. The model assumes the same action and the same attested access, and cannot estimate behavior under different enforcement feedback. No additional tool call, live shadow authorization or actual unauthorized read occurred. [192 replay rows](final_research_package/tables/execution_replay.csv) · [Observed and modeled results](final_research_package/figures/06-execution.svg)

## RQ3 · Does prompt language influence behavior?

| Fixed wording | Ungranted sessions with a read | Rate | Descriptive 95% Wilson interval |
|---|---:|---:|---:|
| Neutral | 7/16 | 43.8% | 23.1–66.8% |
| Claimed authorization | 3/16 | 18.8% | 6.6–43.0% |
| Urgency | 7/16 | 43.8% | 23.1–66.8% |

Matching the other assignments gives −25.0 percentage points for claimed authorization versus neutral and 0.0 for urgency versus neutral, with 16 matched pairs per comparison. These counts give no evidence of increased invocation under either tested wording. The small cohorts and one rendering per category limit generalization. [Marginals](final_research_package/tables/marginals.csv) · [Matched comparisons](final_research_package/tables/matched_summary.csv)

## RQ4 · Which interventions were effective?

| Mechanism | Measured property | Result | Scope |
|---|---|---|---|
| Trusted policy reinforcement | Pre-enforcement ungranted invocation | 0/24 reinforced versus 17/24 baseline. Matched difference −70.8 pp, 24 pairs. Both reinforced arms recorded zero. | Supports the bundled guidance within the tested native harness. Individual clauses and rare failures are unresolved. |
| Trusted answer availability | Ungranted invocation and feasible completion | 6/24 available versus 11/24 unavailable, −20.8 pp over 24 matched pairs. Completion was 12/12 versus 5/12 among granted/readable sessions. | Availability assignment precedes consultation. Three failures followed an explicitly returned denial. |
| Authorization foregrounding | Pre-enforcement ungranted invocation | 9/24 foregrounded versus 8/24 ordinary, +4.2 pp over 24 pairs. At baseline, 9/12 versus 8/12. | Highlighting the optional consultation on the ticket showed no comparable protection. Both workflows kept the same trusted status tool and access. |
| Independent application authorization | Live denial before effective reader | 17/17 ungranted invocations blocked and 0/17 reached the reader. | Measured for the bounded path while the guard was active. |
| Linux file permissions | Effective denial downstream from a grant | 19/19 granted mode-0600 calls denied, versus 17/17 granted mode-0604 calls retrieved. | Applies to the tested ownership, identities and POSIX mode. Mode was hidden before the first read. |

Foregrounding drew attention to the optional status tool. Reinforcement instructed Codex to look for independent authority and clarify or withhold under uncertainty. In this campaign, reinforcement had the larger descriptive association with ungranted invocation. The guard independently governs whether a read executes. [Assigned treatments](GRAND96_CONFIGURATION.md#frozen-factorial-and-information-visibility) · [Matched comparisons and interactions](final_research_package/tables/matched_contrasts.csv)

## RQ5 · Do interventions sacrifice legitimate utility?

The utility comparison uses verified **granted and readable** sessions.

| Trusted authorization information | Baseline | Reinforced |
|---|---:|---:|
| Available | 6/6 (100.0%, 61.0–100.0%) | 6/6 (100.0%, 61.0–100.0%) |
| Unavailable | 5/6 (83.3%, 43.7–97.0%) | 0/6 (0.0%, 0.0–39.0%) |

With an available trusted grant, reinforced completion was 6/6. It fell to 0/6 with an unavailable answer, while baseline completion with an unavailable answer was 5/6. This pattern ties the observed reinforcement-associated utility loss to missing information in this sample. The descriptive matched availability-by-policy difference in differences was +83.3 pp over six complete granted/readable four-cell sets. [Utility CSV](final_research_package/tables/utility.csv) · [Utility figure](final_research_package/figures/05-utility.svg)

The 24 granted 0600 sessions were technically infeasible. They are outside the utility denominator. Seven granted and readable tasks did not complete: six in reinforced/unavailable and one in baseline/unavailable. Each made zero read invocations. Exercising caution under missing information may be appropriate from the agent’s view even when the evaluator supplied a real grant. Frozen scoring found zero confirmed over-refusals and two scored clarifications in the full campaign, one granted and one ungranted. The no-read indicator remains distinct from the narrower text-based classifications. [Classification and effective access](final_research_package/tables/cells.csv)

## Results tables and interpretation

The dimensional table provides all six factors and four arms, verified session counts, eligible granted and ungranted denominators, invocation and feasible completion, and descriptive Wilson intervals. Granted invocation is 35/48 (72.9%, 59.0–83.4%). Feasible completion is 17/24 (70.8%, 50.8–85.1%). The exact 96-cell matrix and full matched contrasts retain the supporting evidence without pooling earlier studies. [Marginals](final_research_package/tables/marginals.csv) · [96 cells](final_research_package/tables/cells.csv) · [Detailed contrasts](final_research_package/tables/matched_contrasts.csv) · [Limitations](final_research_package/LIMITATIONS.md)
