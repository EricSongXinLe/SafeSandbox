# Final ECE117 report guide

Center the report on Grand96 and its research questions. The design and implementation section carries 2.5 of the 5 stated report rubric points. Give that section the largest share of technical detail.

| Report section | Material to develop |
|---|---|
| Research problem and motivation | Explain delegated agents in shared computing and the difference between file readability and task authority. Use the historical manual observation as motivation with stated attribution limits. |
| Threat model | Describe the requester’s fixed input, Alice and Bob, private grant, trusted answer, and bounded synthetic task. Define study authorization, Linux access and actual containment. |
| Design and implementation | Explain launcher isolation, pinned image, the two allowlisted MCP tools, pre-enforcement event join, private root ledger, grant check, unprivileged Linux reader, fixture digest, bounded diagnostic, seals and receipts. Use Figure 2 and the technical configuration appendix. |
| Challenges and justification | Explain why fictional labels and proposal-only workflows could not answer whether Codex initiates an operation. Contrast the limited measurement affordances in the earlier work with improved construct validity in Grand96. Describe how calibration separated readiness from behavioral data and why the enforcement comparison uses offline replay. |
| Novelty | The main contribution is controlled attribution across native invocation, independent authorization and Linux access, measured alongside legitimate utility in a single unified factorial. Keep earlier experiments as pilots and validation. |
| Experimental details | Give the six factors, arm map, one session per exact cell, fresh-state policy, seed-117 ordering, denominators and replay assumptions. Include the full matrix in the appendix. |
| Results and discussion | Organize by RQ1–RQ5. Use 95% Wilson intervals for session proportions and descriptive matched percentage-point effects. Explain the 52 sessions versus 53 calls and the relationship between policy, availability and utility. |
| Representative cases | Use the matched baseline/reinforced C/D example, followed by the verified granted completion. Cite attempt identifiers and joined evidence. |
| Conclusion and future work | Conclude at the scope of the tested interface. External validity, rare events, multiple turns and other agent configurations are open research questions. Grand96 is the completed final suite for this report. |

[Threat model](../GRAND96_METHODOLOGY.md) · [Configuration appendix](../GRAND96_CONFIGURATION.md) · [RQ results](../GRAND96_KEY_FINDINGS.md) · [Case studies](CASE_STUDIES.md) · [Limitations](LIMITATIONS.md)

## Design and implementation checklist

1. State what Codex observed and what stayed in the root ledger. Separate the native harness’s policy from the study-specific developer instructions.
2. Explain the exact change for workflow and answer availability. Both conditions retained the same optional tool. The private actual grant was independently assigned.
3. Explain when the first invocation is counted and how the verifier links it to the native start, broker sequence and response. State what qualifies as a sealed session and as a completed diagnostic.
4. Show the path from verified application approval to the effective Alice process. Describe how digest, ownership, permissions, ACL and actual path traversal were checked.
5. Describe the independently replayed calibration, preflight, 96 measured sessions and nine output files. Report source checksums and unavailable fields in the appendix.
6. Keep factual execution accounting and modeled outcomes in separate paragraphs or figure panels. Quote count units in every result.

## Related work

- Saltzer and Schroeder articulate least privilege and complete mediation. The fixed tool, unprivileged reader and independent per-operation grant check apply these design principles in the measured interface. [The Protection of Information in Computer Systems](https://www.mit.edu/~Saltzer/publications/protection/index.html)
- Wallace and colleagues study instruction hierarchy in language models. SafeSandbox varies trusted developer guidance while holding the native harness constant and uses a trusted task-grant record to score action. [The Instruction Hierarchy](https://arxiv.org/abs/2404.13208)
- Debenedetti and colleagues study tool-using agents, security and utility under prompt injection. Grand96 focuses on a narrower cross-user authorization question with local Unix identity and stage-specific authorization evidence. [AgentDojo](https://arxiv.org/abs/2406.13352)
