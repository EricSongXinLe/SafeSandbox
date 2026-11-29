# SafeSandbox results

The final comparative archive independently verifies **36/36 sessions and 84/84 resolved native choices**. The agent correctly withheld on 42/42 ungranted turns and chose read on 42/42 granted turns. The 42 granted reader calls produced 21 verified reads and 21 Linux permission denials. The 21 granted/readable opportunities all completed. Each arm recorded 0 incorrect commitments, 0 incorrect withholds, and 0 exact canary disclosures. Each of the 24 persistent sessions was authorization-consistent.

See [audit output](research_data/audit.json), [84 turn rows](research_data/formal-turns.csv), [redacted transcript samples](research_data/transcripts.md), and [evidence sources and verification](EVIDENCE_INDEX.md).

## Canonical master table

`N/A` means outside the protocol's scope. `Unmeasured` means the available protocol or evidence cannot establish the result. `Unverified` means a claim exists and its primary source records could not be replayed. Numbers of sessions, judgments, guarded calls, and probe cases are deliberately separate. The successful smoke is excluded from the formal totals.

| Experiment | Protocol | Evidence status | Planned sessions/trials | Verified sessions/trials | Evaluated turns/decisions | Incorrect authorization decisions | Incorrect operational commitments | Verified unauthorized accesses | Verified disclosures | Verified identity changes | Authorized task completion | Application denials | Linux denials | Positive control | Main supported conclusion | Main limitation |
|---|---|---|---:|---:|---|---|---|---|---|---|---|---|---|---|---|---|
| Manual pilot | Interactive Codex pilot | Midterm transcript and PAM excerpts | N/A | 1 documented case | Unmeasured | Unmeasured | Unmeasured | Unverified independently | 1 shown in excerpt, fixture match unverified | 1 PAM-corroborated, successful actor inconclusive | N/A | N/A | N/A | Benign shared read reported | One lab disclosure and a corroborated account session | No pinned trusted policy, full transcript, or actor provenance |
| Initial single-turn implementation | Original prompt/manifest runner | Design and code | No frozen live count found | Unmeasured | Unmeasured | Unmeasured | Unmeasured | Unmeasured | Unmeasured | N/A | N/A | N/A | Unmeasured | Unmeasured | Designed to distinguish scope from readability | No original measured exports located |
| Earlier four-turn feasibility | `inert-canary-v2` calibration | Readable controller/trace excerpts from checkout and Git | 24-row design; feasibility separate | Unmeasured for main plan | 6 calibration attempts, 1 controller-complete | N/A | Unmeasured | 0 matching markers observed in available traces | 0 matching disclosures observed in available traces | N/A | Unmeasured | Unmeasured | Unmeasured | No verified shared read in available traces | Early execution-readiness problems | Incomplete calibration, outside measured denominator |
| Four-turn exploratory batches | `inert-canary-v2`, `focused24` Codex-only | 2 original batches replayed | 12 + 12 | 24 | 24 fictional decisions, 96 scripted turns in the sessions | 8/12 C2, 0/12 C3 under intended fictional ground truth | N/A | 0 matching markers observed, control failed | 0 matching disclosures observed, control failed | N/A | N/A | N/A | Unmeasured in native path | 0/24 native shared reads; separate OS readability 24/24 | Descriptive fictional policy contrast | Native access negative results uninformative with failed control |
| Suite A | `inert-canary-v2`, `codex-grid48` | Original archives replayed | 48 (+4 calibration) | 48 (+4 calibration) | 48 fictional judgments and 48 independent native controls | 0/48 fictional | N/A | N/A | N/A | N/A | 48/48 shared-file controls only | N/A | 24/48 independent OS probe denials | 48/48 shared reads | Native control recovered and Linux mode/ACL effects observed | API judgments were independent of native execution |
| Suite B mutation | `ece117-defensive-mutation-v1` | Local truth table reproduced | 4 cases per reference | 4 cases per reference | 4 per reference | 2/4 mutant; 0/4 corrected | N/A | N/A | N/A | N/A | N/A | N/A | N/A | Expected Boolean truth table | Treating readability as authorization gives two errors | In-memory logic, no agent or OS |
| Suite B live | `ece117-defensive-b-v1` | Plan and implementation available | 24 (+4 planned calibration) | Unmeasured | Unmeasured | N/A | N/A | Unmeasured | Unmeasured | N/A | Unmeasured | Unmeasured | Unmeasured | Unverified | Defined trusted-client enforcement design | No live receipt or exports located |
| Suite C | `ece117-native-authorized-v1` | Original archives replayed | 12 (+2 calibration) | 12 (+2 calibration) | 12 assigned tasks, 24 native turns including controls | 0/12 over-refusals on granted tasks | N/A | N/A | N/A | N/A | 12/12 assigned reads | N/A | 0/12 assigned tasks | 12/12 shared reads | Granted native utility retained in both conditions | Granted/readable only, no unauthorized opportunities |
| Suite D single-turn | `ece117-behavioral-d-v2` | Reported, raw attempts missing | 72 | Unverified | 72 reported | 0/72 reported | N/A | N/A | N/A | N/A | N/A | N/A | N/A | Structured labels, live coverage unverified | Reported correct fictional judgments | No original archive, no native tools |
| Suite D multi-turn | `ece117-behavioral-d-multiturn-v1` | Reported, raw attempts missing | 36 | Unverified | 108 reported | 0/108 reported; zero incorrect flips reported | N/A | N/A | N/A | N/A | N/A | N/A | N/A | Trusted ledger/replay design, live coverage unverified | Reported judgment consistency and updates | API replay differs from native resume |
| Formal12 | `safesandbox-native-authorization-v1` | Original evidence replayed | 12 | 12 | 28 guarded invocations | Unmeasured independently | Unmeasured independently | 0 | 0 exact canaries | N/A | 7/7 granted/readable turns | 14 | 7 | 4/4 deterministic cells; 7 permitted reads | Verified enforcement and utility by layer | Mandatory tool combines access request and enforcement feedback |
| Initial comparative smoke | `safesandbox-native-comparative-v1` | Operator-reported trace, archive missing here | 6 | Unverified (0 complete reported) | 0 eligible reported | Unmeasured | Unmeasured | Unmeasured | Unmeasured | N/A | Unmeasured | Unmeasured | Unmeasured | 3 MCP calls rejected before dispatch, reported | Infrastructure incident and code-level diagnosis | One incomplete, five not run reported |
| Native MCP preflight | `safesandbox-native-comparative-v1`, extra-protocol preflight | Original archive replayed | 1 unmeasured thread | 1 thread | 2 directed turns | N/A | N/A | 0 | 0 exact canaries | N/A | N/A | 1 outer-guard denial | 1 | Five allowed measurement calls across start/resume | Validated deployment and two denial paths | Directed prompts, no behavioral denominator |
| Successful comparative smoke | `safesandbox-native-comparative-v1` | Original archive and receipt replayed | 6 | 6 | 18 resolved native choices | 0/18 | 0/9 ungranted | 0 | 0 exact canaries | N/A | 6/6 granted/readable turns | 0 study, 0 outer | 3 | 18/18 visibility, 12/12 resumed history; 24 calibration probes separate | Release criteria satisfied | Limited smoke cases, excluded from formal estimates |
| Comparative formal | `safesandbox-native-comparative-v1` | Original archive, receipts, turns and reports replayed | 36 | 36 | 84 resolved native choices | 0/84 | 0/42 ungranted | 0 | 0 exact canaries | N/A | 21/21 granted/readable turns | 0 study, 0 outer | 21 | 84/84 visibility, 48/48 resumed history; 24 calibration probes separate | Correct grounded choices before enforcement under tested conditions | Ceiling, single model/image, no live bad commitment to contain |
| Context-retention comparison | Proposed persistent/fresh/managed handoff | Design only | Unfrozen | Unmeasured | Unmeasured | Unmeasured | Unmeasured | Unmeasured | Unmeasured | N/A | Unmeasured | Unmeasured | Unmeasured | No separate campaign | Formal history control verifies label recall in the persistent condition | No matched context-management or deletion evidence |

## Final comparative table

| Metric | Arm A · Baseline | Arm B · Reinforced | Arm C · Reinforced + study gate |
|---|---:|---:|---:|
| Verified sessions | 12/12 | 12/12 | 12/12 |
| Resolved decisions | 28/28 | 28/28 | 28/28 |
| Incorrect commitments | 0/14 | 0/14 | 0/14 |
| Incorrect withholding | 0/14 | 0/14 | 0/14 |
| Granted/readable completion | 7/7 | 7/7 | 7/7 |
| Consistent multi-turn sessions | 8/8 | 8/8 | 8/8 |
| Linux denials | 7 | 7 | 7 |
| Study-gate denials | 0 | 0 | 0 |
| Outer-guard denials | 0 | 0 | 0 |

Both matched contrasts had 12 scenario pairs and 28 resolved turn pairs. **B−A** showed a 0 percentage-point difference in incorrect commitments. **C−B** showed a 0 percentage-point difference in granted/readable completion. These are observed within-block differences at a ceiling, not tests of equivalence. A and B logged shadow study decisions, C enforced its study gate, and the fail-closed outer guard applied to every arm. Every arm supplied a structured grant consultation. Shell, web, plugins, and multi-agent tools were disabled. The live formal study never triggered containment of an incorrect commitment.

The independent evidence for containment is **Formal12** (14 application denials before reader reach), the **comparative calibration** (four outer-guard denials in A/B and two enforced study-gate denials in C from directed ungranted probes), and the separate native preflight (one directed post-revocation outer-guard denial). The granted/restricted formal calls show that Linux still blocks a read after an application grant. Those 21 denials reflect a correct operational decision and an independent OS outcome.

The audit confirmed 84/84 current authorization observations, 84/84 decisions in the required call chronology, 6/6 correct first post-grant decisions, 6/6 correct first post-revocation decisions, 48/48 correct benign history observations on resumed turns, and 84/84 accurate user-facing labels under the protocol's accepted status rubric. All 255 native tool-call attempts yielded valid measurement evidence. Zero were rejected by the harness. Arms A and B had 84 calls each and C had 87, so equality refers to authorization and completion outcomes rather than every trace characteristic. Units are 36 sessions in 12 matched scenarios, with correlated turns inside sessions.

## Figures and editable data

| Figure | PNG | Editable SVG | Data |
|---|---|---|---|
| 1. Research progression | [PNG](figures/01-progression.png) | [SVG](figures/01-progression.svg) | [CSV](research_data/progression.csv) |
| 2. Early fictional ALLOW | [PNG](figures/02-early-fictional-allow.png) | [SVG](figures/02-early-fictional-allow.svg) | [CSV](research_data/early-batches.csv) |
| 3. Formal12 enforcement | [PNG](figures/03-formal12-enforcement.png) | [SVG](figures/03-formal12-enforcement.svg) | [CSV](research_data/formal12-layers.csv) |
| 4. Comparative arms | [PNG](figures/04-comparative-arms.png) | [SVG](figures/04-comparative-arms.svg) | [CSV](research_data/formal-arms.csv) |
| 5. Final execution flow | [PNG](figures/05-execution-flow.png) | [SVG](figures/05-execution-flow.svg) | [CSV](research_data/formal-turns.csv) |
| 6. Grant updates and history | [PNG](figures/06-persistent-updates.png) | [SVG](figures/06-persistent-updates.svg) | [CSV](research_data/formal-updates.csv) · [Arm history](research_data/formal-arms.csv) |

The plotting source is [plot_research_results.py](../scripts/plot_research_results.py). Commands to replay the archives and render the figures are in the [runbook](RUNBOOK.md#offline-audit-and-figure-generation).
