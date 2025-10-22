import yfinance as yf
import pandas as pd
import sqlite3
from datetime import datetime
from pandas.tseries.offsets import BDay 
import time
import config
import extract_sec_fundamentals
# import os

def get_latest_value(df, field):
    try:
        if field in df.index:
            value = df.loc[field].iloc[0]
            return value if pd.notna(value) else None
        return None
    except Exception:
        print(f"Failed to get the laatest value {Exception}")
        return None

def get_latest_date(ticker_name, conn):
    try:
        query = f"SELECT MAX(Date) FROM '{ticker_name}'"
        latest_date_df = pd.read_sql_query(query, conn) 

        if latest_date_df.empty or latest_date_df.iloc[0, 0] is None:
            raise TypeError 

        last_date_str = latest_date_df.iloc[0, 0]
        
        if last_date_str is None or pd.isna(last_date_str):
            raise TypeError

        last_date = datetime.strptime(last_date_str, '%Y-%m-%d').date()
        start_date = (pd.to_datetime(last_date) + BDay(1)).strftime('%Y-%m-%d')
        return start_date

    except (pd.io.sql.DatabaseError, TypeError):
        print(f"Data '{ticker_name}' is None, Starting download from '2017-01-01'")
    except Exception as e:
        print(f"Failed to get the latest date {e}")
    
    return '2017-01-01'

# def fetch_fundamentals_data():
#     fundamental_data = []
#     print('\nStart collecting fundamental data (obtain the latest quarterly data)')

#     for ticker_symbol in config.TICKERS:
#         print(f'Processing {ticker_symbol} ...')
#         try:
#             ticker = yf.Ticker(ticker_symbol)

#             q_financials = ticker.quarterly_financials.copy()
#             q_balance = ticker.quarterly_balance_sheet.copy()
#             # q_earnings_raw = ticker.quarterly_earnings
#             # if q_earnings_raw is not None:
#             #     q_earnings = q_earnings_raw.reset_index().copy()
#             # else:
#             #     q_earnings = pd.DataFrame()

#             report_date = q_financials.columns[0].strftime('%Y-%m-%d') if not q_financials.empty else 'N/A'

#             # eps = q_earnings.iloc[-1]['EPS'] if not q_earnings.empty else None
#             # revenue = q_earnings.iloc[-1]['Revenue'] if not q_earnings.empty else None
#             revenue_q = get_latest_value(q_financials, 'Total Revenue')
#             trailing_eps_ttm = ticker.info.get('trailingEps')
#             eps = trailing_eps_ttm 
#             revenue = revenue_q
#             net_income = get_latest_value(q_financials, 'Net Income')

#             revenue_growth_rate = None
#             if not q_financials.empty and len(q_financials.columns) >= 4:
#                 current_q_revenue = get_latest_value(q_financials, 'Total Revenue')
#                 prev_year_q_revenue = q_financials.loc['Total Revenue'].iloc[3]
#                 if prev_year_q_revenue != 0 and pd.notna(current_q_revenue) and pd.notna(prev_year_q_revenue):
#                     revenue_growth_rate = (current_q_revenue / prev_year_q_revenue) - 1

#             gross_profit_margin = None
#             gross_profit = get_latest_value(q_financials, 'Gross Profit')
#             total_revenue_from_fin = get_latest_value(q_financials, 'Total Revenue')
#             if gross_profit is not None and total_revenue_from_fin is not None and total_revenue_from_fin != 0:
#                 gross_profit_margin = gross_profit / total_revenue_from_fin

#             total_debt = get_latest_value(q_balance, 'Total Debt')
#             cash_and_equiv = get_latest_value(q_balance, 'Cash And Cash Equivalents')
#             if cash_and_equiv is None:
#                 cash_and_equiv = get_latest_value(q_balance, 'Cash And Equivalents')

#             info = ticker.info
#             current_price = info.get('regularMarketPrice')
#             market_cap = info.get('marketCap')
#             trailing_eps = info.get('trailingEps') # TTM EPS
#             ttm_revenue = info.get('trailingAnnualRevenue') # TTM Revenue

#             pe_ratio = current_price / trailing_eps if (current_price and trailing_eps and trailing_eps != 0) else None

#             ps_ratio = market_cap / ttm_revenue if (market_cap and ttm_revenue and ttm_revenue != 0) else None

#             fundamental_data.append({
#                 'Ticker': ticker_symbol,
#                 'Report_Date': report_date,
#                 'EPS': eps,
#                 'Net_Income': net_income,
#                 'Revenue': revenue,
#                 'Revenue_Growth_Rate_YoY': revenue_growth_rate,
#                 'Gross_Profit_Margin': gross_profit_margin,
#                 'Total_Debt': total_debt,
#                 'Cash_and_Equivalents': cash_and_equiv,
#                 'P/E_Ratio': pe_ratio,
#                 'P/S_Ratio': ps_ratio
#             })

#         except Exception as e:
#             print(f"Error: An exception occurred while fetching fundamental data for {ticker_symbol}: {e}")
#             fundamental_data.append({'Ticker': ticker_symbol, 'Report_Date': 'ERROR', 'Error_Detail': str(e)})

#     df = pd.DataFrame(fundamental_data)
#     df.to_csv(config.FUNDAMENTALS_CSV, index=False, encoding='utf-8')
#     print(f"Fundamental data has been saved to {config.FUNDAMENTALS_CSV}, with a total of {len(df)} records.")
#     return df

def fetch_fundamentals_data():
    fundamental_data = []

    def get_value_by_date(df, field, date):
        if df is None or df.empty or field not in df.index or date not in df.columns:
            return None
        value = df.loc[field, date]
        return value if pd.notna(value) else None

    print("Start collecting ALL historical quarterly fundamental data...")

    for ticker_name in config.TICKERS:
        print(f"Processing ALL historical data for {ticker_name}...")
        try:
            ticker = yf.Ticker(ticker_name)
            
            q_financials = ticker.quarterly_financials
            q_balance = ticker.quarterly_balance_sheet
            
            if q_financials.empty or q_balance.empty:
                print(f"Warning: Quarterly data is not fully available for {ticker_name}. Skipping.")
                continue

            report_dates = q_financials.columns 

            for date in report_dates:
                report_date = date.strftime('%Y-%m-%d')
                
                revenue = get_value_by_date(q_financials, 'Total Revenue', date)
                net_income = get_value_by_date(q_financials, 'Net Income', date)
                gross_profit = get_value_by_date(q_financials, 'Gross Profit', date)

                gross_profit_margin = gross_profit / revenue if revenue and revenue != 0 else None
                
                total_debt = get_value_by_date(q_balance, 'Total Debt', date)
                
                cash_and_equiv = get_value_by_date(q_balance, 'Cash And Cash Equivalents', date)
                if cash_and_equiv is None:
                    cash_and_equiv = get_value_by_date(q_balance, 'Cash And Equivalents', date) 
                eps = None
                ps_ratio = None
                pe_ratio = None
                revenue_growth = None

                fundamental_data.append({
                    'Ticker': ticker_name,
                    'Report_Date': report_date,
                    'EPS': eps, 
                    'Net_Income': net_income,
                    'Revenue': revenue,
                    'Revenue_Growth_Rate_YoY': revenue_growth,
                    'Gross_Profit_Margin': gross_profit_margin,
                    'Total_Debt': total_debt,
                    'Cash_and_Equivalents': cash_and_equiv, 
                    'P/E_Ratio': pe_ratio,
                    'P/S_Ratio': ps_ratio,
                })

        except Exception as e:
            print(f"Failed to collect historical fundamentals for {ticker_name}: {e}")

    df = pd.DataFrame(fundamental_data)
    df.to_csv(config.FUNDAMENTALS_CSV, index=False)
    print(f"Historical fundamental data has been saved to {config.FUNDAMENTALS_CSV}, with a total of {len(df)} records.")
    return df

def fetch_yfinance_data(ticker_list, start_date):
    try:
        end_date = datetime.now().strftime('%Y-%m-%d')
        data = yf.download(
            ticker_list, 
            start=start_date,
            end=end_date, 
            progress=False,
            interval='1d', 
            ignore_tz=True,
            auto_adjust=True
        )
        if data.empty:
            return pd.DataFrame()
        
        if isinstance(data.columns, pd.MultiIndex):
            if len(ticker_list) > 1:
                if 'Adj Close' in data.columns.get_level_values(0):
                    macro_data = data['Adj Close'].copy()
                elif 'Close' in data.columns.get_level_values(0):
                    macro_data = data['Close'].copy()
                else:
                    print(f"Warning: Could not find 'Adj Close' or 'Close' in macro data.")
                    return pd.DataFrame() 

                macro_data.columns = [f'MACRO_{t}_AdjClose' for t in macro_data.columns]
                return macro_data.rename_axis('Date').sort_index()
            
            else:
                data.columns = data.columns.get_level_values(0)
                return data.rename_axis('Date').sort_index()
        else:
            return data.rename_axis('Date').sort_index()

    except Exception as e:
        print(f"Failed to download data: {e}")
        return pd.DataFrame()
    

def run_daily_update():
    conn = sqlite3.connect(config.DB_PATH)

    min_start_date = min(get_latest_date(t, conn) for t in config.TICKERS)
    macro_df = fetch_yfinance_data(config.MACRO_TICKERS, min_start_date)
    if macro_df.empty:
        print("Warning: Macro data download failed or there are no updates.")
        conn.close()
        return
    print("Start daily stock price and macro data updates")
    for ticker in config.TICKERS:
        start_date = get_latest_date(ticker, conn)
        stock_df = fetch_yfinance_data([ticker], start_date)

        if stock_df.empty:
            print(f"[{ticker}][{ticker}] No update or download is needed or it failed.")
            time.sleep(5)
            continue

        print(f"[{ticker}] is downloading {len(stock_df)} records after {start_date}...")

        merged_df = stock_df.merge(
            macro_df, 
            left_index=True, 
            right_index=True, 
            how='left'
        ).ffill()

        merged_df = merged_df.reset_index()
        merged_df['Date'] = merged_df['Date'].dt.strftime('%Y-%m-%d')

        merged_df.to_sql(
            ticker,
            conn,
            if_exists='append',
            index=False,
            chunksize=1000
        )
        print(f"[{ticker}] stock price/macroeconomic data updated successfully, with a total of {len(merged_df)} new records added.")
        time.sleep(5)
    conn.close()


if __name__ == "__main__":
    print("STEP A: Fetching Historical Quarterly Fundamentals from SEC EDGAR API...")
    extract_sec_fundamentals.get_sec_fundamentals()
    print("\nSTEP B: Updating Daily Stock Price and Macro Data from YFinance...")
    run_daily_update()
    print("All data update pipelines have completed running.")