#!/usr/bin/env python3
"""Validate and summarize de-identified scores; Python standard library only.

Usage: python3 evaluation/summarize.py evaluation/heldout_scores.csv
The intervals resample cases after averaging judges. They do not estimate
variation across generator runs, judge models, users, or task domains.
"""
import argparse
import csv
import json
import random
import statistics
from pathlib import Path

CRITERIA = (
    'catches_correction', 'checkable_finish', 'grounded',
    'scope_fidelity', 'cost_to_user',
)
METHODS = ('raw', 'baseline', 'candidate')


def summarize(path):
    with Path(path).open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    scores = {}
    word_counts = {}
    for row in rows:
        key = (row['judge'], row['case'], row['method'])
        if key in scores or key[2] not in METHODS:
            raise ValueError(f'Duplicate or unknown assessment: {key}')
        values = [int(row[k]) for k in CRITERIA]
        if any(v not in (0, 1, 2) for v in values):
            raise ValueError(f'Invalid criterion score: {key}')
        if int(row['total']) != sum(values):
            raise ValueError(f'Total does not equal criterion sum: {key}')
        scores[key] = dict(zip(CRITERIA, values), total=sum(values))
        if row.get('words'):
            words = int(row['words'])
            word_key = (row['case'], row['method'])
            if words < 0 or word_counts.get(word_key, words) != words:
                raise ValueError(f'Inconsistent output length: {key}')
            word_counts[word_key] = words
    judges = sorted({j for j, _, _ in scores})
    cases = sorted({c for _, c, _ in scores})
    if not judges or len(cases) < 2:
        raise ValueError('At least one judge and two cases are required')
    expected = {(j, c, m) for j in judges for c in cases for m in METHODS}
    if set(scores) != expected:
        raise ValueError('Incomplete judge/case/method coverage')

    def mean(values):
        return statistics.mean(values)

    averages = {
        m: {k: mean(scores[j, c, m][k] for j in judges for c in cases)
            for k in (*CRITERIA, 'total')}
        for m in METHODS
    }
    judge_means = {
        j: {m: mean(scores[j, c, m]['total'] for c in cases) for m in METHODS}
        for j in judges
    }
    comparisons = {}
    for reference in ('baseline', 'raw'):
        differences = [mean(scores[j, c, 'candidate']['total']
                            - scores[j, c, reference]['total'] for j in judges)
                       for c in cases]
        rng = random.Random(20261220)
        boot = sorted(mean(rng.choices(differences, k=len(cases)))
                      for _ in range(10000))
        comparisons[reference] = {
            'mean_difference': mean(differences),
            'better': sum(d > 0 for d in differences),
            'worse': sum(d < 0 for d in differences),
            'tied': sum(d == 0 for d in differences),
            'exploratory_bootstrap_95pct': [boot[249], boot[9749]],
            'judges_with_higher_candidate_mean': sum(
                judge_means[j]['candidate'] > judge_means[j][reference]
                for j in judges),
        }
    return {
        'cases': len(cases), 'judges': len(judges), 'assessments': len(scores),
        'means': averages, 'judge_means': judge_means,
        'mean_output_words': {
            m: mean(word_counts[c, m] for c in cases) for m in METHODS
        } if len(word_counts) == len(cases) * len(METHODS) else None,
        'candidate_comparisons': comparisons,
        'interval_note': 'Case bootstrap conditional on fixed outputs and judges; exploratory.',
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scores', type=Path)
    args = parser.parse_args()
    print(json.dumps(summarize(args.scores), indent=2))
