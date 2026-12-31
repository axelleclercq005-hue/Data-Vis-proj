"""Finds dams that appear both in the company disclosures (Franks) and in a government register.

Run this only to rebuild data/matched_pairs.csv. data_sources.ipynb reads the saved file.

Each possible pair within 15 km gets a score from four clues: name, mine name, distance and size.
A dam numbered 2 can't match a dam numbered 3, and each dam is used once.
Claude (AI) then read every suggested pair. Its changes are listed below and marked "by eye" in the output.
"""
import difflib
import re
import unicodedata

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

# Same dam, but the names or positions were too different for the rules
SAME_BY_HAND = {
    'Brazil': [1690, 1449, 66, 514, 882, 650, 1691, 509, 511, 512, 513, 1536, 1658],
    'Chile': [702, 969, 1683],
    'USA': [275, 242, 202, 190, 1429, 1693, 1694, 1019, 1531, 185, 2155, 2151, 2154, 1646],
    'Western Australia': [1058, 1063, 1064, 1072, 1090, 1786, 1787, 1919, 1925, 1926, 1994, 1995, 1996, 2045, 2046,
                          2047, 2048, 347, 349, 397, 429, 479, 493, 494, 583, 789, 790, 985, 1631],
    'Ontario': [2119, 218, 595, 729],
}
# The rules said yes, but the evidence is weak, so these are only "possible"
DOUBTFUL_BY_HAND = {'Brazil': [1172, 1173], 'Chile': [], 'USA': [1020, 282, 372, 365, 1818, 1424]}

# Missed by the rules, and found by listing every unmatched pair within 150 metres
FOUND_LATER = {
    'Brazil': {1241: '8578', 1242: '8579'},
    'Chile': {1446: '0240-3N', 1447: '0241-3N', 1448: '0237-3N'},
    'Western Australia': {455: 'S0017011', 1061: 'S0020247'},
}

COMMON = set('de da do das dos the no n of barragem barragens dique tranque relaves relave deposito tailings '
             'tailing dam tsf facility storage impoundment pond mine mina mining and e el la los las y embalse '
             'complex area number tmf unit operation operations planta'.split())
ROMAN = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5'}


def words(text):
    """Useful words in a name: no accents, no common words, Roman numerals as digits."""
    text = '' if pd.isna(text) else str(text)
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode().lower()
    text = re.sub(r'([a-z])(\d)', r'\1 \2', text)
    found = re.sub('[^a-z0-9]+', ' ', text).split()
    return {ROMAN.get(w, w.lstrip('0') or '0') for w in found if w not in COMMON}


def overlap(a, b):
    return len(a & b) / min(len(a), len(b)) if a and b else 0


def ratio(a, b):
    return min(a, b) / max(a, b) if a > 0 and b > 0 else np.nan


def distance_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(a))


def main():
    franks = pd.read_excel('data/franks_2021_data_s1.xlsx')
    franks['GRID_number'] = franks['GRID_number'].map('{:g}'.format)      # a few IDs are decimals, such as 53.5
    franks['volume'] = pd.to_numeric(franks['current_tailings_storage'], errors='coerce')
    franks['country'] = franks['country'].str.strip()
    franks = franks.dropna(subset=['latitude'])

    registers = {'Brazil': pd.read_csv('data/sources/brazil_sigbm_2026-12-29.csv', dtype={'id': str}),
                 'Chile': pd.read_csv('data/sources/chile_sernageomin_2026.csv'),
                 'USA': pd.read_csv('data/sources/usa_nid_2026-12-29.csv')}
    registers['USA']['height_m'] = registers['USA']['height_ft'] * 0.3048
    western_australia = pd.read_csv('data/sources/western_australia_minedex_2026-12-29.csv')
    registers['Western Australia'] = western_australia.rename(columns={'project': 'mine'})
    ontario = pd.read_csv('data/sources/ontario_amis_2026-12-29.csv', dtype={'id': str})
    ontario['name'] = ontario['mine']                       # Ontario names the mine, not each tailings area
    registers['Ontario'] = ontario.drop(columns='height_m')  # its heights are mostly 0, so not a useful clue
    COUNTRY = {'Western Australia': 'Australia', 'Ontario': 'Canada'}

    results = []
    for country, register in registers.items():
        register = register.dropna(subset=['latitude'])
        pairs = []
        for site in franks[franks['country'] == COUNTRY.get(country, country)].itertuples():
            km = distance_km(site.latitude, site.longitude, register['latitude'], register['longitude'])
            for other in register[km < 15].itertuples():
                a, b = words(site.tsf), words(other.name)
                a_all, b_all = a | words(site.mine), b | words(getattr(other, 'mine', getattr(other, 'other_names', '')))
                numbers_a = {w for w in a if re.fullmatch(r'\d+[a-z]?', w)}
                numbers_b = {w for w in b if re.fullmatch(r'\d+[a-z]?', w)}
                if numbers_a and numbers_b and not numbers_a & numbers_b:
                    continue
                spelling = difflib.SequenceMatcher(None, ' '.join(sorted(a)), ' '.join(sorted(b))).ratio()
                height = ratio(site.current_maximum_height, getattr(other, 'height_m', np.nan))
                volume = ratio(site.volume, getattr(other, 'stored_m3', np.nan))
                pairs.append([site.GRID_number, site.tsf, site.mine, other.id, other.name, km[other.Index],
                              overlap(a, b), overlap(a_all, b_all), spelling, height, volume])
        pairs = pd.DataFrame(pairs, columns=['franks_id', 'franks_name', 'franks_mine', 'register_id', 'register_name',
                                             'distance_km', 'name', 'name_or_mine', 'spelling', 'height', 'volume'])
        size = pairs[['height', 'volume']].max(axis=1)
        pairs['score'] = (0.4 * pairs[['name', 'spelling']].mean(axis=1) + 0.15 * pairs['name_or_mine']
                          + 0.3 * np.exp(-pairs['distance_km']) + 0.15 * size.fillna(0.4))
        grid = pairs.pivot_table(index='franks_id', columns='register_id', values='score', aggfunc='max').fillna(0)
        rows, cols = linear_sum_assignment(-grid.to_numpy())          # best overall set of one-to-one pairs
        chosen = pd.DataFrame({'franks_id': grid.index[rows], 'register_id': grid.columns[cols]})
        pairs = chosen.merge(pairs, on=['franks_id', 'register_id'])

        size = pairs[['height', 'volume']].max(axis=1)
        same = ((pairs['name'] == 1) & (pairs['distance_km'] <= 3)) | (
            (pairs['distance_km'] <= 0.3) & ((pairs['name'] >= 0.5) | (size >= 0.8)))
        possible = (pairs['distance_km'] <= 1.5) & ((pairs['name_or_mine'] > 0) | (size >= 0.6))
        pairs['decision'] = np.select([same, possible], ['same', 'possible'], 'no')
        pairs['decided_by'] = 'rule'
        for ids, decision in [(SAME_BY_HAND.get(country, []), 'same'), (DOUBTFUL_BY_HAND.get(country, []), 'possible')]:
            picked = pairs['franks_id'].isin([str(i) for i in ids])
            assert picked.sum() == len(ids), (country, decision)
            pairs.loc[picked, ['decision', 'decided_by']] = [decision, 'by eye']
        for franks_id, register_id in FOUND_LATER.get(country, {}).items():
            site = franks[franks['GRID_number'] == str(franks_id)].iloc[0]
            other = register[register['id'] == register_id].iloc[0]
            pairs = pairs[pairs['franks_id'] != str(franks_id)]
            pairs = pd.concat([pairs, pd.DataFrame([{
                'franks_id': str(franks_id), 'franks_name': site['tsf'], 'franks_mine': site['mine'],
                'register_id': register_id, 'register_name': other['name'], 'decision': 'same', 'decided_by': 'by eye',
                'distance_km': distance_km(site['latitude'], site['longitude'], other['latitude'], other['longitude'])}])])
        pairs.insert(0, 'register', country)
        results.append(pairs[pairs['decision'] != 'no'])

    results = pd.concat(results).round(2).sort_values(['register', 'decision', 'franks_id'], ascending=[True, False, True]).reset_index(drop=True)
    same_rows = results[results['decision'] == 'same']
    assert same_rows['register_id'].is_unique and results['franks_id'].is_unique
    results.to_csv('data/matched_pairs.csv', index=False)
    print(pd.crosstab(results['register'], results['decision']))
    print(pd.crosstab(results['decision'], results['decided_by']))


if __name__ == '__main__':
    main()
