import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import numpy as np
import make_graph as mg

happiness_score = []

# 2026 update: absolute path after moving Excel files into data/.
df = pd.read_excel(r'C:\Users\13012\PycharmProjects\BillboardHot100\data\full_billboard_info.xlsx')

# Current equation used to determine happiness of music (not set in stone)
df['Mode_Num'] = df['Mode'].map({'Minor': 0, 'Major': 1})
df['Lyric Score'] = (df['Positive'] - df['Negative'] + 1)/2
#df['Happiness'] = (0.60 * df['Valence']) + (0.25 * df['Mode_Num']) + (0.10 * df['Energy']) + (0.05 * df['Danceability'])

columns_normalize = ['Valence', 'Lyric Score']
scaler = MinMaxScaler()
rows_to_normalize = df['Lyrics'] == 1

# Check if there are any rows to normalize
if rows_to_normalize.any():
    # Apply normalization only to selected rows
    df.loc[rows_to_normalize, columns_normalize] = scaler.fit_transform(df.loc[rows_to_normalize, columns_normalize])
else:
    print("No rows to normalize.")

df['Happiness'] = np.where(df['Lyrics'] == 1,
                           (0.4 * df['Lyric Score']) + (0.6 * df['Valence']),
                           df['Valence'])

df['First Artist'] = df['Spotify Artists'].str.split(',').str[0]

# Get average happiness score of each year and print to console
average_valence = df.groupby('Year')['Valence'].mean()
average_lyric_score = df.dropna(subset=['Lyric Score']).groupby('Year')['Lyric Score'].mean()
average_happiness = df.groupby('Year')['Happiness'].mean()
average_artist_happiness = df.groupby('First Artist')['Happiness'].mean()
years = average_happiness.index
scores = average_happiness.values
valence_scores = average_valence.values
lyric_scores = average_lyric_score.values
artist_scores = average_artist_happiness.values
for year, avg_happiness in average_happiness.items():
    print(f"Year {year}: Average Percentage = {avg_happiness}")

# 2026 update: use pandas index helpers so this works with the current pandas Series behavior.
max_artist = average_artist_happiness.idxmax()
print(f"Highest Happiness: {max_artist} - Average Percentage = {average_artist_happiness[max_artist]}")

# Find and print the artist with the lowest happiness score
min_artist = average_artist_happiness.idxmin()
print(f"Lowest Happiness: {min_artist} - Average Percentage = {average_artist_happiness[min_artist]}")

max_happiness = df.loc[df['Happiness'].idxmax()]
#print(max_happiness)

min_happiness = df.loc[df['Happiness'].idxmin()]
#print(min_happiness)

mg.main_graph(years, scores)
