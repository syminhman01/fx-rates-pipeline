import pandas as pd
import requests 
import json
import numpy as np
from pathlib import Path

BASE = "USD"
CURRENCIES = ["EUR","GBP","JPY"]
START = "2026-10-05"
END = "2026-10-22"

root = Path(__file__).parent.parent

def fetch_fx_data(start, end):
    url = f"https://api.frankfurter.dev/v1/{start}..{end}?base={BASE}&symbols={','.join(CURRENCIES)}"
   
    with requests.get(url, timeout=30) as response:
        print(response.status_code)
        if response.status_code ==200:
            data = response.json()
            return data

def tidy_fx_data(data):
    # Add any data tidying logic here
    df = pd.DataFrame(data['rates']).T
    df.reset_index(inplace=True)
    df.rename(columns={'index':'date'},inplace=True)
    
    #Dùng melt với id_vars là date, 3 cột tiền tệ gộp lại thành 2 cột mới là currency và rate. Đây là bước biến 14 cột ngày thành 42 dòng quan sát.
    df = df.melt(id_vars='date', var_name='currency', value_name='rate')
    df = df.sort_values(by=['currency', 'date']).reset_index(drop=True)

    inverse_rate = round(1/df['rate'],6)
    df['inverse_rate'] = inverse_rate

    ## Nhóm theo currency, rồi lấy rate dòng trước trong cùng nhóm bằng shift(1). Đây chính là “hôm trước” mà bạn đã nghĩ ở dàn ý trước, chỉ khác là pandas làm bằng shift thay vì dict prev.
    df['prev_rate'] = df.groupby('currency')['rate'].shift(1)
    df['daily_change_pct'] = ((df['rate'] - df['prev_rate']) / df['prev_rate']*100).round(4)
    df['movement'] = np.where(df['daily_change_pct'].isna(),'first',
                              np.where(df['daily_change_pct'] > 0, 'up', 
                              np.where(df['daily_change_pct'] < 0, 'down', 'flat')))
    df = df[['currency', 'date', 'rate', 'inverse_rate', 'daily_change_pct', 'movement']]
    return df
    

def main():
    data = fetch_fx_data(START, END)
    df_tidy =tidy_fx_data(data)
    print(df_tidy)
    df_tidy.to_csv(root/"data/fx_merged.csv",index=False)
if __name__ == "__main__":
    main()       
   
