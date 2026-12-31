"""Finds WAPHA sites that are already in the portal or a government register.

WAPHA was built partly from the same sources, so many of its points are repeats.
A pair counts as the same site if it is:
  - within 100 metres, whatever the names say (WAPHA often gives the company, not the dam), or
  - within 1 km, and at least half of the shorter name's words match.
The closest pairs are taken first, and each site is used once.
Run this only to rebuild data/wapha_matches.csv.
"""
import re

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from match_sites import overlap, words


def to_xyz(latitude, longitude):
    """Points on a globe in km, so nearby points can be found quickly."""
    lat, lon = np.radians(latitude), np.radians(longitude)
    return 6371 * np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


wapha = pd.read_csv('data/sources/wapha_tailings_sites_2023.csv')
known = []
portal = pd.read_excel('data/franks_2021_data_s1.xlsx')
known.append(pd.DataFrame({'site_id': 'GTP-' + portal['GRID_number'].map('{:g}'.format), 'name': portal['tsf'],
                           'latitude': portal['latitude'], 'longitude': portal['longitude']}))
for prefix, file in [('BR-', 'brazil_sigbm_2026-12-29'), ('CL-', 'chile_sernageomin_2026'), ('US-', 'usa_nid_2026-12-29'),
                     ('WA-', 'western_australia_minedex_2026-12-29'), ('ON-', 'ontario_amis_2026-12-29')]:
    table = pd.read_csv(f'data/sources/{file}.csv', dtype={'id': str})
    known.append(pd.DataFrame({'site_id': prefix + table['id'], 'name': table['name'] if 'name' in table else table['mine'],
                               'latitude': table['latitude'], 'longitude': table['longitude']}))
known = pd.concat(known).dropna(subset=['latitude']).reset_index(drop=True)

near = cKDTree(to_xyz(known['latitude'], known['longitude'])).query_ball_point(to_xyz(wapha['latitude'], wapha['longitude']), 1)
known_xyz, wapha_xyz = to_xyz(known['latitude'], known['longitude']), to_xyz(wapha['latitude'], wapha['longitude'])
known_words, wapha_words = known['name'].map(words), wapha['name'].map(words)
numbers = lambda found: {w for w in found if re.fullmatch(r'\d+[a-z]?', w)}

candidates = []
for i, others in enumerate(near):
    for j in others:
        km = np.linalg.norm(wapha_xyz[i] - known_xyz[j])
        a, b = wapha_words[i], known_words[j]
        name = overlap(a, b)
        if numbers(a) and numbers(b) and not numbers(a) & numbers(b):
            name = 0                                       # dam 2 is not dam 3
        if km <= 0.1 or name >= 0.5:
            candidates.append([wapha['id'][i], known['site_id'][j], wapha['name'][i], known['name'][j], km, name])
candidates = pd.DataFrame(candidates, columns=['wapha_id', 'site_id', 'wapha_name', 'known_name', 'distance_km', 'name'])
candidates['score'] = candidates['distance_km'] - 0.3 * candidates['name']

used_wapha, used_known, kept = set(), set(), []
for pair in candidates.sort_values('score').itertuples():
    if pair.wapha_id not in used_wapha and pair.site_id not in used_known:
        used_wapha.add(pair.wapha_id)
        used_known.add(pair.site_id)
        kept.append(pair.Index)
matches = candidates.loc[kept].sort_values('wapha_id').drop(columns='score').round(3)
matches['decision'] = 'same'

matches['why'] = 'close by'

# WAPHA holds some sites twice, because the portal and a register both list them. The second copy is a repeat too
left = candidates[~candidates['wapha_id'].isin(used_wapha)].sort_values('score').drop_duplicates('wapha_id')
left = left.drop(columns='score').round(3)
left['decision'] = np.where(left['distance_km'] <= 0.1, 'same', 'possible')
left['why'] = 'second copy'

# Some points have a missing or extra minus sign. Flip the signs and look again
mirrored = []
rest = wapha[~wapha['id'].isin(candidates['wapha_id'])]
tree = cKDTree(known_xyz)
for lat_sign, lon_sign in [(1, -1), (-1, 1), (-1, -1)]:
    km, j = tree.query(to_xyz(rest['latitude'] * lat_sign, rest['longitude'] * lon_sign))
    for i in np.where(km <= 1)[0]:
        other = known.iloc[j[i]]
        same_name = overlap(words(rest['name'].iloc[i]), words(other['name'])) >= 0.5
        if km[i] > 0.01 and not same_name:
            continue                                       # a coincidence
        mirrored.append([rest['id'].iloc[i], other['site_id'], rest['name'].iloc[i], other['name'], km[i],
                         overlap(words(rest['name'].iloc[i]), words(other['name'])), 'same', 'wrong sign on coordinates'])
mirrored = pd.DataFrame(mirrored, columns=list(left.columns)).drop_duplicates('wapha_id').round(3)

result = pd.concat([matches, left, mirrored]).sort_values('wapha_id').reset_index(drop=True)
assert result['wapha_id'].is_unique
result.to_csv('data/wapha_matches.csv', index=False)
print(pd.crosstab(result['why'], result['decision']))
print(result['decision'].value_counts().to_dict(), 'of', len(wapha), 'WAPHA sites')
