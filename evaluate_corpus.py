import argparse
import json
from collections import Counter, defaultdict

from clinical_corpus import CASES, EXPECTED_REJECTIONS
from protection import (
    POLICY_VERSION, ProtectionError, collect_results, component_versions,
    create_analyzer, normalize_text, prepare_review,
)


def significant_positions(text, start, end):
    return {index for index in range(start, end) if text[index].isalnum()}


def evaluate(cases, analyzer=None, *, corpus_name="handwritten-synthetic-clinical-v1", method="safe_harbor"):
    analyzer = analyzer if analyzer is not None else create_analyzer()
    totals = Counter({key: 0 for key in (
        "records", "evaluated_records", "annotations", "covered", "partial", "missed",
        "exposed_annotations", "content_controls", "content_controls_preserved",
        "rejected_inputs", "excluded_annotations", "unexpected_rejections",
        "unexpected_acceptances",
    )})
    categories = defaultdict(Counter)
    misses = []
    statuses = Counter()
    for case in cases:
        totals["records"] += 1
        try:
            text = normalize_text(case.text)
        except ProtectionError:
            totals["rejected_inputs"] += 1
            totals["excluded_annotations"] += len(case.annotations)
            totals["unexpected_rejections"] += int(case.case_id not in EXPECTED_REJECTIONS)
            statuses["rejected_input"] += 1
            continue
        totals["unexpected_acceptances"] += int(case.case_id in EXPECTED_REJECTIONS)
        if len(text) != len(case.text):
            raise ValueError("Corpus normalization changed annotation offsets")
        results = collect_results(text, analyzer)
        covered = {index for item in results for index in range(item.start, item.end)}
        try:
            review = prepare_review(text, analyzer, method=method)
            status = review.status
        except ProtectionError:
            status = "blocked_processing_error"
        statuses[status] += 1
        totals["evaluated_records"] += 1
        for annotation in case.annotations:
            expected = significant_positions(text, annotation.start, annotation.end)
            if not expected:
                raise ValueError("Empty gold annotation")
            hits = expected & covered
            outcome = "covered" if hits == expected else "partial" if hits else "missed"
            totals["annotations"] += 1
            totals[outcome] += 1
            categories[annotation.category][outcome] += 1
            if outcome != "covered":
                exposed = status == "requires_review"
                totals["exposed_annotations"] += int(exposed)
                misses.append({
                    "case_id": case.case_id, "category": annotation.category,
                    "outcome": outcome, "candidate_exposes_fragment": exposed,
                })
        for control in case.controls:
            expected = significant_positions(text, control.start, control.end)
            totals["content_controls"] += 1
            totals["content_controls_preserved"] += int(not (expected & covered))
    count = totals["annotations"]
    return {
        "corpus": corpus_name,
        "policy_version": POLICY_VERSION,
        "requested_method": method,
        "components": dict(component_versions()),
        "totals": dict(totals),
        "full_span_recall": round(totals["covered"] / count, 4) if count else None,
        "categories": {kind: dict(counts) for kind, counts in sorted(categories.items())},
        "statuses": dict(statuses), "misses": misses,
        "limitations": [
            "Synthetic identifier-span recall is not real-world or regulatory validation.",
            "Rejected and withheld records do not count as detector successes.",
            "Only annotated content controls measure over-redaction; this is not overall precision.",
            "Unannotated sensitive concepts and real-world recall remain unmeasured.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", choices=("clinical", "hhs", "condominium"), default="clinical")
    parser.add_argument("--split", choices=("development", "holdout", "all"), default="all")
    args = parser.parse_args()
    cases = CASES
    name = "handwritten-synthetic-clinical-v1"
    method = "safe_harbor"
    if args.corpus == "hhs":
        from hhs_cases import CASES as hhs_cases
        cases = hhs_cases
        name = "hhs-guidance-regressions-v1"
        if args.split != "all":
            parser.error("The HHS regression corpus has no development/holdout split")
    elif args.corpus == "condominium":
        from condominium_corpus import CASES as condominium_cases
        cases = condominium_cases
        name = "handwritten-synthetic-condominium-v1"
        method = "privacy_review"
    selected = [case for case in cases if args.split == "all" or case.split == args.split]
    print(json.dumps(evaluate(selected, corpus_name=name, method=method), indent=2))


if __name__ == "__main__":
    main()
