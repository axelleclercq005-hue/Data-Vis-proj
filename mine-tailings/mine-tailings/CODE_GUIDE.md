# How the charts work

A short guide for explaining the code in `mine_tailings.ipynb`.

## Every chart follows the same four steps

1. **Pick the rows.** For example, only sites that report a volume.
2. **Summarise them**, usually with `groupby` or `crosstab`.
3. **Draw** with one matplotlib command, such as `barh`, `scatter` or `hist`.
4. **Finish** with a title and labels, then call `save()`.

`save()` is the only shared function for charts. It writes the source under the chart, saves a PNG in `figures/` and shows it.

The setup cell sets the text size and colours once, so all charts match.

## The table names

| Name | What it is |
|---|---|
| `raw` | The portal's open release, untouched |
| `df` | The same sites after cleaning |
| `three` | Only active, inactive and closed sites |
| `sites` | The combined table from `data_sources.ipynb`, without Germany |
| `cda` | Sites rated with the Canadian scheme |
| `shortlist` | The 29 dams with a top rating and a past concern |

## Chart by chart

| Figure | The line that matters | In plain words |
|---|---|---|
| 1 Histogram | `np.logspace(2, 9.5, 31)` | Makes bars that each cover the same *multiple*, because volumes run from hundreds to billions |
| 2 World map | `s=portal['stored_m3'] / bubble` | `s` is the area of each circle, so area shows volume |
| 3 Close-ups | `draw_map(ax, ...)` in a loop | Draws the same map three times, zoomed in differently |
| 4 Bars | `groupby(column)['volume'].sum()` | Adds up volume for each country, then each commodity |
| 5 Dumbbell | `ax.hlines(...)` then two `scatter` calls | A line joins now and planned, and a dot marks each end |
| 6 Pies | `summary.loc[..., column]` | Uses shares worked out in the table above |
| 7 Ridgeline | `gaussian_kde(...)` | Turns the sites into a smooth curve. Each status sits on its own row |
| 8 Box plot | `ax.boxplot(heights)` | Box is the middle half of sites, line is the median, dots are unusually tall dams |
| 9 Out of use | `(known['status'] != 'Active').groupby(...).mean()` | The average of true and false values is the share that are true |
| 10 Stacked bars | `normalize='index'` | Turns counts into percentages, so groups of different sizes can be compared |
| 11 Safety gaps | `for row, gap in enumerate(...)` | One row per gap, one marker per status |
| 12 Brazil check | `~register['id'].isin(already_in_portal)` | `~` means "not". It leaves out dams already counted in the portal |
| 13 Ratings and scatter | `value_counts()[RATINGS]`, then `xscale='log', yscale='log'` | Puts the ratings in their real order, not biggest first. The log scales spread out the crowded small dams |
| 14 Shortlist | `sharey=True` | Both panels use the same list of mines |
| 15 Failures | `.dropna(subset=['latitude'])` | Only failures with a known position can go on a map |
| 16 Documentation | `sites['source'].map({...}).fillna('Government register')` | Groups the seven sources into three levels of detail. `left += share[kind]` starts each bar piece where the last one ended |

## Questions you may be asked

**Why log scales?** The largest site is hundreds of times bigger than the typical one. On a normal scale, nearly every site would be squashed into one corner.

**Why the median and not the mean?** A few giant sites pull the mean up to 26 million m³. The median, 3.9 million, describes a typical site better.

**Why keep missing answers?** Missing information is what question 2 is about. Deleting those rows would hide the answer.

**Why is Germany missing from the map?** Its 1,766 entries are only codes, and couldn't be confirmed as tailings sites.

**Why these colours?** Active, inactive and closed keep the same colours in every chart, and nothing relies on colour alone. Grey is for context.
