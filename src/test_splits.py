import unidecode as u

"""
- Test class used to figure out how to best split names for searching in Spotify API
"""

song_info = []

artists = "Macklemore & Ryan Lèwis, Macklemore, The Ryan Lewis, Hollis, ScHoolboy Q, T.I."
song = "Whitè’ Walls’ (no walls)(with Jay-Z) (feat. ScHoolboy Q, Hollis, & T.I.) - Remix"


artist_search = artists.replace("’", "'")
artist_search = artist_search.split(", ")
artist_search = [item for sublist in [s.split(" ") for s in artist_search] for item in sublist]
artist_search = [item for sublist in [s.split(".") for s in artist_search] for item in sublist]
artist_search = [item.strip() for item in artist_search if item.lower() not in ['and', '&', 'the']]
artist_search = list(filter(None, artist_search))
artist_search = [u.unidecode(artist) for artist in artist_search]
print(artist_search)


if "(feat." in song:
    index_start = song.find("(feat.")
    start_song = song[:index_start]
    temp_song = song[index_start:]
    index_end = temp_song.find(")")
    song = song[:index_start] + temp_song[index_end+1:]
if "(with " in song:
    index_start = song.find("(with ")
    start_song = song[:index_start]
    temp_song = song[index_start:]
    index_end = temp_song.find(")")
    song = song[:index_start] + temp_song[index_end + 1:]

track_split = song.split(" ")
compare_track = [item for sublist in [s.split("-") for s in track_split] for item in sublist]
compare_track = [item for sublist in [s.split("(") for s in compare_track] for item in sublist]
compare_track = [item for sublist in [s.split(")") for s in compare_track] for item in sublist]
compare_track = [item for sublist in [s.split(")") for s in compare_track] for item in sublist]
compare_track = [item.strip() for item in compare_track if item.strip() not in ['and', '&']]
compare_track = [u.unidecode(track) for track in compare_track]
compare_track = list(filter(None, compare_track))


print(compare_track)
