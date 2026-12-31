"""Joins the WISE failure list with WAPHA's failure points. Makes data/failures_combined.csv.

WISE has dates and descriptions, but half its entries have no location.
WAPHA has a location for every entry, but no dates.
The links below were made by reading both lists. WISE's own location is always kept where it has one.
"""
import pandas as pd

# WISE entry: WAPHA entry for the same event or place
LINKS = {
    'W015': 242, 'W019': 242, 'W036': 242, 'W042': 242, 'W056': 242, 'W062': 242, 'W064': 242,   # Hpakant area, Myanmar
    'W037': 164, 'W055': 235, 'W057': 194, 'W080': 232, 'W083': 240, 'W087': 220, 'W088': 236, 'W091': 227, 'W095': 249,
    'W096': 231, 'W098': 140, 'W099': 63, 'W100': 148, 'W101': 222, 'W107': 238, 'W116': 191, 'W119': 234, 'W126': 1,
    'W127': 216, 'W128': 144, 'W129': 152, 'W131': 150, 'W133': 212, 'W135': 234, 'W137': 149, 'W140': 184, 'W141': 246,
    'W144': 132, 'W149': 230, 'W151': 148, 'W152': 113, 'W154': 11, 'W155': 233, 'W156': 237, 'W157': 178, 'W158': 30,
    'W159': 23, 'W160': 101, 'W161': 204, 'W162': 121, 'W163': 172, 'W165': 60, 'W168': 250, 'W169': 228, 'W170': 211,
    'W171': 185, 'W172': 115, 'W174': 82, 'W176': 123, 'W178': 88, 'W181': 116, 'W185': 179, 'W188': 96, 'W189': 180,
    'W190': 223, 'W192': 103, 'W197': 171, 'W199': 181, 'W200': 19, 'W201': 27, 'W202': 37, 'W203': 36, 'W204': 25,
    'W205': 24, 'W208': 239}
WRONG_PLACE = {96: 'WAPHA plots this Canadian site in Nevada, so its position is not used',
               191: 'WAPHA plots this Florida site in Spain, so its position is not used',
               211: 'WAPHA plots this New Mexico site in Australia, so its position is not used'}

wise = pd.read_csv('data/sources/failures_wise_2026-12-23.csv')
wapha = pd.read_csv('data/sources/wapha_failures_2023.csv').set_index('id')
wise['notes'] = wise.pop('problem').fillna('')
wise['location_from'] = wise['latitude'].notna().map({True: 'WISE', False: ''})
wrong = wise['notes'].str.startswith('Coordinates')
wise.loc[wrong, ['latitude', 'longitude', 'location_from']] = [float('nan'), float('nan'), '']

for failure_id, wapha_id in LINKS.items():
    row = wise['failure_id'] == failure_id
    assert row.sum() == 1 and wise.loc[row, 'latitude'].isna().all(), failure_id
    if wapha_id in WRONG_PLACE:
        wise.loc[row, 'notes'] = WRONG_PLACE[wapha_id]
        continue
    wise.loc[row, ['latitude', 'longitude']] = wapha.loc[wapha_id, ['latitude', 'longitude']].to_numpy()
    wise.loc[row, 'location_from'] = 'WAPHA (approximate)'

wise = wise.rename(columns={'country_today': 'country'})
wise.loc[wise['latitude'].isna() & (wise['notes'] == ''), 'notes'] = 'No location in either list'
wise.to_csv('data/failures_combined.csv', index=False)
print(wise['location_from'].replace('', 'none').value_counts().to_dict())
