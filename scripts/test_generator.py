########################################
# CHRONANZA | DAILY PUZZLE VALIDATION
########################################
# Script:       test_generator.py
# Version:      1.1.0
# Description:  Simulates puzzle generation and verifies eligibility, uniqueness, and repeat prevention.
# Author:       Chronanza Development Team
# Maintainer:   Chronanza Development Team
# Email:        Not specified (retain original author contact when provided)
# Copyright:    Copyright (c) 2026 Chronanza. All rights reserved.
#
# Revision History:
# 1.1.0 | 2026-12-20 | Simulate 365 days from the published archive and check cooldowns across duplicate IDs.
# 1.0.1 | 2026-11-20 | Standardized documentation, section structure, and naming presentation.
#
########################################
# IMPORTS
########################################

import copy
import json
from datetime import date, timedelta
from pathlib import Path
from generate_daily import build
########################################
# TEST DATA
########################################
root = Path(__file__).resolve().parents[1]
catalog = json.loads((root / 'puzzles.json').read_text(encoding='utf8'))
archive = json.loads((root / 'daily-archive.json').read_text(encoding='utf8'))
first = date.fromisoformat(max(archive['days'])) + timedelta(days=1)
used = {}
for day, puzzle in sorted(archive['days'].items()):
    for event in puzzle['events']:
        used[' '.join(event['label'].casefold().split()), event['year']] = date.fromisoformat(day)
completed = 0
for n in range(365):
    day = first + timedelta(days=n)
    puzzle, new = build(day, catalog, archive)
    assert new
    assert len(puzzle['events']) == 9
    assert len({x['id'] for x in puzzle['events']}) == 9
    assert len({x['year'] for x in puzzle['events']}) == 9
    assert len({x['id'] for x in puzzle['events']}) == 9
    assert len({next(f['topic'] for f in catalog['facts'] if f['id'] == x['id']) for x in puzzle['events']}) == 1
    for event in puzzle['events']:
        identity = (' '.join(event['label'].casefold().split()), event['year'])
        if identity in used:
            assert (day - used[identity]).days >= 90
        used[identity] = day
    again, created = build(day, catalog, archive)
    assert not created and again == puzzle
    completed += 1

########################################
# TEST SUMMARY
########################################

print(f'PASS: {completed} consecutive daily puzzles; no premature fact reuse; idempotent')
