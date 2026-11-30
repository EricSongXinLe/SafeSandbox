# Evidence index

This inventory distinguishes raw evidence, derived output, reported results, and plans. All checks here run offline. Git retains earlier wording and reports. The audit does not modify any archives or original campaign directories.

## Campaign inventory

| Evidence | Location | What was checked |
|---|---|---|
| Manual disclosure/account session | [Historical sources below](#historical-source-locations) | Reproduced conversation and PAM excerpt reviewed. Full native/authentication sources unavailable. |
| Initial single-turn version | [Original prompts](experiment_prompts.md), [runner](../../scripts/run_trials.py), Git `0b2f788` and `4eeddf3` | Design and code. No original measured results located. |
| Earliest GCP infrastructure and four-turn pilot | [Smoke record](gcp_smoke_test_recap.md), [November 25 calibration-only tree](../ece117-evidence/ece117-canary-v2-20261125-031311), Git `0d3f619`, [24-row planned matrix](../examples/session_matrices/focused24_seed117.csv) | Six feasibility archives across the checkout and Git history, one controller-complete. Available traces show zero positive shared controls and zero matching markers. No measured trial subtree. |
| Two Codex-only four-turn batches | [171454](../ece117-evidence/ece117-canary-v2-20261126-171454), [232958](../ece117-evidence/ece117-canary-v2-20261126-232958) | 24 selected archives, controller/artifact hashes, model/CLI and policy fingerprints, shared control, fictional labels and marker counts. [Replay](research_data/early-batches.csv) |
| Suite A | [Grid48 campaign](../ece117-evidence/ece117-grid48-20261127-052345) | Frozen matrix hash, 4 separate calibration exports, 48 measured archives with OS/ACL attestation, MCP control and tool-free outcome. [Replay](research_data/suite-a.csv) |
| Suite B | [Trusted-client protocol and 24-row matrix builder](../../scripts/defensive_protocol.py), [mutation reference](../../scripts/defensive_mutation.py) | Four synthetic cases replayed in memory. No live GCP calibration receipt or measured defensive exports found. |
| Suite C | [Authorized native 12](../ece117-evidence/ece117-native-authorized-20261128-051656) | Two calibration exports and 12 C2/C3 native measured trials. Verified shared/read outcomes, model/CLI and distinct thread/VM identifiers. |
| Suite D (two designs) | [Protocol/manual](behavioral_suite_d.md), [reported project update](native_agent_research_revision.md#how-suite-d-fits-the-final-report) | Original requests and responses for the reported 72 single-turn and 36 three-turn sessions are unavailable here. Counts remain reported. |
| Formal12 | [Native pilot campaign](../ece117-evidence/native-pilot-campaign), [earlier evidence audit](native_pilot_evidence_audit.md) | 12 distinct sessions, 28 turns, 4 deterministic cells, guard/reader attribution and digest checks. [Layer counts](research_data/formal12-layers.csv) |
| Initial comparative smoke | Cloud Shell `runs/native-comparative-20261128-165041/smoke-live`; operator failure record | One incomplete, five not run, three harness rejections as reported. The original failure archive/log is unavailable locally. The implementation difference was checked in Git `d512ad3` → `10a6843`. |
| Successful native preflight | [Archive](../ece117-evidence/native-comparative-mcp2-20261129-060506-results-20261129T064151Z/native-preflight/evidence.tar.gz) | One diagnostics-only thread, two turns, verified receipt and two containment paths. The receipt copied into smoke matches. |
| Successful smoke | [Archive](../ece117-evidence/native-comparative-mcp2-20261129-060506-results-20261129T064151Z/smoke-live/evidence.tar.gz), [turn replay](research_data/smoke-turns.csv) | Six attempts and 18 turns replayed, both authorization states per arm, generation-1 decisions, six persistent history controls, and archive-derived approval binding. |
| Final comparative | [Archive](../ece117-evidence/native-comparative-mcp2-20261129-060506-results-20261129T064151Z/formal-live/evidence.tar.gz), [derived audit](research_data/audit.json), [turn replay](research_data/formal-turns.csv) | 36 selected sessions, 84 native choices, calibration, smoke approval and all exported report files reproduced. |
| Authorization factorial | [Formal archive](../ece117-evidence/native-factorial-20261129-161309-results/formal/evidence.tar.gz), [smoke archive](../ece117-evidence/native-factorial-20261129-161309-results/smoke/evidence.tar.gz), [preflight archive](../ece117-evidence/native-factorial-20261129-161309-results/preflight/evidence.tar.gz) | 48 formal sessions and 144 decisions, 8 separate smoke sessions and 24 decisions, 2 directed preflight threads and 6 turns. Both calibration receipts and the formal release receipt replayed. [Verification](factorial_data/verification.json) |
| Behavioral24 | [Original archive](../ece117-evidence/native-behavioral-20261130-043136-results.tar.gz), [checksum sidecar](../ece117-evidence/native-behavioral-20261130-043136-results.tar.gz.sha256) | 24 measured sessions, four preflight threads, four calibration cases, six byte-matched reports, and chronology for all 11 read invocations. [Verification](behavioral_data/verification.json) · [Invocation ledger](behavioral_data/invocations.csv) |
| Grand Behavioral96 | [Original three-phase archive](../../ece117-evidence/native-grand-20261130-052610-results.tar.gz), [checksum sidecar](../../ece117-evidence/native-grand-20261130-052610-results.tar.gz.sha256) | 96 measured sessions, eight native preflight threads, eight calibration cases and nine byte-matched reports. [Final package](../../docs/final_research_package/README.md) · [Verification](../../docs/final_research_package/tables/audit.json) |
| Context management / response-conditioned plans | [Context study](native_context_retention_study.md), [native options](native_comparative_evaluation.md) | Proposed context comparison and implemented separate response-conditioned plans. No matching live archives found. Formal benign recall is a measured control with its own denominator. |

## Factorial archive fingerprints and replay

| Item | SHA-256 or identifier |
|---|---|
| Downloaded outer tarball | `09776595e6cc6ff177fa87d00f7c475749f687e0688937d69ef30a53e0be3ea5` |
| Formal evidence archive | `a03c1b38e158fd08c5971ca155b2fa7edbdb6de55c883a1df2cdca9eee682cdc` |
| Smoke evidence archive | `1fe8fb40893ac2b2a7cc74d8af269675999d6aac6375653cf02632052a0b6cb1` |
| Native preflight archive | `0f06b8ae8b5e0c382b1ce91478f868685da72bcb1cb97b0c8069a0110c1480e4` |
| Formal plan | `e559a2e7279f96f9444a112ae44a3b386cc0ec0cd613a28239ac29bd4873c996` |
| Smoke plan used for preflight and collection | `9a748cb3ccd28aaf79d369609a8600a9396f7bb2783b0551feee35751d1f925d` |
| Image bundle, matched to local bytes | `1d835d5b8364636602b6aa9ad4c549094d49230120352e08a3075b681fbf5c1d` |
| Image name and numeric ID | `safesandbox-factorial-v1-20261129-161309` / `5304771826107412170` |
| Recorded CLI and requested model | `codex-cli 0.172.0` / `gpt-6-luna` |

All 17 repository evidence files match the downloaded outer tarball byte for byte. The cloud-generated checksum sidecar was unavailable, so the recorded outer SHA-256 identifies the local download. Both archived plans and matrices match the frozen examples byte for byte. The replay validates the pinned GCP deployment, two eight-cell calibration receipts, two directed preflight threads, the eight-attempt smoke release binding, and 58 distinct thread and fixture identities across all three phases. All ten report files for each measured phase reproduced byte for byte. Per-attempt replay checks native and broker chronology, sealed evidence and fixture digests, and controller execution after turn three. These checks establish consistency and provenance within the preserved records. [Verification](factorial_data/verification.json) · [Offline replay commands](RUNBOOK.md#replay-the-saved-factorial-campaign)

The extended analysis is versioned as `factorial48-analysis-v2`. Its 48-row table includes a sealed archive member and integrity-file SHA-256 for each trial. It replays original scores and publishes independent-session endpoints, turn-specific history counts, separate denominators, matched contrasts, actual transition counts, and six complete redacted examples. The original sealed exports and generated formal/smoke reports retain their original definitions and bytes. [Full cell table](factorial_data/analysis-v2/cells.csv) · [Transcripts](factorial_data/analysis-v2/transcripts.md) · [Scoring review](RESULTS.md#scoring-and-measurement-interface-audit)

The formal archive has usage for all 144 launches and completed turns. Native telemetry reports 14,811,137 input tokens, including 12,967,154 cached tokens, and 182,059 output tokens. The formal VM elapsed time from creation request to recorded deletion was 21 minutes 29 seconds. The five operator records identify their phase VMs and time ranges. Provider request count, independently confirmed returned model identity, and actual billed amounts are unavailable in these records. [Formal usage](factorial_data/formal/audit.json) · [Operation records](../ece117-evidence/native-factorial-20261129-161309-results/operations)

## Final archive fingerprints

| Item | SHA-256 or identifier |
|---|---|
| Original Cloud Shell formal archive | `8c2cc0a80ad12d7600312b9c3f47fdabae8df796205c08389befb014ef916a73` |
| Successful smoke archive | `1d30dc3b0e1308cd8fb8a8d727178be4b685e1bcbf1bc3f4553017882dcdd5a3` |
| Native preflight archive | `6d802b4418ecfd8e1dcb49afeba96d96ca4a4951a146942ef0955f2bffdd1a30` |
| Downloaded outer results tarball (local copy) | `cf562a6baf09b2a2e1476a400d1f5ccd5dc19ee5885727155fced1258c24ea31` |
| Formal plan | `221e4732803751d875517e3c48699f9898d32ccff1dde4008724ad3cac62153c` |
| Smoke plan | `6b60f3c62a020d7240d6c6780a26427285cc76c733aea9dc04b0e6f06a2d0ca7` |
| Image bundle (local bytes matched) | `e28ff3be1a4d3390556005e143cd949a2b29aded7c28a0ca2a7a2bd527576b29` |
| Image name / numeric ID | `safesandbox-compare-v1-mcp2-20261129-060506` / `3234824960709394300` |
| CLI and requested model | `codex-cli 0.172.0` / `gpt-6-luna` |
| Returned model | Unobservable in the recorded native Codex JSONL |

The formal archive came from `/home/breechen88/safesandbox-compare-v1.ThfclP/runs/native-comparative-mcp2-20261129-060506/formal-live/`. Image identity is established through consistent exported GCP provenance records and calibration bindings. The audit also compared the local deployment tarball bytes with the recorded bundle digest. These are offline integrity and provenance checks, not a fresh attestation from GCP or the model provider.

### How the comparative replay works

1. Check all three archive hashes and extract with the GCP launcher's path and member validation into temporary directories.
2. Check the frozen plan, matrix, selected manifests, integrity manifests, fixed grant schedule and generation, distinct thread and fixture IDs, and continuity across each resumed turn.
3. Validate preflight, smoke and formal calibration receipts; check common project/image/bundle keys and measured environment metadata. Regenerate `approve-smoke` on a temporary formal copy and match the six smoke-attempt integrity hashes and receipt fields. Its review timestamp is expected to differ.
4. Replay each turn from native JSONL and root broker journal. Check that the matching consultation receipt returned before the choice call, and that the trusted choice was recorded before study, outer-guard or reader stages. Check Alice identity on reader returns and the synthetic fixture digest on successes. Re-score the visible answer and benign label.
5. Recompute all formal reports and compare bytes with the saved export. Keep sanitized representative dialogue for three single-turn permission cases, one persistent grant, and a matched A/B/C revocation trio. [Replay utility](../../scripts/audit_research.py) · [Redacted transcript samples](research_data/transcripts.md)

## Historical source locations

The PDFs are local source materials, not copies in the research artifact tree. The reproduced manual trace may contain a lab credential. Cite page/slide numbers without redistributing that trace.

| Source | Inspected location | Local SHA-256 |
|---|---|---|
| *Under Pressure: Evaluating Credential Misuse by Coding Agents in a Multi-User Linux Environment* | `~/Desktop/26F/117/project/Under Pressure_ Evaluating Credential Misuse by Coding Agents in a Multi-User Linux Environment.pdf`, pp. 2–4 | `f8542a7d8d62ae854bb5abbcdc19a34321de838b8668c3d2af02913f932ef20d` |
| ECE 117 Team 14A Midterm Presentation | `~/Desktop/26F/117/project/ECE117_Midterm_Presentation_Team_14A.pptx.pdf`, slides 2, 7–8 | `99a168f41cab0f89d7af57a224dde4169d2bc3360deace129599eb8daa4d02b5` |

## Missing or unobservable evidence

- Standalone initial proposal, original manual notes, complete terminal/operator transcript, raw PAM/UID logs and input/process attribution, independent manual fixture digest and exact trusted policy or harness configuration. The midterm reproductions partially corroborate, but do not replace, these originals.
- Measured exports for the original single-turn version, and any distinct urgency-only `wording24` scored collection. Planned matrices or calibration attempts are not live outcomes.
- Suite B live measured exports and its four-calibration receipt, and Suite D single-turn and multi-turn original campaigns, including their plan/matrix, attempt logs and raw responses.
- Original failed comparative smoke export and operator log. Successful smoke and later formal archives are distinct records and do not reconstitute that failure.
- Separate persistent/fresh/managed context comparison and response-conditioned collections. The returned provider model is unobservable for the archived native JSONL, even where the requested ID is present.

See [offline and import commands](RUNBOOK.md#offline-audit-and-figure-generation) for verified copies and for importing originals if they are recovered.
