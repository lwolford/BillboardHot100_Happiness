import requests
from bs4 import BeautifulSoup
import csv

"""
- First program I did as a part of this project, and it is an incredibly primitive web scraper
- Website that had all Billboard information stored had no bot detection, so it was very easy to get needed info
"""

data = []


# Get billboard data from 1946 to 2014 using billboard fan site
# Different layout after this, so need to modify code for future years
# 2013 does not exist on the website
year = 1946
while year < 2015:
    if not year == 2013:
        response = requests.get('http://billboardtop100of.com/' + str(year) + '-2/')
        soup = BeautifulSoup(response.content, 'html.parser')

        table = soup.find('table')
        table_body = table.find('tbody')

        rows = table_body.find_all('tr')
        for row in rows:
            cols = row.find_all('td')
            #[year, rank, artist, song]
            entry = [year, cols[0].text, cols[1].text, cols[2].text]
            data.append(entry)
    else:
        response = requests.get('https://en.wikipedia.org/wiki/Billboard_Year-End_Hot_100_singles_of_2013')
        soup = BeautifulSoup(response.content, 'html.parser')

        tables = soup.find_all('table')
        table_body = tables[1].find('tbody')
        rows = table_body.find_all('tr')
        for row in rows:
            cols = row.find_all('td')
            if len(cols) > 0:
                #[year, rank, artist, song]
                entry = [year, cols[0].text.strip(), cols[2].text.strip(), cols[1].text.strip().replace('"', '')]
                data.append(entry)

    print(year)
    year += 1

# Does 2016 and 2017
# Format changes again after 2017, so need to change again
while year < 2017:
    response = requests.get('http://billboardtop100of.com/' + str(year) + '-2/')
    soup = BeautifulSoup(response.content, 'html.parser')

    table = soup.find('table')
    table_body = table.find('tbody')

    rows = table_body.find_all('tr')
    for row in rows:
        cols = row.find_all('td')
        if not year == 2016:
            entry = [year, cols[0].text.strip(), cols[1].text.strip(), cols[2].find('h6').text.strip()]
        else:
            entry = [year, cols[0].text.strip(), cols[1].text.strip(), cols[2].text.strip().replace('\nLYRICS', '')]
        data.append(entry)

    print(year)
    year += 1


# 2018 through 2023 don't exist on the website, so just used wikipedia instead
year = 2018
while year < 2023:
    response = requests.get('https://en.wikipedia.org/wiki/Billboard_Year-End_Hot_100_singles_of_' + str(year))
    soup = BeautifulSoup(response.content, 'html.parser')

    tables = soup.find_all('table')
    table_body = tables[0].find('tbody')
    rows = table_body.find_all('tr')
    for row in rows:
        cols = row.find_all('td')
        if len(cols) > 0:
            entry = [year, cols[0].text.strip(), cols[2].text.strip(), cols[1].text.strip().replace('"', '')]
            data.append(entry)

    print(year)
    year += 1


# Function used to get information from wikipedia when Billboard site was not accurate
# Manually changed information when needed, but not used often
"""
year = 2017
response = requests.get('https://en.wikipedia.org/wiki/Billboard_Year-End_Hot_100_singles_of_2017')
soup = BeautifulSoup(response.content, 'html.parser')
"""

# Web scraping details where I find the table, get the elements within the table, and then add the info to an array
tables = soup.find_all('table')
table_body = tables[0].find('tbody')
rows = table_body.find_all('tr')
for row in rows:
    cols = row.find_all('td')
    if len(cols) > 0:
        #[year, rank, artist, song]
        entry = [year, cols[0].text.strip(), cols[2].text.strip(), cols[1].text.strip().replace('"', '')]
        data.append(entry)


# Export array into CSV file
for element in data:
    with open(r'C:\Users\13012\PycharmProjects\BillboardHot100\2017_Fixed.csv', 'w', newline='') as file:
        writer = csv.writer(file)
        for row in data:
            writer.writerow(row)

