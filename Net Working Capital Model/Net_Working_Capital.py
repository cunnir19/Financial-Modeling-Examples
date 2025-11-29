import pandas as pd
import yfinance as yf
import requests
from bs4 import BeautifulSoup
import time

# Step 1: Get S&P 500 tickers
def get_sp500_tickers():
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    html = requests.get(url).text
    soup = BeautifulSoup(html, "lxml")
    table = soup.find("table", {"id": "constituents"})
    df = pd.read_html(str(table))[0]
    return df[['Symbol', 'Security']]

# Step 2: Fetch financials and compute NWC
def get_nwc_comparison(tickers_df):
    results = []

    for _, row in tickers_df.iterrows():
        ticker = row['Symbol']
        name = row['Security']

        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            price = info.get('currentPrice')
            shares_outstanding = info.get('sharesOutstanding')

            # Download balance sheet
            bs = stock.balance_sheet
            if bs.empty:
                continue

            current_assets = bs.loc['Total Current Assets'][0]
            current_liabilities = bs.loc['Total Current Liabilities'][0]
            nwc = current_assets - current_liabilities

            nwc_per_share = nwc / shares_outstanding if shares_outstanding else None

            if price and nwc_per_share and price < nwc_per_share:
                results.append({
                    'Ticker': ticker,
                    'Company': name,
                    'Price': price,
                    'NWC per Share': nwc_per_share,
                    'Shares Outstanding': shares_outstanding,
                    'NWC Total': nwc
                })

            time.sleep(0.5)  # To avoid being rate-limited by Yahoo

        except Exception as e:
            print(f"Error processing {ticker}: {e}")
            continue

    return pd.DataFrame(results)

# Run the process
tickers_df = get_sp500_tickers()
nwc_opportunities = get_nwc_comparison(tickers_df)

# Display the results
print(nwc_opportunities.sort_values(by='NWC per Share', ascending=False).reset_index(drop=True))
