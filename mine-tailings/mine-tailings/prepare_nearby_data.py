"""Makes data/settlements_near_shortlist.csv from GeoNames (needs: pip install geonamescache).

You only need to run this to rebuild the file. The notebook reads the saved CSV.
The protected area counts were collected by hand-run queries to the UNEP-WCMC map
service (WDPCA polygons, October 2026 version, 10 km around each dam) on 29 December 2026.
"""
import json
import os

import geonamescache
import numpy as np
import pandas as pd

RADIUS_KM = 20

dams = pd.read_excel('data/franks_2021_data_s1.xlsx')
rating = dams['hazard_categorization'].astype(str).str.strip().str.lower()
concern = dams['history_stability_concerns'].astype(str).str.strip().str.lower()
dams = dams[(dams['classification_system_code1'] == 'CDA') & rating.isin(['very high', 'extreme']) & (concern == 'yes')].copy()
dams.loc[dams['GRID_number'] == 2041, 'longitude'] *= -1      # Perkoa: missing minus sign

path = os.path.join(os.path.dirname(geonamescache.__file__), 'data', 'cities500.json')
places = json.load(open(path, encoding='utf-8'))
places = pd.DataFrame(places if isinstance(places, list) else places.values())
places['population'] = pd.to_numeric(places['population'], errors='coerce').replace(0, np.nan)


def distance_km(lat1, lon1, lat2, lon2):
    """Great-circle (haversine) distance."""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


nearby = []
for dam in dams.itertuples():
    distance = distance_km(dam.latitude, dam.longitude, places['latitude'].astype(float), places['longitude'].astype(float))
    close = places.assign(GRID_number=int(dam.GRID_number), distance_km=distance.round(2))[distance <= RADIUS_KM]
    nearby.append(close)

result = pd.concat(nearby).rename(columns={'name': 'settlement', 'countrycode': 'country_code'})
result['population'] = result['population'].astype('Int64')
result = result[['GRID_number', 'settlement', 'country_code', 'latitude', 'longitude', 'population', 'distance_km']]
result.sort_values(['GRID_number', 'distance_km']).to_csv('data/settlements_near_shortlist.csv', index=False)
print(len(dams), 'dams,', len(result), 'nearby settlements')
