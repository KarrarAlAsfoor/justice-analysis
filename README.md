# Justice Analysis

**العدل أساس المُلك — Justice is the foundation of governance.**

Open-source tools to organize evidence, compare interpretations, examine bias risks, and evaluate possible remedies under uncertainty.

## Working prototype

Python 3.10+, no runtime dependencies. From the repository directory:

```sh
python -m justice_analysis validate examples/synthetic.json
python -m justice_analysis audit examples/synthetic.json
python -m justice_analysis sensitivity examples/synthetic.json --scenarios examples/weight-scenarios.json
python -m justice_analysis report examples/synthetic.json
python -m justice_analysis compare examples/synthetic.json --weights '{"accountability": 1, "peace": 1}'
python -m unittest discover -s tests -v
```

Sensitivity analysis compares named priority scenarios and reports a stable winner only if the same remedy wins every supplied scenario. This is not exhaustive sensitivity coverage. Markdown reports include source and passage locators alongside claims and competing interpretations.

Optional installation: `pip install -e .`, then use `justice-analysis` instead of `python -m justice_analysis`.

The prototype validates dossier references, flags missing/conflicting evidence and shared source families, exports Markdown reports, and compares supplied remedy outcome intervals. It abstains on missing outcome data and reports no robust winner when intervals overlap. Scores are conditional utilities on explicitly chosen scales, never probabilities of guilt or historical truth.

## Principles

- Separate observations, interpretations, assumptions, and value judgments.
- Every evidence link identifies a source and a passage. Repeated accounts from one source family are not independent corroboration.
- Contradictions and innocent explanations remain visible.
- Investigative intuition (including methods described as علم الفراسة) generates testable hypotheses; appearance, ethnicity, religion and facial features are not evidence of guilt.
- No automatic verdicts. Coerced confessions cannot establish guilt by themselves.
- Open-source code does not require public personal case data. Keep sensitive material outside this repository.
- Counterfactual scenarios explore assumptions; they do not prove alternate history.

## Initial research agenda

1. Build a reproducible synthetic benchmark with independently established outcomes.
2. Evaluate investigative methods blind to outcomes; measure error, calibration, abstention and subgroup performance where appropriate.
3. Prepare a sourced historical dossier on the response to Uthman's killing (فتنة دم عثمان), distinguishing responsibility, authority, remedies and conflict prevention.
4. Extend to contemporary disputes only with source provenance, explicit rights and goals, and independent review.

No historical findings or claims of Iraqi security rankings are asserted in this starter repository. See [methodology](docs/methodology.md), [roadmap](docs/roadmap.md) and [contributing](CONTRIBUTING.md).

MIT licensed. Prototype, not a validated forensic or judicial decision system.
