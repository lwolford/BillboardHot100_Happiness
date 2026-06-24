import csv
import json
from dotenv import load_dotenv
import os
import base64
from requests import post, get
import pandas as pd
import unidecode as u


# Load API related info
load_dotenv()
client_id = os.getenv("CLIENT_ID")
client_secret = os.getenv("CLIENT_SECRET")

csv_data = []

# Arrays used to change the number value given from spotify for these stats into its real representation
pitch_array = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
mode_array = ["Minor", "Major"]

df = pd.read_excel(r'C:\Users\13012\PycharmProjects\BillboardHot100\data\full_billboard_info.xlsx')


# Get authentication token for API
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


# Get authentication header for API
def get_auth_header(auth_token):
    return {"Authorization": "Bearer " + auth_token}


# Get song attributes using the song id in the CSV file
def get_song_attributes(search_token, song_id):
    url = "https://api.spotify.com/v1/audio-features/"
    headers = get_auth_header(search_token)
    query = str(song_id)

    query_url = url + query
    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)
    try:
        true_key = ""
        if json_result["key"] == -1:
            true_key = "N/A"
        else:
            true_key = pitch_array[json_result["key"]]
        true_mode = mode_array[json_result["mode"]]
        song_attributes = [json_result["danceability"], json_result["energy"], true_key, json_result["loudness"], true_mode,
                           json_result["speechiness"], json_result["acousticness"], json_result["instrumentalness"],
                           json_result["valence"], json_result["tempo"], json_result["duration_ms"],
                           json_result["time_signature"]]
        return song_attributes
    except KeyError as e:
        return ["NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE", "NONE"]


def get_song_genre_and_picture(search_token, song_id):
    url = "https://api.spotify.com/v1/tracks/"
    headers = get_auth_header(search_token)
    query = str(song_id)

    query_url = url + query
    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)
    print(json_result)


# Set token and update information in CSV
token = get_token()
first_row = df.iloc[6900]
get_song_genre_and_picture(token, first_row['ID'])


# Create CSV file from new data
# Should update now that I know how to use Pandas
r"""
for element in csv_data:
    with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\2017_with_attributes.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        for row in csv_data:
            try:
                writer.writerow(row)
            except UnicodeEncodeError as e:
                writer.writerow(["ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "ERROR", "FALSE"])

print("Done :)")
"""
