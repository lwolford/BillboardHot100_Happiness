import csv
import pandas as pd
import wikipedia
import unidecode as u

"""
- There was a very strange quirk I found when webscraping, where the order on the fan site was sometimes inaccurate, but
- the names on wikipedia were sometimes inaccurate. Both were wrong, so I checked the order on Wikipedia, and fixed the
- names from wikipedia based on the names on the Billboard fan site
"""

csv_data = []
row_limit = 6889

# Specials: 1976 Rank 89, 1980 Rank 2, 2008 Rank 50, 2010 Rank 26, 2015 Rank 61

# Information regarding year and numbering convention on Wikipedia, along with personal notes of which years used which
# Numbering scheme
wikipedia_array = []
# No. (Rank): 1946-1948
# No.: 1949-1958, 1960-1961, 1965-1985, 1987-1991, 2000-2006, 2010-2022
# №: 1959, 1962-1964, 1986, 1992-1999, 2007-2009
year = 1946
number_variable = "No."
#number_variable = "№"
year_limit = 2022

test_array = []


# Open CSV
with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\songs_with_attributes.csv', 'r') as file:
    csv_reader = csv.reader(file)
    for idx, row in enumerate(csv_reader):
        csv_data.append(row)
        if idx + 1 == row_limit:
            break


# Compare using an array of strings, and seeing if all elements of the array in the compared string
def list_compare(original, searched):
    original_track = original.replace("’", "'")
    original_track = u.unidecode(original_track)

    track_split = searched.split(" ")
    compare_track = [item for sublist in [s.split("-") for s in track_split] for item in sublist]
    compare_track = [item for sublist in [s.split("(") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split(")") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split(",") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split("\"") for s in compare_track] for item in sublist]
    compare_track = [item.strip() for item in compare_track if item.lower() not in ['and', '&']]
    compare_track = [u.unidecode(track) for track in compare_track]
    compare_track = list(filter(None, compare_track))

    for track_item in compare_track:
        if track_item.lower() not in original_track.lower():
            return False


# Used to manually check specific years if they were causing problems
"""
for idx, element in enumerate(csv_data):
    element_track = element[3]
    # dfs[1] for 2012-2013
    table_track = dfs[0]["Title"][idx]

    if list_compare(element_track, table_track) is False:
        # № No.
        print(str(dfs[0][number_variable][idx]) + " " + element_track + " " + table_track)
"""


# Url changed depending on number of year end songs, so this is just logic for that
def update_url(current_year):
    if current_year <= 1948:
        return pd.read_html("https://en.wikipedia.org/wiki/Billboard_year-end_top_singles_of_" + str(year))  # 1946 - 1948
    elif 1949 <= current_year <= 1955:
        return pd.read_html("https://en.wikipedia.org/wiki/Billboard_year-end_top_30_singles_of_" + str(year))  # 1949-1955
    elif 1956 <= current_year <= 1958:
        return pd.read_html("https://en.wikipedia.org/wiki/Billboard_year-end_top_50_singles_of_" + str(year))  # 1956-1958
    else:
        return pd.read_html("https://en.wikipedia.org/wiki/Billboard_Year-End_Hot_100_singles_of_" + str(year))  # 1959-2022


table = []
current_rank = 0


# Compare order to see if order is accurate bed on what is inside
# 2012 and 2013 had a different format than all other years, so need to account for that
# After comparison and name correction, write to array for final excel file
while year < 2023:
    print(csv_data[current_rank])
    if year == 2012 or year == 2013:
        table = update_url(year)
        wikipedia_tracks = table[1]["Title"]
        wikipedia_artists = table[1]["Artist(s)"]
        for idx, track in enumerate(wikipedia_tracks):
            element = csv_data[current_rank]
            updated_names = [element[0], element[1], track.replace("\"", ""),
                             wikipedia_artists[idx], element[4], element[5], element[6], element[7], element[8],
                             element[9], element[10], element[11], element[12], element[13], element[14], element[15],
                             element[16], element[17], element[18], element[19]]
            wikipedia_array.append(updated_names)
            current_rank = current_rank + 1
    else:
        table = update_url(year)
        wikipedia_tracks = table[0]["Title"]
        wikipedia_artists = table[0]["Artist(s)"]
        for idx, track in enumerate(wikipedia_tracks):
            element = csv_data[current_rank]
            updated_names = [element[0], element[1], track.replace("\"", ""),
                             wikipedia_artists[idx], element[4], element[5], element[6], element[7], element[8],
                             element[9], element[10], element[11], element[12], element[13], element[14], element[15],
                             element[16], element[17], element[18], element[19]]
            wikipedia_array.append(updated_names)
            current_rank = current_rank + 1
    year = year + 1


# Write to CSV
for element in wikipedia_array:
    with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\billboard_info.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        for row in wikipedia_array:
            try:
                writer.writerow(row)
            except UnicodeEncodeError as e:
                writer.writerow(["ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "FALSE"])

"""  
while year < 1956:
    print("Filler")

while year < 1959:
    print("Filler")

while year < 2023:
    print()
"""
