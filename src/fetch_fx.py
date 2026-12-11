import pandas as pd
import requests 
import json
import numpy as np
from pathlib import Path
root = Path(__file__).parent.parent
class FxPipeline:
    def __init__(self, start="2026-10-05", end="2026-10-22",
                 base="USD", currencies=None):
        self.start = start
        self.end = end
        self.base = base
        self.currencies = currencies or ["EUR", "GBP", "JPY"]
        self.raw_data = None
        self.df = None

    def fetch(self):
        url = f"https://api.frankfurter.dev/v1/{self.start}..{self.end}?base={self.base}&symbols={','.join(self.currencies)}"
        with requests.get(url, timeout= 30) as response:
            print(response.status_code)
            if (response.status_code==200):
                self.raw_data = response.json()
                return self.raw_data

    def tidy(self):
        self.df = pd.DataFrame(self.raw_data['rates']).T
        self.df.reset_index(inplace=True)
        self.df.rename(columns={'index':'date'},inplace=True)

        self.df = self.df.melt(id_vars='date', var_name='currency', value_name='rate')
        self.df = self.df.sort_values(by =['currency','date']).reset_index(drop = True)

        inverse_date = round(1/self.df['rate'],6)
        self.df['inverse_rate'] = inverse_date

        ## Nhóm theo currency, rồi lấy rate dòng trước trong cùng nhóm bằng shift(1). Đây chính là “hôm trước” mà bạn đã nghĩ ở dàn ý trước, chỉ khác là pandas làm bằng shift thay vì dict prev.
        self.df['prev_rate'] = self.df.groupby('currency')['rate'].shift(1)
        self.df['daily_change_pct'] = ((self.df['rate'] - self.df['prev_rate']) / self.df['prev_rate']*100).round(4)
        self.df['movement'] = np.where(self.df['daily_change_pct'].isna(),'first',
                                      np.where(self.df['daily_change_pct'] > 0, 'up', 
                                      np.where(self.df['daily_change_pct'] < 0, 'down', 'flat')))

        self.df = self.df[['currency', 'date', 'rate', 'inverse_rate', 'daily_change_pct', 'movement']]
        return self.df

    def run(self):
        self.fetch()
        df_tidy = self.tidy()
        print(df_tidy)
        df_tidy.to_csv(root/"data/fx_merged.csv",index =False)

if __name__ == "__main__":
    pipeline = FxPipeline()
    pipeline.run()