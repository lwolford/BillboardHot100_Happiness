from dotenv import load_dotenv
from requests import post, get
import urllib.parse
import csv
import os

"""
- Functions for using the MusixMatch API
- Used to gain song link, song id, song genre, and see if the song has lyrics, and see if the song is explicit
"""

# Load API Keys and set strings for easy API use
load_dotenv()
url = "https://api.musixmatch.com/ws/1.1/"
search_format = "format=json&callback=callback&"
space_fill = "%20"

# Open CSV file and enter into array
# Should update this now that I know how to use Pandas
csv_data = []
print_info = []
row_limit = 8000
year = 2014
rank = 27

with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\billboard_info.csv', 'r') as file:
    csv_reader = csv.reader(file)
    for idx, row in enumerate(csv_reader):
        csv_data.append(row)
        if idx + 1 == row_limit:
            break


# Make the song names from my excel sheet searchable within the api by removing necessary characters
# Checks to see if the slot in the excel table takes up multiple songs, and if it does everything after the slash is
# removed, and the other songs at that slot will be caught later
def make_searchable(song_information):
    track = song_information[2]
    artist = song_information[3]
    song_type = song_information[7]

    track_name = ""
    if song_type == "MULTI":
        slash_space_index = track.find(" / ")
        slash_index = track.find("/")

        if slash_space_index >= 0 and slash_index >= 0:
            track_name = track[:slash_space_index]
        elif slash_space_index == -1 and slash_index >= 0:
            track_name = track[:slash_index]
        else:
            track_name = track
    else:
        slash_space_index = track.find(" / ")
        slash_index = track.find("/")

        if slash_space_index >= 0 and slash_index >= 0:
            track_name = track.replace(" / ", " ")
        elif slash_space_index == -1 and slash_index >= 0:
            track_name = track.replace("/", " ")
        else:
            track_name = track

    track_name = urllib.parse.quote(track, safe='')
    artists = urllib.parse.quote(artist, safe='')

    return [track_name, artists]


# Use multiple free API keys to get more API calls in a day
current_index = 0
def get_apikey():
    global current_index
    if current_index % 4 == 0:
        return os.getenv("MUSIX_ID")
    elif current_index % 4 == 1:
        return os.getenv("MUSIX_ID_2")
    elif current_index % 4 == 2:
        return os.getenv("MUSIX_ID_3")
    elif current_index % 4 == 3:
        return os.getenv("MUSIX_ID_4")
    current_index = current_index + 1


# Uses the API to search for the track in MusixMatch's database
# If found, return needed info. If not fill, fill in with NONE to fix manually later
def search_track(song_information):
    searchable_info = make_searchable(song_information)
    track = searchable_info[0]
    artist = searchable_info[1]

    search_method = "matcher.track.get?"
    query = f"q_track={track}&q_artist={artist}&"

    apikey = f"apikey={get_apikey()}"
    api_call = url + search_method + search_format + query + apikey
    result = get(api_call)
    data = result.json()

    try:
        track = data['message']['body']['track']
        name = track['track_name']
        artist = track['artist_name']

        song_link = track['track_share_url']
        song_link_question_index = song_link.find("?")
        song_link = song_link[:song_link_question_index]

        track_id = track['track_id']
        is_explicit = track['explicit']
        has_lyrics = track['has_lyrics']
    except (TypeError, KeyError):
        name = "NONE"
        artist = "NONE"
        song_link = "NONE"
        track_id = "NONE"
        is_explicit = "NONE"
        has_lyrics = "NONE"
    try:
        genre = track['primary_genres']['music_genre_list'][0]['music_genre']['music_genre_name']
    except (IndexError, TypeError):
        genre = "NONE"
    song_info = [name, artist, song_link, track_id, is_explicit, has_lyrics, genre]
    print(song_info)
    return song_info


# Get Lyrics from MusixMatch API
# Keeping method, but API is basically useless here and will need to web scrape later
def get_lyrics(track_id):
    search_method = "track.lyrics.get?"
    query = f"track_id={track_id}&"

    api_call = url + search_method + search_format + query + apikey
    result = get(api_call)
    data = result.json()
    unformatted_lyrics = data['message']['body']['lyrics']['lyrics_body']
    split_lyrics = unformatted_lyrics.split('\n')
    split_lyrics = list(filter(None, split_lyrics))
    split_lyrics = ". ".join(split_lyrics)
    split_lyrics = [item for sublist in [s.split("\\") for s in split_lyrics] for item in sublist]
    split_lyrics = [item for sublist in [s.split("\'") for s in split_lyrics] for item in sublist]
    split_lyrics = list(filter(None, split_lyrics))

    lyrics = "".join(split_lyrics)

    end_point = lyrics.rfind(" ....")

    return lyrics[:end_point]


# Take new information from search_track and implement it into array
# Should update this now that I know how to use Pandas
for element in csv_data:
    information = search_track(element)
    new_info = [element[0], element[1], element[2], element[3], information[0], information[1], information[2],
                information[3], information[4], information[5], information[6]]
    print_info.append(new_info)


# Put array with updated info into new csv
# Should update now that I know how to use Pandas
for element in print_info:
    print(element)
    with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\sentiment_links.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        for row in print_info:
            try:
                writer.writerow(row)
            except UnicodeEncodeError as e:
                writer.writerow([row[0], row[1], "ERROR"])

