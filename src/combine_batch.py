import pandas as pd
import os

folder_path = r'C:\Users\13012\PycharmProjects\BillboardHot100\data\lyrics'
excel_files = [f for f in os.listdir(folder_path) if f.endswith('.xlsx')]

dataframes = []
for file in excel_files:
    print(file)
    file_path = os.path.join(folder_path, file)
    df = pd.read_excel(file_path)
    dataframes.append(df)

#combined_df = pd.concat(dataframes, ignore_index=True)

#output_file = r'C:\Users\13012\PycharmProjects\BillboardHot100\data\lyrics\combined_result.xlsx'
#combined_df.to_excel(output_file, index=False)
