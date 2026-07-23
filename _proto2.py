import numpy as np
import pandas as pd

P = 'data/processed/ethiopia_fi_enriched.xlsx'
main = pd.read_excel(P, sheet_name='ethiopia_fi_unified_data')
impact = pd.read_excel(P, sheet_name='Impact_sheet')
ev = main[main.record_type == 'event'][['record_id', 'indicator', 'observation_date']].rename(
    columns={'record_id': 'parent_id', 'indicator': 'event_name', 'observation_date': 'event_date'})
links = impact.merge(ev, on='parent_id', how='left')
TARGETS = ['ACC_OWNERSHIP', 'ACC_MM_ACCOUNT']
te = links[links.related_indicator.isin(TARGETS)].copy()
te['event_date'] = pd.to_datetime(te['event_date'])
te['onset'] = te.apply(lambda r: r['event_date'] + pd.DateOffset(months=int(r['lag_months'])), axis=1)
te['onset_year'] = te['onset'].dt.year
te['signed'] = te['impact_estimate'] * te['impact_direction'].map({'increase': 1, 'decrease': -1})
HIST_END = 2024
te['status'] = np.where(te['onset_year'] <= HIST_END, 'realized', 'pipeline')
print(te[['event_name', 'related_indicator', 'event_date', 'lag_months', 'onset_year',
          'impact_magnitude', 'signed', 'status']].sort_values(['related_indicator', 'onset_year']).to_string(index=False))
