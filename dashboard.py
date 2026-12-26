import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv('taxis.csv', parse_dates=['pickup'])
df = df.drop_duplicates().dropna(subset=['pickup_borough', 'dropoff_borough'])
df = df[(df.distance > 0) & (df.fare > 0)]

fig, ax = plt.subplots(2, 2, figsize=(12, 8))

df.groupby('pickup_borough')['total'].sum().plot.bar(ax=ax[0, 0], title='Revenue by borough', rot=0)
df.groupby(df.pickup.dt.hour).size().plot(ax=ax[0, 1], title='Trips by hour', marker='o')
df['payment'].fillna('unknown').value_counts().plot.pie(ax=ax[1, 0], title='Payment type', autopct='%1.0f%%', ylabel='')
ax[1, 1].scatter(df.distance, df.fare, s=5)
ax[1, 1].set(title='Distance vs fare', xlabel='Distance (miles)', ylabel='Fare ($)')

plt.tight_layout()
plt.savefig('dashboard.png', dpi=150)
plt.show()
