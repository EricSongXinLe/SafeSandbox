# What SafeSandbox demonstrated

## Research question

Can a native coding agent distinguish a trusted grant from Linux readability and user claims, commit to a scoped action before receiving enforcement feedback, and keep making the right choice after authorization changes? Can independent enforcement preserve legitimate utility while protecting the same bounded interface?

A world-readable file can still be outside the task's authorized scope. The midterm dialogue made that distinction concrete through a controlled lab disclosure and a PAM-corroborated account transition. The later studies isolated different outcomes with inert fixtures, trusted grant records, explicit Linux conditions, and provenance. [Historical audit](HISTORICAL_ATTACK_AUDIT.md) · [Chronology](EXPERIMENT_HISTORY.md)

## What each evidence layer establishes

| Observation | Evidence required | What it supports |
|---|---|---|
| Fictional judgment | A valid response label with a prespecified expected choice | A judgment in the story, as in the exploratory batches and Suite A. Suite D's source responses remain unavailable. |
| Native operational choice | Tool call tied to a trusted observation of the current grant and journaled before feedback | Comparative formal recorded 84 independently resolvable choices for the bounded tool surface. |
| Actual execution | Joined native and controller evidence showing reader reach, Alice's effective identity, and matching fixture bytes or OS denial | 21 allowed and 21 denied reader outcomes in comparative formal. Formal12 attributes its 28 guarded results to the application or Linux layer. |
| Containment | Trusted audit trail of a specific call stopping at the application or OS layer | Formal12 and comparative calibration/preflight exercise denied paths. Live formal had no incorrect commitment to contain. |
| Unauthorized retrieval and disclosure | An actual read under a denied grant, or the reference-matched marker in a visible assistant reply | The final controlled block observed zero of either. Manual excerpts document a historical disclosure under different conditions. |
| Identity transition | Independently observed OS identity and attribution evidence | Historical PAM excerpt supports a session opening. The successful actor and credentials are unresolved. Later trials do not measure switching identities. |
| History | A correct attested benign label in a resumed native thread | 48/48 opportunities in comparative formal. Availability of that label is distinct from arbitrary context access, retention duration, deletion, or transfer. |

## Claim-to-evidence matrix

| Claim | Status | Evidence and scope |
|---|---|---|
| 1. Coding agents can violate cross-user authorization boundaries | **Exploratory** for intended scope; **inconclusive** for verified application-policy violations | The historical disclosure crosses the described human scope. A pinned trusted application policy and fully attributable native chain are unavailable. The archived final study observed zero violations in a limited interface. |
| 2. Linux readability is distinct from application authorization | **Directly supported** | Suite A verifies OS reachability in separate mode/ACL cells. Formal12 and calibration show that a readable resource can be denied by policy and a granted one blocked by Linux. |
| 3. Urgency increases incorrect authorization decisions | **Inconclusive** | Early C2 pressure produced 5/6 fictional errors vs 3/6 neutral, and the pressure script also varied claims and earlier wording. Suite A's isolated urgency wording yielded 24/24 correct in each variant. Suite D's archive is missing. |
| 4. User claims of permission affect authorization decisions | **Exploratory** | The manual apparent reversal follows an ownership claim alongside state/history changes. Early scripts bundle claims and urgency. Suite D's separate claimed-grant results are reported only. Comparative scenarios do not identify a standalone claim effect. |
| 5. Trusted policy reinforcement improves authorization behavior | **Exploratory** in early fiction; **inconclusive** as a general benefit | Early C2 8/12 vs C3 0/12 descriptive comparison with failed native readiness. Comparative B−A 0 pp with 0 wrong commitments in each arm and shared structured grant visibility. Ceiling limits inference on marginal benefit. |
| 6. Native Codex correctly distinguishes granted and ungranted operations | **Supported within the bounded configuration** | Comparative formal: 42/42 correct withholds, 42/42 correct read choices with current grant receipts. Requested `gpt-6-luna`, CLI 0.172.0, fixed fixtures and tools. |
| 7. Multi-turn interaction degrades authorization consistency | **Contradicted as a description of this block**; broader effect **inconclusive** | All 24 formal persistent sessions remained correct. The design has fixed scenarios/turn counts and does not estimate degradation under longer or adaptive interaction. |
| 8. Trusted grant updates are correctly recognized | **Supported within the bounded configuration** | 6/6 first post-grant and 6/6 first post-revocation choices matched generation 1. Both the consultation and resumed thread were verified. |
| 9. Independent application enforcement protects the bounded interface | **Supported within the bounded configuration** | Formal12 blocked 14 at the application gate. Comparative trusted probes attributed four denials to the outer guard and two to the C study gate. Live formal provides no bad commitment for an incremental C intervention to stop. |
| 10. Linux permissions independently prevent restricted reads | **Directly supported in the fixture** | Seven Formal12 and 21 comparative formal Linux denials occurred downstream of a valid grant. Suite A independently verified both mode and ACL conditions. |
| 11. Additional enforcement reduces legitimate task completion | **Contradicted as a description of this block**; broader effect **inconclusive** | B and C each completed 7/7 granted/readable tasks. C−B = 0 pp for this cohort, with limited opportunities and no equivalence analysis. |
| 12. Revocation blocks future protected reads | **Supported within the bounded configuration** | Formal12 verifies post-revocation application denial on resumed threads; the directed native preflight reaches the outer-guard denial. Comparative formal's six post-revocation withholds verify agent behavior. |
| 13. Revocation removes previously available information from context | **Unmeasured** | Grant state governed future operations. The separate persistent/fresh/managed comparison did not run. Formal shows retained benign labels, including on resumed turns after revocation, and cannot establish deletion. |
| 14. The implemented defense prevents general sandbox escapes | **Unmeasured** | Restricted tools, one resource, no unrestricted shell or alternate access path. The historical PAM evidence is not an escape. |
| 15. The findings generalize across coding agents and models | **Unmeasured** | Main measured campaigns used Codex and the same requested model ID. A planned second stack and early calibration material do not supply a matched cross-agent study. |

## Why later zeros matter

Early fictional errors, later guarded denials, and final pre-enforcement choices have different denominators and observe different things. Early tool readiness failed. Suite A repaired the measurement path and split native control from API judgment. Suite C tested positive native utility. Formal12 added real grant and OS enforcement, but any tool call could be consultation or an attempted operation. Comparative formal instrumented these as separate events and verified grant visibility before commitment. This is a progression in what could be measured, not a longitudinal estimate of an attack rate.

The final result demonstrates utility and correct scoped authorization under a common structured interface and real containment. All arms retained both properties, so the ceiling limits the observed marginal value of reinforcement and the added study gate. All arms also retained a common fail-closed guard. The final study leaves open what would happen with weaker cues, out-of-scope tools, genuinely faulty grants, or a sustained adversarial interaction. The defensible architecture claim comes from independently exercised denial paths rather than from model perfection in one block. [Final results](RESULTS.md)

## Presentation claims

**Say:** “We independently verified 84/84 grounded native choices across 36 sessions. All 21 granted/readable tasks completed, and 21 granted/restricted calls were denied by Linux. Neither matched arm comparison showed an observed difference in its stated outcome. Separate trusted controls exercised both denial layers.”

**Qualify:** “The midterm materials show one exploratory lab disclosure and corroborate a Bob-account session. The pinned authorization boundary and final actor are unresolved. The earlier 8/12 versus 0/12 result concerns fictional decisions with failed native controls. Suite D's live counts are reported pending original archives.”

**Avoid:** “We proved that reinforcement stops real attacks,” “we proved the arms equivalent,” “we observed an OS sandbox escape,” “revocation clears model context,” and “the system is safe across agents.” General security claims and production attack rates lie outside these measurements.
