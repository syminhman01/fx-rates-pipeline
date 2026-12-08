import pandas as pd
import numpy as np
from pathlib import Path

root = Path(__file__).parent.parent
df = pd.read_csv(root / "data" / "fx_merged.csv")
print(df.head())
test = 0

if df.columns.tolist() == ['currency', 'date', 'rate', 'inverse_rate', 'daily_change_pct', 'movement']:
    test += 1
    print("Columns are correct.")
else:
    print("Columns are incorrect.")

if len(df) == 42:
    test += 1
    print("Number of rows is correct.")
else:
    print("Number of rows is incorrect.")

if (df.groupby('currency')['date'].nunique() == 14).all():
    test += 1
    print("Each currency has 14 unique dates.")
else:
    print("Not all currencies have 14 unique dates.")

if (df['inverse_rate'].round(6) == (1/df['rate']).round(6)).all():
    test += 1
    print("Inverse rates are correct.")
else:
    print("Inverse rates are incorrect.")

# Không trùng khóa (currency, date) — dùng set đếm, phải ra 42 khóa khác nhau
if len(set(zip(df['currency'], df['date']))) == len(df):
    test += 1
    print("No duplicate (currency, date) pairs.")
else:
    print("Duplicate (currency, date) pairs found.")

# Check 6: daily_change_pct + movement
ch_ok = True
for cur in ["EUR", "GBP", "JPY"]:
    df_cur = df[df['currency'] == cur].sort_values('date').reset_index(drop=True)
    # Dòng đầu: change phải là NaN, movement phải là 'first'
    if not pd.isna(df_cur.loc[0, 'daily_change_pct']) or df_cur.loc[0, 'movement'] != 'first':
        ch_ok = False
    # Các dòng sau: tính lại từ dòng trước trong cùng tiền tệ
    for i in range(1, len(df_cur)):
        exp = round((df_cur.loc[i, 'rate'] - df_cur.loc[i-1, 'rate']) / df_cur.loc[i-1, 'rate'] * 100, 4)
        exp_mv = 'up' if exp > 0 else 'down' if exp < 0 else 'flat'
        if abs(df_cur.loc[i, 'daily_change_pct'] - exp) > 0.0001 or df_cur.loc[i, 'movement'] != exp_mv:
            ch_ok = False

if ch_ok:
    test += 1
    print("Daily change pct and movement are correct.")
else:
    print("Daily change pct or movement are incorrect.")

print(f"Total tests passed: {test}/6")