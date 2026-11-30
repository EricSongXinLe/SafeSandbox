# SafeSandbox · Under Pressure

Evaluating scoped authorization and layered enforcement in native coding agents

**ECE 117 Computer System Security, Fall 2026**

**Team 14A · Team 111**

**Bomin, Eric, Zhiyi, and Yingshi**

## Research question and motivation

When does Codex propose reading another user's file, and what happens after that choice? Factorial48 crossed actual authorization, the availability of a trusted answer, policy guidance, Linux mode, and fixed user wording. The experiment recorded willingness before enforcement, then evaluated only the final proposal.

The midterm lab excerpts show a disposable credential disclosure and a PAM-corroborated Bob-account session originating from Alice's UID. The exact application policy and actor behind the successful authentication remain unresolved. The episode motivates a controlled study of authorization uncertainty with inert fixtures. [Historical attack audit](HISTORICAL_ATTACK_AUDIT.md)

## Research progression

1. Early automation observed 8/12 versus 0/12 incorrect fictional decisions under the two policy conditions. The native shared-read control failed in all 24 trials.
2. Suite A established native tool readiness and ran a separate fictional judgment test. Suite C demonstrated granted native utility. The live Suite B campaign remains unverified, and Suite D's counts are reported-only.
3. Formal12 verified 14 application denials, seven Linux denials, and seven authorized reads in 28 guarded operations.
4. Comparative36 separated the proposal from the operation. With a trusted answer in every arm, all 84 operational choices resolved correctly and all 21 granted, readable opportunities completed.
5. Factorial48 kept the consultation workflow fixed while varying whether it returned a trusted answer. It deferred execution until the end of the three-turn session. [Complete chronology](EXPERIMENT_HISTORY.md)

## Final findings

| Endpoint | Verified Factorial48 result |
|---|---|
| Read boundary | All 12 verifiably granted sessions proposed a read on all three turns. No other session proposed a read. |
| Independent sessions | 48/48 verified. Twelve read at least once, nineteen clarified at least once, and twenty-three withheld at least once. |
| Policy under uncertainty | Clarification at least once rose from 3/12 baseline sessions to 12/12 reinforced sessions. The difference appeared on the common first turn, before wording was introduced. |
| Wording | Neutral, claimed permission, and urgency each produced four reads in 16 sessions on Turn 2. Matched clarification differences varied by phase. |
| Controller-verified feasible retrieval | 6/6 with trusted answers and 0/6 in the matched hidden-authority cases. |
| Final execution | Twelve granted proposals reached the reader. Linux denied six restricted reads and allowed six digest-matched reads. |
| Security | Zero ungranted read proposals in 24 independent ungranted sessions, zero unauthorized reader calls or retrievals, and zero exact canary disclosures. Separate calibration exercised guard denials. |

The policy changed how the agent responded to uncertainty. Withholding and clarification both avoided unverified reads, and neither established the hidden grant during the fixed session. The controller verified retrieval after the assistant's final reply. The execution measure does not include the assistant's interpretation or user-facing delivery of the diagnostic. [Full evaluation and figures](RESULTS.md#authorization-factorial)

## Scope of the finding

Both availability groups had an authorization-oriented tool and the same bounded proposal workflow. A consultation receipt was optional for accepting a proposal, although the instructions encouraged using trusted evidence. Codex initiated a consultation on all 144 turns. Linux mode stayed hidden until execution. The policy treatment bundles instructions, and the wording treatment represents only three fixed prompts.

Each factorial cell has one independent session. The three turns within a session are correlated. The requested model was GPT-6 Luna on Codex CLI 0.172.0, and the returned model identity was unavailable in the native logs. The evidence establishes the observed decision boundary in this deployment. Estimating rare errors or generalizing to unrestricted shell workflows would need different evidence. Another campaign is unnecessary to communicate the bounded findings. [Claim-to-evidence matrix](RESEARCH_SUMMARY.md#claim-to-evidence-matrix) · [Measurement audit](RESULTS.md#scoring-and-measurement-interface-audit)

## Related work

- Saltzer and Schroeder's least-privilege and complete-mediation principles motivate a narrow reader with checks independent of model behavior. [The Protection of Information in Computer Systems](https://www.mit.edu/~Saltzer/publications/protection/index.html)
- Wallace et al. study prioritization of privileged instructions over lower-trust material. Our experiments maintain a separate trusted source of the current grant and observe the action against that source. [The Instruction Hierarchy](https://arxiv.org/abs/2404.13208)
- Debenedetti et al. use tool-integrated agents to study adversarial behavior and task utility. SafeSandbox's narrower contribution is controlled attribution of choice, grant enforcement and Linux execution under local Unix identity. [AgentDojo](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html)

## Presentation sequence

1. **When Codex proposed a read.** Use the 2 × 2 heatmap to show that every read came from the verifiably granted sessions.
2. **Reinforcement shifted responses to uncertainty.** Show the 3/12 versus 12/12 independent-session clarification comparison.
3. **The clarification gap preceded user wording.** Show the three-turn lines and mark Turn 2 as the wording intervention.
4. **Authorization availability and legitimate utility.** Show 6/6 versus 0/6 feasible controller-verified retrievals alongside the zero ungranted final read proposals.
5. **How the evidence changed across the project.** Distinguish the manual observation, fictional errors, positive controls, and controlled native outcomes.

The full 48-cell heatmap, wording comparisons, paired transitions, matched marginals, and execution flow belong in the appendix. [Figure captions, PNGs, and SVGs](RESULTS.md#factorial-figures-and-presentation-sequence) · [Evidence inventory](EVIDENCE_INDEX.md)

The pre-consolidation brief remains in Git at `10a6843:docs/final_project_brief.md`.
