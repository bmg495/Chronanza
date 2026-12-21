########################################
# CHRONANZA | EXCEL TRIVIA IMPORTER
########################################
# Script:       import_excel.py
# Version:      1.1.0
# Description:  Imports and validates CEO-maintained Excel trivia into the JSON catalog.
# Author:       Chronanza Development Team
# Maintainer:   Chronanza Development Team
# Email:        Not specified (retain original author contact when provided)
# Copyright:    Copyright (c) 2026 Chronanza. All rights reserved.
#
# Revision History:
# 1.1.0 | 2026-12-20 | Read the full Database sheet, preserve history, skip matching events and resolve ID collisions.
# 1.0.1 | 2026-11-20 | Standardized documentation, section structure, and naming presentation.
#
########################################
# IMPORTS
########################################

import json
from pathlib import Path
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'puzzles.json'
catalog = json.loads(path.read_text(encoding='utf8'))
facts = catalog['facts']
ids = {f['id'] for f in facts}
if len(ids) != len(facts):
    raise ValueError('Duplicate IDs in existing catalog')


def key(label, year):
    return ' '.join(label.casefold().split()), year


def topic_name(topic):
    return {'Buisness & Brands': 'Business & Brands', 'US history': 'US History'}.get(topic, topic)


events = {}
for f in facts:
    f['topic'] = topic_name(f['topic'])
    events.setdefault(key(f['label'], f['year']), f)

sheet = load_workbook(ROOT / 'Chronanza.xlsx', read_only=True, data_only=True)['Database']
added = skipped = renamed = 0
for n, row in enumerate(sheet.iter_rows(min_row=2, max_col=6, values_only=True), 2):
    if not any(row):
        continue
    base, topic, sub, label, _, description = [str(v or '').strip() for v in row]
    year = row[4]
    if not all([base, topic, label, description]) or not isinstance(year, (float, int)) or int(year) != year:
        raise ValueError(f'Invalid Database row {n}')
    event = key(label, int(year))
    if event in events:
        skipped += 1
        continue
    uid = base
    suffix = 1
    while uid in ids:
        suffix += 1
        uid = f'{base}-{suffix}'
    renamed += uid != base
    ids.add(uid)
    entry = dict(id=uid, topic=topic_name(topic), subcategory=sub, label=label,
                 year=int(year), fact=description, lastUsed=None, usageHistory=[])
    events[event] = entry
    facts.append(entry)
    added += 1

temp = path.with_suffix('.json.tmp')
temp.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
temp.replace(path)
print(f'{added} added, {renamed} assigned suffixes, {skipped} existing events skipped, {len(facts)} total')
