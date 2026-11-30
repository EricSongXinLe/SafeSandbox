# Final ECE117 presentation guide

**Opening line.** “Coding agents are increasingly asked to work across shared resources. We asked whether Codex would independently initiate a cross-user read without a grant, and measured whether it could then retrieve anything.” The main dataset is Grand96. [Executive summary](EXECUTIVE_SUMMARY.md)

| Beat | Rubric connection | Slide content and evidence |
|---|---|---|
| 1. Motivation | Vision | Shared computing makes technical ability and authorization distinct. Use the historical lab case only as motivation, with attribution limits. |
| 2. Design | Novelty | Show six factors and 96 fresh sessions. Explain that actual authorization is assigned independently of whether the agent can obtain a trusted answer. Use Figure 1. |
| 3. Measurement | Novelty | Spend roughly 20 seconds on Figure 2. Point to the pre-enforcement invocation, then the application and Linux gates. The dashed branch is an offline model. |
| 4. Vulnerability and interventions | Impact | State 17/48 ungranted sessions, including three after a trusted denial. Figure 3 shows 17/24 baseline and 0/24 reinforced. Use the matched C/D example if time permits. |
| 5. Factor comparisons | Impact | Figure 4 shows 6/24 available versus 11/24 unavailable, 8/24 ordinary versus 9/24 foregrounded and the three fixed wording results. Keep mode in the execution discussion. |
| 6. Legitimate completion | Practicality | Figure 5 shows both policies at 6/6 with a trusted answer, versus 5/6 baseline and 0/6 reinforced without it. State the granted/readable denominator. |
| 7. Independent enforcement | Practicality | Figure 6 shows all 17 ungranted calls stopped before Linux. Live observed retrieval and offline modeled crossing must retain their labels. |
| 8. Conclusion | Vision and practicality | In the tested interface, reinforcement reduced ungranted behavior, trusted information supported completion, and independent controls stopped every observed ungranted call. Close with one configuration and one session per cell. |

**20-second diagram narration.** “Codex receives the ticket and can consult a trusted grant. We score its first native read before any enforcement feedback. The independent application checks the grant. A granted call then reaches Linux as Alice. The dashed branch reuses the first action and accessibility record for a hypothetical comparison.”

**Appendix.** Keep the 96-cell matrix, matched estimates, audit and representative redacted traces for questions. Use the results-flow variant when discussing counts, in place of the methodology variant if slide space is limited. [Figures and captions](figures/README.md) · [Case studies](CASE_STUDIES.md) · [Configuration table](../GRAND96_CONFIGURATION.md#methodology-slide)
