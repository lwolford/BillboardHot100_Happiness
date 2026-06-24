from nltk.sentiment import SentimentIntensityAnalyzer
import pandas as pd
from transformers import AutoTokenizer
from transformers import AutoModelForSequenceClassification
from scipy.special import softmax

"""
- Unfinished test program to get sentiment analysis logic ready for when lyrics are completed
- Need to update variable and file names, but works
"""

MODEL = f"cardiffnlp/twitter-roberta-base-sentiment"
tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForSequenceClassification.from_pretrained(MODEL)

df = pd.read_excel(r'C:\Users\13012\PycharmProjects\BillboardHot100\data\final_lyric_book.xlsx')


def polarity_score_roberta(lyrics):
    encoded_text = tokenizer(lyrics, return_tensors='pt', truncation=True, max_length=512)
    output = model(**encoded_text)
    scores = output[0][0].detach().numpy()
    scores = softmax(scores) # Negative is 0, Neutral is 1, Positive is 2
    return scores


for idx, row in df.iterrows():
    if str(row['Lyrics']) == "0":
        print()
    else:
        print(row['Name'])
        text = row['Full Lyrics']
        my_scores = polarity_score_roberta(text)
        df.loc[idx, 'Negative'] = my_scores[0]
        df.loc[idx, 'Neutral'] = my_scores[1]
        df.loc[idx, 'Positive'] = my_scores[2]

df.to_excel(r'C:\Users\13012\PycharmProjects\BillboardHot100\data\scores_excel.xlsx')
