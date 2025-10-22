from sec_edgar_downloader import Downloader
from datetime import date
import config

# Filling this with your own information.
NAME = ""
EMAIL = ""

try:
    dl = Downloader(NAME, EMAIL, config.DATA_ROOT)
    print("Loaded Downloader successful!")
except Exception as e:
    print(f"Downloader Error: {e}")
    exit(0)

form_type = "10-Q"

start_date = date(2016,9,1)

end_date = date.today()

print(f"Starting download {form_type}, from {start_date} to {end_date}")

for ticker in config.TICKERS:
    try:
        count = dl.get(
            form_type, 
            ticker,
            after=start_date.strftime("%Y-%m-%d"),
            before=end_date.strftime("%Y-%m-%d"),
            download_details = True
           
        )
        print(f"Dowloaded {ticker} from {start_date} to {end_date} with total {count}.")
    except Exception as e:
        print(f"Dowloader Error: {e}")
        exit(0)



print("Download finished!")
