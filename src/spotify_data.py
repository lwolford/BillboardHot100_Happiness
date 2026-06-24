import csv
import json
from dotenv import load_dotenv
import os
import base64
from requests import post, get
import unidecode as u

"""
- Use Spotify's API to get the song name and ID
- ID is needed to receive happiness related attributes from API, but must do it separately due to inaccuracy with search
"""

# Load and set API key information
load_dotenv()
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")

csv_data = []

# Open CSV file using CSV reader
# Should update now that I know how to use Pandas
with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\2017_Fixed.csv', 'r') as file:
    csv_reader = csv.reader(file)
    csv_data = list(csv_reader)


# Strings important in making names searchable in the spotify API
# song_options and artist_options are common phrases/symbols that need to be removed from songs in the list
# replacement is meant for replacing spaces with %20 for API calls
song_options = [", ", ". ", "-", " "]
artist_options = [" and ", " & ", " feat. ", " featuring", " with ", ", ", ". ", " "]
replacement = "%20"


# Get authenticated token from spotify to allow API use
def get_token():
    auth_string = client_id + ":" + client_secret
    auth_bytes = auth_string.encode("utf-8")
    auth_base64 = str(base64.b64encode(auth_bytes), "utf-8")

    url = "https://accounts.spotify.com/api/token"
    headers = {
        "Authorization": "Basic " + auth_base64,
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {"grant_type": "client_credentials"}
    result = post(url, headers=headers, data=data)
    print(result.status_code)
    json_result = json.loads(result.content)
    my_token = json_result["access_token"]
    return my_token


# Get authentication header for API use
def get_auth_header(auth_token):
    return {"Authorization": "Bearer " + auth_token}


# Search for an artist by name
# First function made while learning how to use the API
def search_for_artist(search_token, artist_name):
    url = "https://api.spotify.com/v1/search"
    headers = get_auth_header(search_token)
    query = f"?q={artist_name}&type=artist&limit=1"

    query_url = url + query
    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)["artists"]["items"]
    if len(json_result) == 0:
        print("No artist with this name exists")
        return None
    return json_result[0]


# Search for list of popular songs by artist
def get_songs_by_artist(song_token, artist_id):
    url = f"https://api.spotify.com/v1/artists/{artist_id}/top-tracks?country=US"
    headers = get_auth_header(song_token)
    result = get(url, headers=headers)
    json_result = json.loads(result.content)["tracks"]
    return json_result


# Makes strings searchable in the API in a complex but necessary way since I could not use urllib.parse due to specific
# naming schemes within song titles and artist names
def make_searchable(info):
    search_info = [info[2], info[3]]
    for option in song_options:
        if " / " in search_info[1]:
            split_song = search_info[1].split(" / ")
            new_element = [info[0], info[1], search_info[0], split_song[1].strip()]
            csv_data.append(new_element)
            search_info[1] = split_song[0].replace(option, replacement)
        else:
            search_info[1] = search_info[1].replace(option, replacement)
    search_info[1] = search_info[1].replace("’", "")
    search_info[1] = search_info[1].replace("'", "")
    search_info[1] = search_info[1].replace("#", "")
    search_info[1] = search_info[1].replace(".", "")
    search_info[1] = search_info[1].replace(",", "")
    search_info[1] = search_info[1].replace("+", "")
    for option in artist_options:
        search_info[0] = search_info[0].lower().replace(option, replacement)
    return search_info


# After getting the song from the API, check the accuracy by comparing the Billboard name/artist to the Spotify name/artist
# Breaks the name of the song/artist into an array, and checks to see if each element of the array is inside of Spotify name
def song_reverse_compare(original, searched):
    original_track = original[3]
    original_artist = original[2]

    original_track = original_track.replace("’", "'")
    original_artist = original_artist.replace("’", "'")

    searched_track = searched[1]
    searched_artists = searched[0]

    # Track array separation for more accurate comparisons
    track_split = original_track.split(" ")
    compare_track = [item for sublist in [s.split("-") for s in track_split] for item in sublist]
    compare_track = [item for sublist in [s.split("(") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split(")") for s in compare_track] for item in sublist]
    compare_track = [item.strip() for item in compare_track if item.strip() not in ['and', '&', 'feat.', 'feat',
                                                                                    'featuring']]
    compare_track = list(filter(None, compare_track))

    for option in artist_options:
        original_artist = original_artist.replace(option, " ")

    # Artist array separation for more accurate comparisons
    artist_split = original_artist.split(", ")
    compare_artists = [item for item in artist_split if item not in [artist_options]]
    compare_artists = [item for sublist in [s.split(" ") for s in compare_artists] for item in sublist]
    compare_artists = list(filter(None, compare_artists))

    for track_item in compare_track:
        if track_item.lower() not in searched_track.lower():
            return False
    for artist_item in compare_artists:
        if artist_item.lower() not in searched_artists.lower():
            return False
    return True


# After getting the song from the API, check the accuracy by comparing the Spotify name/artist to the Billboard name/artist
# Breaks the name of the song/artist into an array, and checks to see if each element of the array is inside of Billboard name
def song_compare(original, searched):
    original_track = original[3]
    original_artist = original[2]

    original_track = original_track.replace("’", "'")
    original_track = u.unidecode(original_track)
    original_artist = original_artist.replace("’", "'")
    original_artist = u.unidecode(original_artist)

    searched_track = searched[1]
    searched_artists = searched[0]

    # Track array separation for more accurate comparisons
    if "(feat." in searched_track:
        index_start = searched_track.find("(feat.")
        temp_song = searched_track[index_start:]
        index_end = temp_song.find(")")
        searched_track = searched_track[:index_start] + temp_song[index_end + 1:]
    if "(with " in searched_track:
        index_start = searched_track.find("(with ")
        temp_song = searched_track[index_start:]
        index_end = temp_song.find(")")
        searched_track = searched_track[:index_start] + temp_song[index_end + 1:]

    track_split = searched_track.split(" ")
    compare_track = [item for sublist in [s.split("-") for s in track_split] for item in sublist]
    compare_track = [item for sublist in [s.split("(") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split(")") for s in compare_track] for item in sublist]
    compare_track = [item for sublist in [s.split(",") for s in compare_track] for item in sublist]
    compare_track = [item.strip() for item in compare_track if item.lower() not in ['and', '&']]
    compare_track = [u.unidecode(track) for track in compare_track]
    compare_track = list(filter(None, compare_track))

    # Artist array separation for more accurate comparisons
    compare_artists = searched_artists.replace("’", "'")
    compare_artists = compare_artists.split(", ")
    compare_artists = [item for sublist in [s.split(" ") for s in compare_artists] for item in sublist]
    compare_artists = [item for sublist in [s.split(".") for s in compare_artists] for item in sublist]
    compare_artists = [item.strip() for item in compare_artists if item.lower() not in ['and', '&', 'the']]
    compare_artists = list(filter(None, compare_artists))
    compare_artists = [u.unidecode(artist) for artist in compare_artists]

    for track_item in compare_track:
        if track_item.lower() not in original_track.lower():
            return False
    for artist_item in compare_artists:
        if artist_item.lower() not in original_artist.lower():
            return False
    return True


# Search for song, get top 10 results, check the top 10 results one by one to see which one is the best pick
# If no best pick is found, return first result
# If no song is found, return needed info to check for manually later
# If spotify name is compared to billboard name and returns true, then the name is 100% correct.
# If spotify name comparison is not true, compare billboard name to spotify name and if true confirm manually later
# If neither are true, will need to fix manually later
def get_song_information(id_token, info):
    url = "https://api.spotify.com/v1/search"
    headers = get_auth_header(id_token)
    search_info = make_searchable(info)
    query = f"?q=%20track:{search_info[1]}%20artist:{search_info[0]}&type=track&market=US&limit=10"

    try:
        query_url = url + query
        result = get(query_url, headers=headers)
        json_result = json.loads(result.content)["tracks"]["items"]
        if len(json_result) == 0:
            return ["NONE", "NONE", "NONE", "FALSE"]
        else:
            for search_result in json_result:
                artists_results = search_result["artists"]
                artist_list = ""
                for artist in artists_results:
                    if artist_list == "":
                        artist_list = artist["name"]
                    else:
                        artist_list = artist_list + ", " + artist["name"]
                fixed_name = search_result["name"].replace("’", "'")
                searched_result = [artist_list, fixed_name]
                if song_compare(info, searched_result):
                    return [search_result["id"], search_result["name"], artist_list, "TRUE"]
            for search_result in json_result:
                artists_results = search_result["artists"]
                artist_list = ""
                for artist in artists_results:
                    if artist_list == "":
                        artist_list = artist["name"]
                    else:
                        artist_list = artist_list + ", " + artist["name"]
                fixed_name = search_result["name"].replace("’", "'")
                searched_result = [artist_list, fixed_name]
                if song_reverse_compare(info, searched_result):
                    return [search_result["id"], search_result["name"], artist_list, "CHECK"]
            artists_results = json_result[0]["artists"]
            artist_list = ""
            for artist in artists_results:
                if artist_list == "":
                    artist_list = artist["name"]
                else:
                    artist_list = artist_list + ", " + artist["name"]
            return [json_result[0]["id"], json_result[0]["name"], artist_list, "FALSE"]
    except KeyError as e:
        return ["ERROR", "ERROR", "ERROR", "FALSE"]


# Get token and begin getting song information to append into the array
token = get_token()
for idx, element in enumerate(csv_data):
    id_info = get_song_information(token, element)
    for element_id in id_info:
        element.append(element_id)
    print(str(idx+1) + " " + str(element))


# Write array of data into a new csv
# Should update now that I know how to use Pandas
for element in csv_data:
    with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\2017_spotify_info.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        for row in csv_data:
            try:
                writer.writerow(row)
            except UnicodeEncodeError as e:
                writer.writerow(["ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "FALSE"])

# for idx, song in enumerate(songs):
# print(f"{idx + 1}. {song['name']}")
