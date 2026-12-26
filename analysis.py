import sqlite3
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

df = pd.read_csv('taxis.csv', parse_dates=['pickup', 'dropoff'])
raw = len(df)
# Cleaning
df = df.drop_duplicates()
df['payment'] = df['payment'].fillna('unknown')
df = df.dropna(subset=['pickup_borough', 'dropoff_borough'])
df = df[(df.distance > 0) & (df.fare > 0)]
# Features
df['hour'] = df.pickup.dt.hour
df['day'] = df.pickup.dt.day_name()
df['minutes'] = (df.dropoff - df.pickup).dt.total_seconds() / 60
df['fare_per_mile'] = df.fare / df.distance
print(f'Rows: {raw} raw, {len(df)} clean')
print(f'Distance-fare correlation: {np.corrcoef(df.distance, df.fare)[0,1]:.2f}')

con = sqlite3.connect(':memory:')
df.to_sql('trips', con, index=False)
queries = {
 'By_Borough': 'SELECT pickup_borough, COUNT(*) trips, ROUND(SUM(total),2) revenue, ROUND(AVG(fare),2) avg_fare FROM trips GROUP BY 1 ORDER BY revenue DESC',
 'By_Hour': 'SELECT hour, COUNT(*) trips, ROUND(SUM(total),2) revenue FROM trips GROUP BY 1 ORDER BY 1',
 'By_Payment': 'SELECT payment, COUNT(*) trips, ROUND(AVG(tip),2) avg_recorded_tip FROM trips GROUP BY 1',
}
with pd.ExcelWriter('report.xlsx') as xl:
    for name, q in queries.items():
        out = pd.read_sql(q, con)
        out.to_excel(xl, sheet_name=name, index=False)
        print('\n' + name + '\n' + out.to_string(index=False))
        plt.figure(figsize=(8, 4))
        plt.bar(out.iloc[:, 0].astype(str), out['trips'])
        plt.title('Trips ' + name.replace('_', ' ').lower()); plt.ylabel('Trips')
        plt.tight_layout(); plt.savefig(name.lower() + '.png'); plt.close()
