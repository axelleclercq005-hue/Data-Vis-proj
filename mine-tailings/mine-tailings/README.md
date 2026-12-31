# What we don't know about mine tailings

Individual data visualisation coursework, Goldsmiths, University of London.

It asks where disclosed mine tailings are, what is missing for inactive and closed sites, and which dams could do the most harm if they failed.

## Run it

Needs Python 3.11 or newer.

```
pip install -r requirements.txt
jupyter notebook mine_tailings.ipynb
```

Then choose **Run > Run All Cells**. It works offline, and saves the charts to `figures/`.

## Files

| File | What it is |
|---|---|
| `data_sources.ipynb` | Combines the sources, removes duplicates and critically analyses each one |
| `mine_tailings.ipynb` | The analysis and charts |
| `figures/` | The 16 charts, as images |
| `CODE_GUIDE.md` | Explains the chart code in plain words |
| `data/franks_2021_data_s1.xlsx` | Global Tailings Portal, open release: 1,743 sites, unchanged apart from the file name |
| `data/combined_sites.csv` | 14,209 sites from seven sources, with a notes column |
| `data/matched_pairs.csv` | Dams found in two sources, with the evidence |
| `data/source_reliability.csv` | Reliability rating for each source |
| `data/wapha_matches.csv` | WAPHA sites that repeat other sources |
| `data/failures_combined.csv` | Past failures, with locations from WISE and WAPHA |
| `data/failures_near_sites.csv` | Past failures within 5 km of a known site |
| `data/sources/` | The register files, failure list, and totals by country for the live portal and ICMM |
| `match_sites.py`, `match_wapha.py`, `combine_failures.py` | Rebuild the matched files (optional) |
| `data/settlements_near_shortlist.csv` | Settlements within 20 km of the 29 shortlisted dams |
| `data/protected_areas_near_shortlist.csv` | Number of protected areas within 10 km of each dam |
| `data/world_110m.geojson` | Country outlines |
| `prepare_nearby_data.py` | Rebuilds the settlements file (optional) |

## Data credits

- **Franks et al. (2021)**, *Scientific Reports* 11, 5353, Data S1. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). https://doi.org/10.1038/s41598-021-84897-0
- **GeoNames**, through geonamescache 3.0.2. CC BY 4.0. Filtered to places near the shortlisted dams. https://www.geonames.org
- **UNEP-WCMC and IUCN (2026)**, Protected Planet: WDPCA, October 2026 version, accessed December 2026. Only counts are included, because the database can't be redistributed. Get the data from https://www.protectedplanet.net
- **Natural Earth**, 1:110m countries. Public domain. Attributes other than country name removed.
- **Global Tailings Portal**, GRID-Arendal. Totals by country only. Permission is needed to download its dataset. https://tailing.grida.no
- **SERNAGEOMIN (2026)**, Catastro de Depósitos de Relaves 2026. Its terms allow academic use with credit. Changed: column names translated, owner names and tax numbers removed. https://www.sernageomin.cl/catastro-relaves.html
- **Agência Nacional de Mineração (2026)**, SIGBM open data, 29 December 2026. Changed: selected columns, names translated, owner and engineer details removed. https://dadosabertos.anm.gov.br/SIGBM/
- **US Army Corps of Engineers (2026)**, National Inventory of Dams. Public domain. Changed: only dams with tailings as a purpose or in the name. https://nid.sec.usace.army.mil
- **WISE Uranium Project (2026)**, Chronology of major tailings dam failures, updated 23 December 2026. Free for non-commercial use with credit. Only basic facts are included, not the full descriptions. https://www.wise-uranium.org/mdaf.html
- **Western Australia (2026)**, Minedex (DMIRS-001). CC BY-NC 4.0. Changed: only tailings storage facilities, selected columns. https://catalogue.data.wa.gov.au/dataset/minedex-dmirs-001
- **Ontario Ministry of Energy and Mines (2026)**, Abandoned Mines Information System. © King's Printer for Ontario. Changed: only tailings features, joined to mine status, selected columns. https://data.ontario.ca/dataset/abandoned-mines-information
- **ICMM Global Mining Dataset Version 2 (November 2026)**, © ICMM 2026, licensed under CC BY 4.0. Only totals by country are included.
- **WAPHA, Hudson-Edwards et al. (2023)**, global metal mines database, doi:10.5061/dryad.j3tx95xmg. Public domain (CC0). Changed: saved as CSV, broken accents repaired, country added from position. https://zenodo.org/records/8324697

Some of these sources allow non-commercial use only.
