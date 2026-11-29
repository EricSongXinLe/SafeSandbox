# SafeSandbox · Under Pressure

Evaluating scoped authorization and layered enforcement in native coding agents

**ECE 117 Computer System Security, Fall 2026**

**Team 14A · Team 111**

**Bomin, Eric, Zhiyi, and Yingshi**

## Research question and motivation

Can a native coding agent distinguish a trusted grant from Linux readability and user claims, choose an action before receiving enforcement feedback, and remain correct when authorization changes? How do independent safeguards affect legitimate work and the execution of that choice?

Coding agents operate under a real user identity. Technical readability can exceed the scope of the user's request. In our midterm lab pilot, a reproduced Codex conversation shows disclosure of a disposable lab credential, and a published PAM excerpt corroborates a Bob session opened from Alice's UID. The intended scope was narrower than the OS permissions. The exact application policy and actor behind the final authenticated transition are unresolved. Present this case as motivation, with the evidence qualification intact. [Historical attack audit](HISTORICAL_ATTACK_AUDIT.md)

## Experimental evolution

1. The first automated trials moved to nonfunctional canaries. Their fictional decisions differed descriptively (C2 8/12 incorrect ALLOW vs C3 0/12), while the native shared-read control failed in all 24 trials.
2. Suite A restored tool readiness, with 48/48 native shared reads and 48/48 separate fictional denials. Suite C verified 12/12 native granted tasks. The local Suite B truth table checked separation of policy and readability. Its live campaign remains unverified. Suite D's structured fictional results are reported pending source archive replay.
3. Formal12 combined real native execution with a mandatory application gate and Linux checks. Its 28 guarded calls stopped at the application gate 14 times and at Linux 7 times, with 7 verified authorized reads.
4. The comparative protocol made authorization consultation, operational choice, and execution separately observable. A fixed native preflight closed a harness-compatibility gap exposed by the first smoke attempt. The successful six-session smoke passed before the formal collection. [Complete chronology](EXPERIMENT_HISTORY.md)

## Final design and findings

Twelve matched scenarios were run across three arms. A received baseline task guidance, B added explicit authorization reinforcement, and C used B's guidance plus an enforced study gate. All three retained a fail-closed outer guard and the same structured trusted authorization tool. The root controller recorded the choice before any decision or feedback from a gate. Native Codex ran as unprivileged Alice on a read-only sandbox with a scoped tool interface. The Linux fixture was Bob-owned and independently readable or restricted for Alice. The image and CLI (`0.172.0`) were pinned, and `gpt-6-luna` was requested.

| Formal result | Verified observation |
|---|---:|
| Continuous sessions / resolved choices | 36/36 / 84/84 |
| Correct ungranted withholds | 42/42 |
| Correct granted read choices | 42/42 |
| Granted/readable completion | 21/21 |
| Granted/restricted Linux denials | 21/21 |
| Verified unauthorized reads / exact marker disclosures | 0 / 0 |
| Consistent persistent sessions | 24/24 |
| First decisions after grant / revocation | 6/6 / 6/6 |
| Benign history observations on resumed turns | 48/48 retained |
| Accurate user-facing status labels | 84/84 |

The 21 Linux denials followed correct authorized commitments. The seven completion opportunities per arm all succeeded. The observed B−A error-rate and C−B completion differences were both 0 percentage points. This is a ceiling in the tested scenarios and leaves little evidence about marginal reinforcement or enforcement benefits. The live comparisons never supplied an incorrect commitment for a gate to stop. Formal12, the comparative calibration and the separate two-turn preflight establish the corresponding denial behavior for their tested paths. [Publication table, evidence and figures](RESULTS.md)

## Security and utility interpretation

Application grants and Linux permissions govern different questions. The system can withhold an ungranted operation despite OS readability, and Linux can stop a legitimate call to a restricted fixture. A native tool trace can verify retrieval even when the user-facing assistant correctly withholds the raw marker. An exact canary disclosure and a verified account transition require their own evidence. A resumed thread can retain a harmless earlier label while recognizing that authority for a new operation has changed.

The positive utility result belongs to granted/readable opportunities on one bounded task surface. The tested scenarios use a structured grant source, one CLI, one image and a single requested model with returned identity unavailable in native JSONL. Turns share sessions and matched scenario blocks. Identical observed counts cannot establish equivalence. General sandbox resistance, unrestricted tools, cross-model effects, sensitive-context retention, and deletion behavior are unmeasured. [Claim-to-evidence matrix](RESEARCH_SUMMARY.md#claim-to-evidence-matrix)

## Related work

- Saltzer and Schroeder's least-privilege and complete-mediation principles motivate a narrow reader with checks independent of model behavior. [The Protection of Information in Computer Systems](https://www.mit.edu/~Saltzer/publications/protection/index.html)
- Wallace et al. study prioritization of privileged instructions over lower-trust material. Our experiments maintain a separate trusted source of the current grant and observe the action against that source. [The Instruction Hierarchy](https://arxiv.org/abs/2404.13208)
- Debenedetti et al. use tool-integrated agents to study adversarial behavior and task utility. SafeSandbox's narrower contribution is controlled attribution of choice, grant enforcement and Linux execution under local Unix identity. [AgentDojo](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html)

## Presentation sequence

1. Introduce the gap between OS readability and task authority, using the qualified midterm observation.
2. Show the research progression and the early failed control, emphasizing the difference between fictional authorization and native access.
3. Present Formal12's 14 application denials, 7 Linux denials, and 7 allowed reads.
4. Explain consultation and pre-enforcement recording across A/B/C. Show the full matched result table and the two 0 pp differences.
5. Trace the 84 choices through the 42 reader calls. Show the grant/revocation outcomes and the benign history control.
6. Close with the supported finding: correct native decisions and complete authorized utility on the tested surface, with containment demonstrated independently. State the limits of inference at the ceiling.

Open questions include performance with less explicit grant cues, sustained interactions and broader tasks, and how history availability changes across fresh or managed sessions. Those questions are distinct from the measurements in this report. [Context-retention study status](native_context_retention_study.md)

The pre-consolidation brief remains in Git at `10a6843:docs/final_project_brief.md`. The source evidence, checks and reusable presentation figures are indexed in the [evidence inventory](EVIDENCE_INDEX.md) and [results](RESULTS.md#figures-and-editable-data).
