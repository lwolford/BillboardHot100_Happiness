import random
from bs4 import BeautifulSoup
from selenium import webdriver
import undetected_chromedriver as uc
import pandas as pd

#df = pd.read_csv(r'C:\Users\13012\PycharmProjects\BillboardHot100\sentiment_links.csv', header=None, encoding='latin-1')
#df.columns = ['Year', 'Rank', 'Name', 'Artist', 'Musix Name', 'Musix Artist', 'Link', 'Musix ID', 'Explicit', 'Lyrics',
#              'Genre']

PROXY = "69.30.227.194:2000"

df = pd.read_excel(r'C:\Users\13012\PycharmProjects\BillboardHot100\data\output_book6.xlsx')

# Create stealth webdriver
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--proxy-server=%s' % PROXY)
chrome_options.add_argument("--headless=new")
driver = uc.Chrome(options=chrome_options)

# Create batch_df to be less likely to get hit by bot detection
batch_size = 100
current_row = 0
end_row = current_row + batch_size
batch_df = df[current_row:]

# Grab link from dataframe, open the link, grab the necessary information from the listed html tags, add a new element
# at the end of each row. If the link has lyrics, will be the full lyrics. If the link does not have lyrics, MANUAL will
# be entered for me to manually fix later
for index, row in batch_df.iterrows():
    if row['Lyrics'] == 1 and row['Full Lyrics'] == "NONE":
        driver.get(row['Link'])
        page_source = driver.page_source
        soup = BeautifulSoup(page_source, 'html.parser')
        span_tags = soup.find_all('span', class_=['lyrics__content__ok', 'lyrics__content__error',
                                                  'lyrics__content__warning'])

        lyrics = ""
        for span_tag in span_tags:
            span_text = span_tag.text
            lyrics = lyrics + " \n" + span_text
        formatted_lyrics = lyrics.replace("\n", " ")
        batch_df.loc[index, 'Full Lyrics'] = formatted_lyrics
        print(str(index) + ": " + str(row['Name']))

driver.quit()
print(batch_df)
filename = r'C:\Users\13012\PycharmProjects\BillboardHot100\data\output_book7.xlsx'
batch_df.to_excel(filename, index=False)
