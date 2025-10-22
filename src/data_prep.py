import pandas as pd
import sqlite3
from datetime import datetime, timedelta
from pandas.tseries.offsets import BDay
import os
import numpy as np
import config
import ta
import ta.momentum
import ta.trend
import ta.volatility

FINAL_TABLE_SUFFIX = '_FINAL' 


def create_daily_fundamental_features(ticker, fundamentals_df):
    df = fundamentals_df[
        (fundamentals_df['Ticker'] == ticker) & 
        (fundamentals_df['FilingDate'] != 'ERROR')
    ].copy()
    
    if df.empty:
        print(f"[{ticker}] Warning: Fundamental data is empty or entirely incorrect.")
        return pd.DataFrame()
        
    df['Report_Date'] = pd.to_datetime(df['FilingDate'])
    df = df.sort_values(by='Report_Date').reset_index(drop=True)
    
    df['Start_Date'] = df['Report_Date'] + timedelta(days=1)
    
    df['End_Date'] = df['Report_Date'].shift(-1) - timedelta(days=1)
    
    if pd.isna(df.iloc[-1]['End_Date']):
        df.iloc[-1, df.columns.get_loc('End_Date')] = pd.to_datetime(datetime.now().date()) + timedelta(days=365)
    
    daily_features = []
    
    fundamental_cols = [
        'Net_Income_Q', 'Revenue_Q', 'Revenue_Growth_Rate_YoY', 
        'Gross_Profit_Margin', 'Long_Term_Debt_SEC', 'Cash_and_Equivalents', 'EPS_Q' # 新增 EPS_Q
    ]

    for _, row in df.iterrows():
        start_date = row['Start_Date']
        end_date = row['End_Date']
        
        date_range = pd.date_range(start=start_date, end=end_date, freq='B') 
        
        if date_range.empty:
            continue
        
        temp_df = pd.DataFrame({'Date': date_range})
        for col in fundamental_cols:
             temp_df[col] = row.get(col)

        daily_features.append(temp_df)
        
    return pd.concat(daily_features).set_index('Date').sort_index()

def run_data_preparation():
    if not os.path.exists(config.FUNDAMENTALS_CSV):
        print(f"Error: Could not find the fundamentals data file {config.FUNDAMENTALS_CSV}. Please run update_data.py first.")
        return

    try:
        fundamentals_raw_df = pd.read_csv(config.FUNDAMENTALS_CSV)
        print(f"\nSuccessfully loaded the fundamental data file {config.FUNDAMENTALS_CSV}.")
    except Exception as e:
        print(f"Failed to load fundamentals CSV file: {e}")
        return

    conn = sqlite3.connect(config.DB_PATH)
    
    print("\nInitiate daily data and fundamental feature integration")
    for ticker in config.TICKERS:
        try:
            query = f"SELECT * FROM '{ticker}'"
            daily_data_df = pd.read_sql_query(query, conn)
            daily_data_df['Date'] = pd.to_datetime(daily_data_df['Date'])
            daily_data_df = daily_data_df.set_index('Date').sort_index()
            
            if 'Close' in daily_data_df.columns and 'Adj Close' not in daily_data_df.columns:
                 daily_data_df = daily_data_df.rename(columns={'Close': 'Adj Close'})

            daily_fundamental_features = create_daily_fundamental_features(ticker, fundamentals_raw_df)
            
            if daily_fundamental_features.empty:
                print(f"[{ticker}] Warning: Failed to generate fundamental features, skipping integration.")
                continue

            final_df = daily_data_df.merge(
                daily_fundamental_features, 
                left_index=True, 
                right_index=True, 
                how='left'
            )

            final_df['RSI'] = ta.momentum.rsi(close=final_df['Adj Close'], window=14)
            
            macd_indicator = ta.trend.MACD(close=final_df['Adj Close'], window_slow=26, window_fast=12, window_sign=9, fillna=True)
            final_df['MACD'] = macd_indicator.macd()
            final_df['MACD_Signal'] = macd_indicator.macd_signal()
            final_df['MACD_Diff'] = macd_indicator.macd_diff()

            final_df['SMA_10'] = ta.trend.sma_indicator(close=final_df['Adj Close'], window=10)
            final_df['SMA_50'] = ta.trend.sma_indicator(close=final_df['Adj Close'], window=50)

            final_df['Return_1D'] = final_df['Adj Close'].pct_change(periods=1)
            final_df['Return_5D'] = final_df['Adj Close'].pct_change(periods=5)

            fundamental_cols_to_fill = [
                'EPS_Q', 'Net_Income_Q', 'Revenue_Q', 'Revenue_Growth_Rate_YoY', 
                'Gross_Profit_Margin', 'Long_Term_Debt_SEC', 'Cash_and_Equivalents'
            ] 
            final_df[fundamental_cols_to_fill] = final_df[fundamental_cols_to_fill].ffill()
            
            final_df['TTM_EPS_Est'] = final_df['EPS_Q'] * 4 
            
            # TTM Revenue
            final_df['TTM_Revenue_Est'] = final_df['Revenue_Q'] * 4
            
            # P/E Ratio = Adj Close Price / TTM_EPS
            final_df['P/E_Ratio'] = np.where(
                final_df['TTM_EPS_Est'] > 0, 
                final_df['Adj Close'] / final_df['TTM_EPS_Est'], 
                np.nan
            )
            
            # P/S Ratio (MarketCap / TTM Revenue)
            final_df['P/S_Ratio'] = np.where(
                final_df['TTM_Revenue_Est'] > 0,
                final_df['Adj Close'] / (final_df['TTM_Revenue_Est'] / 1e9), 
                np.nan
            )

            final_df = final_df.drop(columns=['TTM_EPS_Est', 'TTM_Revenue_Est'], errors='ignore')

            final_df = final_df.dropna().copy()

            final_df = final_df.reset_index()
            final_df['Date'] = final_df['Date'].dt.strftime('%Y-%m-%d')
            
            final_table_name = ticker + FINAL_TABLE_SUFFIX
            final_df.to_sql(
                final_table_name, 
                conn, 
                if_exists='replace', 
                index=False
            )
            print(f"[{ticker}] Integration completed! The final feature table has been saved to '{final_table_name}'. Total number of rows: {len(final_df)}")
            
        except Exception as e:
            print(f"An error occurred during the integration process: {e}")

    conn.close()
    print("\nData preparation and feature integration completed")


if __name__ == '__main__':
    run_data_preparation()