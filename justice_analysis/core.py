"""Validate evidence dossiers and compare explicitly supplied outcome intervals."""
import math


class InvalidCase(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidCase(message)


def index(items, kind):
    require(isinstance(items, list), f'{kind} must be a list')
    result = {}
    for item in items:
        require(isinstance(item, dict), f'{kind} entries must be objects')
        key = item.get('id')
        require(isinstance(key, str) and key.strip(), f'{kind} needs an id')
        require(key not in result, f'duplicate {kind} id: {key}')
        result[key] = item
    return result


def validate(case):
    require(isinstance(case, dict), 'case must be an object')
    require(case.get('schema_version') == 1, 'unsupported schema_version')
    for field in ('id', 'title', 'question'):
        require(isinstance(case.get(field), str) and case[field].strip(), f'missing {field}')
    sources = index(case.get('sources', []), 'source')
    claims = index(case.get('claims', []), 'claim')
    interpretations = index(case.get('interpretations', []), 'interpretation')
    index(case.get('remedies', []), 'remedy')
    for source in sources.values():
        for field in ('title', 'locator', 'independence_group'):
            require(isinstance(source.get(field), str) and source[field].strip(), f'source needs {field}')
    for claim in claims.values():
        require(bool(claim.get('text')), 'claim needs text')
        require(claim.get('status') in ('unresolved', 'supported', 'disputed', 'refuted'), 'invalid claim status')
        evidence = claim.get('evidence', [])
        require(isinstance(evidence, list), 'evidence must be a list')
        for entry in evidence:
            require(isinstance(entry, dict), 'evidence entry must be an object')
            require(entry.get('source_id') in sources, 'unknown evidence source')
            require(entry.get('relation') in ('supports', 'contradicts', 'context'), 'invalid evidence relation')
            require(bool(entry.get('passage_locator')), 'evidence needs passage_locator')
        if claim['status'] in ('supported', 'refuted'):
            required = 'supports' if claim['status'] == 'supported' else 'contradicts'
            require(any(e['relation'] == required for e in evidence), f'{claim["status"]} claim needs matching evidence')
    for interpretation in interpretations.values():
        require(bool(interpretation.get('description')), 'interpretation needs description')
        require(isinstance(interpretation.get('claim_ids', []), list), 'claim_ids must be a list')
        require(all(c in claims for c in interpretation.get('claim_ids', [])), 'unknown interpretation claim')
    for remedy in case.get('remedies', []):
        require(bool(remedy.get('description')), 'remedy needs description')
    return case


def audit(case):
    validate(case)
    sources = {s['id']: s for s in case.get('sources', [])}
    findings = []
    for claim in case.get('claims', []):
        evidence = claim.get('evidence', [])
        directions = {e['relation'] for e in evidence}
        groups = {sources[e['source_id']]['independence_group'] for e in evidence if e['relation'] != 'context'}
        if not evidence:
            findings.append({'claim_id': claim['id'], 'flag': 'missing_evidence'})
        if directions >= {'supports', 'contradicts'}:
            findings.append({'claim_id': claim['id'], 'flag': 'conflicting_evidence'})
        if len(groups) == 1:
            findings.append({'claim_id': claim['id'], 'flag': 'single_source_family'})
        if claim['status'] == 'unresolved':
            findings.append({'claim_id': claim['id'], 'flag': 'unresolved'})
    return {'case_id': case['id'], 'findings': findings, 'note': 'Flags request review; they do not establish guilt or detect every bias.'}


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def compare(case, weights):
    """Interval utility comparison, never a probability or a measure of guilt.

    Outcome intervals use user-defined 0..1 scales, higher always preferable.
    Missing outcomes cause abstention. Robust winners must strictly beat every
    other option across all supplied intervals under these specific weights.
    """
    validate(case)
    require(isinstance(weights, dict) and bool(weights), 'provide criterion weights')
    require(all(finite_number(w) and w >= 0 for w in weights.values()), 'weights must be finite and nonnegative')
    require(any(w > 0 for w in weights.values()), 'positive weight required')
    total = sum(weights.values())
    require(math.isfinite(total), 'weight sum must be finite')
    active = {k: w / total for k, w in weights.items() if w > 0}
    options = case.get('remedies', [])
    if len(options) < 2:
        return {'status': 'abstain', 'reason': 'at least two remedies required'}
    intervals = {}
    for remedy in options:
        outcomes = remedy.get('outcomes', {})
        require(isinstance(outcomes, dict), 'outcomes must be an object')
        lo = hi = 0.0
        for criterion, weight in active.items():
            outcome = outcomes.get(criterion)
            if outcome is None:
                return {'status': 'abstain', 'reason': f'missing {criterion} outcome for {remedy["id"]}'}
            require(isinstance(outcome, dict), 'outcome must be an object')
            bounds = outcome.get('range')
            require(isinstance(bounds, list) and len(bounds) == 2, 'range needs two bounds')
            require(all(finite_number(n) for n in bounds), 'bounds must be finite numbers')
            require(0 <= bounds[0] <= bounds[1] <= 1, 'bounds must satisfy 0 <= low <= high <= 1')
            require(outcome.get('basis') in ('measurement', 'estimate', 'assumption'), 'outcome needs basis')
            require(bool(outcome.get('rationale')), 'outcome needs rationale')
            lo += weight * bounds[0]
            hi += weight * bounds[1]
        intervals[remedy['id']] = [lo, hi]
    winners = [key for key, bounds in intervals.items() if all(bounds[0] > other[1] for name, other in intervals.items() if name != key)]
    return {'status': 'conditional_robust_winner' if winners else 'no_robust_winner', 'winner': winners[0] if winners else None, 'intervals': intervals, 'weights': active, 'note': 'Conditional on supplied scales, weights and bounds. Utilities are not probabilities, facts, or verdicts.'}


def sensitivity(case, scenarios):
    """Evaluate named weight scenarios; coverage is limited to supplied scenarios."""
    validate(case)
    require(isinstance(scenarios, dict) and bool(scenarios), 'provide named weight scenarios')
    require(all(isinstance(name, str) and name.strip() for name in scenarios), 'scenario names must be nonempty strings')
    results = {name: compare(case, weights) for name, weights in scenarios.items()}
    winners = {result.get('winner') for result in results.values()}
    stable = len(winners) == 1 and None not in winners
    return {
        'case_id': case['id'],
        'status': 'stable_across_supplied_scenarios' if stable else 'not_stable_across_supplied_scenarios',
        'winner': next(iter(winners)) if stable else None,
        'scenarios': results,
        'note': 'Named scenarios are analyst choices, not a probability distribution or exhaustive coverage of possible values.'
    }


def report(case):
    review = audit(case)
    sources = {source['id']: source for source in case.get('sources', [])}
    lines = [f'# {case["title"]}', '', case['question'], '', 'Claim status is an analyst annotation, not an engine verdict.', '', '## Evidence review', '']
    for claim in case.get('claims', []):
        lines.append(f'- {claim["id"]} [{claim["status"]}]: {claim["text"]}')
        for entry in claim.get('evidence', []):
            source = sources[entry['source_id']]
            lines.append(f'  - {entry["relation"]}: {source["id"]}, {source["title"]}; {source["locator"]}; passage: {entry["passage_locator"]}; source family: {source["independence_group"]}')
    lines.extend(['', '## Competing interpretations', ''])
    for item in case.get('interpretations', []):
        lines.append(f'- {item["id"]}: {item["description"]} (claims: {", ".join(item.get("claim_ids", [])) or "none linked"})')
    lines.extend(['', '## Proposed remedies', ''])
    lines.extend(f'- {item["id"]}: {item["description"]}' for item in case.get('remedies', []))
    lines.extend(['', '## Review flags', ''])
    lines.extend(f'- {f["claim_id"]}: {f["flag"]}' for f in review['findings'])
    lines.extend(['', '## Open questions', ''])
    lines.extend(f'- {q}' for q in case.get('open_questions', []))
    lines.extend(['', 'No probability of guilt or historical counterfactual is inferred by this report.', ''])
    return '\n'.join(lines)
