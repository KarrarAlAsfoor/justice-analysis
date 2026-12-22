# Methodology v0.1

## Evidence dossier

A case has a version, ID, question, sources, claims, interpretations, remedies, and open questions. Sources carry a locator and an independence group. Claims link sources to supporting, contradicting or contextual passages. Claim status is an analyst annotation, not an engine finding. Source group assignments also require human review.

Before adjudicating responsibility, define harms, rights, standards of proof, jurisdiction and the decision-maker. Distinguish inability to determine guilt from inability to choose a prudent action.

## Remedy comparison

Users explicitly supply criterion weights and outcome intervals on defined 0..1 scales, with higher always better. Each outcome states whether it is measured, estimated or assumed and gives a rationale. We normalize weights, compute weighted lower and upper utility bounds, and name a conditional robust winner only when its lower bound exceeds every alternative's upper bound. Missing active-criterion outcomes cause abstention. Overlap yields no robust winner.

These intervals are not confidence intervals. The model assumes additive preferences and can miss interactions. Do not mix incompatible scales. Ethical and legal constraints must be reviewed before a remedy is admitted; they cannot be bought off through higher utility. The current engine does not enforce those constraints automatically.

Use `python -m justice_analysis sensitivity examples/synthetic.json --scenarios examples/weight-scenarios.json` to compare named weight scenarios. A stable result requires the same conditional robust winner in every supplied scenario; abstention or overlap in any scenario prevents that designation. Scenario counts are not probabilities. This implementation varies weights, not outcome bounds.

Repeat comparison under alternative plausible weights and bounds before interpreting results. A result robust under one weight vector is not robust across all reasonable value systems. No population-based calibration is claimed.

## Bias review

The implemented audit detects structural evidence gaps and contradictions. It does not infer dishonesty or automatically identify psychological bias. Human reviewers should examine confirmation bias, hindsight, collective blame, coercion, circular sourcing, selection bias and alternative explanations. Publish disagreement and correction history.

## Is further investigation worthwhile?

Record the decision at stake, the missing fact, the feasible test, its cost, possible harms and whether either result would change the decision. If it cannot change the decision, prioritize another question. A numerical value-of-information estimate requires a defensible decision model and observation probabilities; neither should be fabricated.

## Historical pilot

Question: Which responses to Uthman's killing could plausibly have advanced accountability while reducing civil-war risk, given information and capacity available at the time?

First define outcomes: preserving unity, protecting civilians, lawful accountability, legitimacy, or succession stability. Collect sources with publication dates, original language, passages, transmission dependencies and scholarly disagreements. Keep later knowledge separate from information available to contemporary actors. No source collection or historical adjudication is completed in v0.1.
