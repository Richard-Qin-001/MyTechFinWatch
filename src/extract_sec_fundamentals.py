import pandas as pd
import config
import requests
import json
from datetime import date
import os

START_DATE = '2016-09-01'
TODAY = date.today().strftime("%Y-%m-%d")

def fetch_xbrl_data(cik, tag):
    api_url = f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}/us-gaap/{tag}.json"

    try:
        response = requests.get(api_url, headers=config.HEADERS)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        if '404 Client Error' in str(e):
             print(f"Warning: The tag '{tag}' does not exist in the data for CIK {cik} (404)")
        else:
             print(f"Error: Request failed while fetching the tag '{tag}': {e}")
        return []
    
    if "units" in data and "USD" in data['units']:
        units = data['units']['USD']
    else:
        return []
    
    records = []

    for item in units:
        if (item['form'] in ['10-Q', '10-Q/A']) and (item['end'] >= START_DATE):
            records.append({
                'Date': item['end'],
                'FilingDate': item['filed'],
                'Value': item['val'],
                'Form': item['form'],
                'Label': tag
            })
            
    return records

def get_sec_fundamentals():
    all_records = []

    for ticker, cik in config.CIK_MAPPING.items():
        print(f"Processing {ticker} (CIK: {cik}).")
        for tag in config.GAAP_TAGS:
            records = fetch_xbrl_data(cik, tag)
            for record in records:
                record['Ticker'] = ticker
                all_records.append(record)
    
    df = pd.DataFrame(all_records)

    if df.empty:
        print("\nSEC extraction failed: No underlying data was extracted.")
        return pd.DataFrame()
    
    df_pivot = df.pivot_table(
        index=['Ticker', 'Date', 'FilingDate'], 
        columns='Label', 
        values='Value', 
        aggfunc='last'
    ).reset_index()

    df_pivot.columns.name = None
    df_pivot = df_pivot.rename(columns={'CashAndCashEquivalentsAtCarryingValue': 'Cash_and_Equivalents',
                                        'NetIncomeLoss': 'Net_Income_Q',
                                        'LongTermDebt': 'Long_Term_Debt_SEC', 
                                        'EarningsPerShareBasic': 'EPS_Q',
                                        'Revenues': 'Revenue_Q'})
    
    df_pivot['Date'] = pd.to_datetime(df_pivot['Date'])
    df_pivot = df_pivot.sort_values(by=['Ticker', 'Date']).reset_index(drop=True)
    
    if 'CostOfRevenue' in df_pivot.columns and 'GrossProfit' in df_pivot.columns:
        df_pivot['GrossProfit'] = df_pivot['GrossProfit'].fillna(
            df_pivot['Revenue_Q'] - df_pivot['CostOfRevenue']
        )
    df_pivot = df_pivot.drop(columns=['CostOfRevenue'], errors='ignore')
    
    if 'GrossProfit' in df_pivot.columns and 'Revenue_Q' in df_pivot.columns:
        df_pivot['Gross_Profit_Margin'] = df_pivot['GrossProfit'] / df_pivot['Revenue_Q']
    
    df_pivot['Revenue_Growth_Rate_YoY'] = df_pivot.groupby('Ticker')['Revenue_Q'].pct_change(
        periods=4, 
        fill_method=None
    ) * 100

    FINAL_SEC_COLS = ['Ticker', 'Date', 'FilingDate', 'EPS_Q', 'Net_Income_Q', 'Revenue_Q', 
                      'Revenue_Growth_Rate_YoY', 'Gross_Profit_Margin', 
                      'Long_Term_Debt_SEC', 'Cash_and_Equivalents']
    cols_to_save = [col for col in FINAL_SEC_COLS if col in df_pivot.columns]

    final_df = df_pivot[cols_to_save]
    final_df.to_csv(config.FUNDAMENTALS_CSV, index=False)

    print(f"SEC financial data has been successfully saved to {config.FUNDAMENTALS_CSV}, with a total of {len(final_df)} records.")
    return final_df

if __name__ == "__main__":
    get_sec_fundamentals()