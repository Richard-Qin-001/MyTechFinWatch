import os

SRC_ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SRC_ROOT)
DATA_ROOT = os.path.join(PROJECT_ROOT, 'data')
DB_ROOT = os.path.join(PROJECT_ROOT, 'database')
DB_PATH = os.path.join(DB_ROOT, 'tech_stock_prediction.db')
FUNDAMENTALS_CSV = os.path.join(DATA_ROOT, 'SEC_Financial_Fundamentals_and_Derived_Metrics.csv')

TICKERS = [
    'AAPL',
    'MSFT',
    'NVDA',
    'GOOGL'
        ]

CIK_MAPPING = {
    "AAPL": "0000320193",
    "GOOGL": "0001652044",
    "NVDA": "0001045810",
    "MSFT": "0000789019"
}

MACRO_TICKERS = [
    '^GSPC',
    '^VIX',
    '^TNX'
    ]

USER_AGENT = ""
HEADERS = {'User-Agent': USER_AGENT}

GAAP_TAGS = [
    "Revenues", 
    "NetIncomeLoss", 
    "EarningsPerShareBasic",
    "GrossProfit",
    "CostOfRevenue",
    "CashAndCashEquivalentsAtCarryingValue",
    "LongTermDebt",
    # "ShortTermDebt"
]

